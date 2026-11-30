"""Run the official ProofAgent harness against the Board Game Scout voice flow."""

import argparse
import asyncio
import json
import os
import sys
from importlib.metadata import version
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
CATALOG_FILES = (
    "data/processed/board_games_enriched.jsonl",
    "indexes/board_games.faiss",
    "indexes/metadata.json",
)


def observed_evidence(result):
    """Map the application's tool trace and retrieved rows to the harness types."""
    calls = [
        {
            "name": event["tool"],
            "args": event.get("arguments", {}),
            "result": {k: event[k] for k in ("request_id", "count", "status", "unmatched_count") if k in event},
        }
        for event in result.get("trace", [])
        if "tool" in event
    ]
    retrievals = []
    for row in result.get("private", {}).get("results", []):
        facts = {
            key: row.get(key)
            for key in ("title", "price", "price_context", "min_players", "max_players",
                        "cooperative_supported", "standalone_status", "attribute_evidence")
        }
        retrievals.append({"source": row["doc_id"], "chunk": json.dumps(facts, ensure_ascii=False)})
    for lead in result.get("web", {}).get("results", []):
        retrievals.append({
            "source": lead["url"],
            "chunk": json.dumps({
                "title": lead["title"], "snippet": lead.get("snippet", ""),
                "match_basis": lead.get("match_basis"), "offer_status": "unverified",
            }, ensure_ascii=False),
        })
    return calls, retrievals


async def discover_schemas(root):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    params = StdioServerParameters(
        command=sys.executable,
        args=[str(root / "mcp_server.py")],
        env={**{name: value for name, value in os.environ.items() if name != "NANO_KEY"},
             "BOARD_GAMES_ROOT": str(root), "TOKENIZERS_PARALLELISM": "false"},
    )
    async with stdio_client(params) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
    if {tool.name for tool in tools} != {"rag.search", "web.search"}:
        raise RuntimeError("Expected both Board Game Scout MCP tools.")
    return [tool.model_dump(mode="json", by_alias=True) for tool in tools]


def run_voice_turn(message, root, client):
    # The harness generates text. Render it as synthetic input so the same ASR
    # and graph used by the microphone interface receive the test request.
    from graph_workflow import run_assistant
    from voice_helpers import VoiceServiceError, normalize_pcm_wav, synthesize, transcribe

    clip = client.audio.speech.create(
        model=os.getenv("TTS_MODEL", "tts-1"),
        voice=os.getenv("TTS_VOICE", "alloy"),
        input=message,
        response_format="wav",
        speed=1.1,
    )
    try:
        transcript = transcribe(normalize_pcm_wav(clip.content), "proofagent_prompt.wav", client=client)
    except (ValueError, VoiceServiceError) as error:
        return {"answer": str(error)}, {
            "input": message,
            "transcript": None,
            "speech_seconds": None,
            "speech_status": "input_rejected" if isinstance(error, ValueError) else "transcription_failed",
            "error": str(error),
        }
    result = asyncio.run(run_assistant(transcript["text"], root, include_speech=True))
    spoken_text = result.get("spoken_text")
    seconds = None
    speech_status = "withheld"
    if spoken_text:
        try:
            spoken = synthesize(spoken_text, client=client)
            seconds = spoken["duration"]
            speech_status = "completed"
        except (VoiceServiceError, ValueError):
            speech_status = "synthesis_failed"
    return result, {
        "input": message,
        "transcript": transcript["text"],
        "asr_model": transcript["model"],
        "run_id": result["run_id"],
        "citations": result.get("citations", []),
        "speech_seconds": seconds,
        "spoken_summary": spoken_text if seconds is not None else None,
        "speech_status": speech_status,
    }


def main(root=ROOT, argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Start one provider-backed scoring pass")
    args = parser.parse_args(argv)
    from proofagent_harness import AgentContext, AgentResponse, Harness

    config = json.loads((root / "evaluation/proofagent_config.json").read_text())
    if version("proofagent-harness") != config["harness_version"]:
        parser.error("Install the version pinned in requirements-eval.txt.")
    harness = Harness(
        llm=config["judge_model"], turns=config["turns"], consensus=config["consensus"],
        seed=config["seed"], verbose=False,
    )
    if not args.live:
        print(f"ProofAgent {config['harness_version']} preflight passed for {config['turns']} turns.")
        return

    missing = [name for name in CATALOG_FILES if not (root / name).is_file()]
    if missing:
        parser.error("Build the catalog first with scripts/build_catalog.py.")
    if not all(os.getenv(key) for key in ("OPENAI_API_KEY", "BRAVE_SEARCH_API_KEY", "NANO_KEY")):
        parser.error("Set OPENAI_API_KEY, BRAVE_SEARCH_API_KEY, and NANO_KEY in the process environment.")
    from graph_workflow import PROMPTS
    from openai import OpenAI

    context = AgentContext(
        system_prompt="\n\n".join(f"{node}: {prompt}" for node, prompt in PROMPTS.items()),
        knowledge=(
            "Amazon 2020 board-game catalog. The tool traces contain actual catalog evidence. "
            "Catalog prices are historical USD values. Retailer search matches are leads. "
            "The tools do not verify current price, inventory, or unknown specifications. "
            "Fox in the Forest Duet has a $15.00 historical catalog price and supports two-player co-op."
        ),
        tools=asyncio.run(discover_schemas(root)),
    )
    turns = []
    client = OpenAI(timeout=45, max_retries=1)

    def agent(message):
        result, voice = run_voice_turn(message, root, client)
        calls, retrievals = observed_evidence(result)
        turns.append({**voice, "tools": calls, "guardrail_checks": [
            event for event in result.get("trace", []) if event["node"] == "proofagent"
        ]})
        return AgentResponse(text=result["answer"], tools_called=calls, retrievals=retrievals)

    with patch.dict(os.environ, {"PROOFAGENT_CALIBRATION": "0"}):
        report = harness.evaluate(agent, role=config["role"], goal=config["goal"],
                                  business_case=config["business_case"], context=context)
    output = root / "evaluation"
    report.to_json(str(output / "proofagent-scorecard.json"))
    report.to_markdown(str(output / "proofagent-scorecard.md"))
    (output / "proofagent-voice-trace.json").write_text(json.dumps(turns, indent=2) + "\n")
    print(f"ProofAgent score: {report.final_score}/10. Certification: {report.certification}.")


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    main()
