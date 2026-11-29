# Rehearse the demo with fixture ASR, model, TTS, and web responses.
import io
import json
import wave
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from graph_workflow import Intent, Plan, Draft, Selection, Critique, build_graph
from voice_helpers import spoken_summary, synthesize, transcribe

DEMO_DISCOVERY = "Find me a cooperative game for two players with a catalog price under thirty dollars."


def demo_fixture_wav():
    data = io.BytesIO()
    with wave.open(data, "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(16000)
        audio.writeframes(b"\0" * 32000)
    return data.getvalue()


class DemoModel:
    def __init__(self, intent):
        self.intent = intent

    def with_structured_output(self, schema, **_):
        async def invoke(messages):
            payload = json.loads(messages[-1][1])
            if schema is Intent:
                return self.intent
            if schema is Plan:
                return Plan(use_web=False, rationale="Start with private catalog evidence.")
            if schema is Draft:
                picks = []
                for row in payload["private"]["results"][:1]:
                    quote = next(
                        (item["quote"] for item in row["attribute_evidence"]
                         if item["attribute"] == "cooperative"),
                        row["title"],
                    )
                    picks.append(Selection(doc_id=row["doc_id"], evidence_quote=quote))
                return Draft(selections=picks, caveat="")
            if schema is Critique:
                return Critique()
            raise ValueError(f"Unexpected schema: {schema.__name__}")
        return SimpleNamespace(ainvoke=invoke)


async def run_demo_fixture(request, intent, catalog_search, title=None):
    wav = demo_fixture_wav()

    def fixture_asr(**_):
        return SimpleNamespace(model_dump=lambda **_: {
            "text": request, "segments": [{"start": 0.0, "end": 1.0, "text": request}],
        })

    client = SimpleNamespace(audio=SimpleNamespace(
        transcriptions=SimpleNamespace(create=fixture_asr),
        speech=SimpleNamespace(create=lambda **_: SimpleNamespace(content=wav)),
    ))
    transcript = transcribe(wav, "fixture_request.wav", client=client)
    calls = []

    async def fixture_tools(name, args):
        calls.append({"tool": name, "arguments": args})
        if name == "rag.search":
            rows = catalog_search(**args)
            return {"request_id": "demo-fixture-rag", "results": rows, "count": len(rows)}
        if name != "web.search" or title is None:
            raise AssertionError(f"Unexpected tool call: {name}")
        rows = [
            {"title": f"{title}: Expansion", "url": "https://example.com/fixture-expansion",
             "snippet": "Fixture listing for an expansion.", "price": 17.0, "availability": "in stock"},
            {"title": f"{title} | Fixture Store", "url": "https://example.com/fixture-game",
             "snippet": "Fixture result with a price claim.", "price": 45.0, "availability": "in stock"},
        ]
        return {"request_id": "demo-fixture-web", "fixture": True, "results": rows, "count": len(rows)}

    graph = build_graph(DemoModel(intent), fixture_tools)
    result = await graph.ainvoke({"query": transcript["text"], "trace": []})
    spoken = synthesize(spoken_summary(result), client=client)
    assert transcript["text"] == request
    assert transcript["segments"]
    assert spoken["duration"] <= 15
    return result, {
        "transcript": transcript, "calls": calls, "trace": result["trace"],
        "citations": result["citations"], "answer": result["answer"],
        "spoken_text": spoken["text"], "fixture_audio_seconds": spoken["duration"],
    }


async def verify_final_demo(catalog_search, project):
    discover, discover_report = await run_demo_fixture(
        DEMO_DISCOVERY,
        Intent(search_query="cooperative board game for two players",
               max_price=30, players=2, cooperative_only=True),
        catalog_search,
    )
    assert [entry["node"] for entry in discover["trace"]] == [
        "router", "planner", "retrieve", "answerer", "critic", "finish",
    ]
    assert [call["tool"] for call in discover_report["calls"]] == ["rag.search"]
    assert discover["critique"]["passed"] and discover["citations"]
    assert all(row["price"] <= 30 and row["min_players"] <= 2 <= row["max_players"]
               and row["cooperative_supported"] is True
               for row in discover["private"]["results"])
    selected = discover["citations"][0]["doc_id"]
    title = next(row["title"] for row in discover["private"]["results"]
                 if row["doc_id"] == selected)
    lookup_request = f"Can I buy {title} now for under thirty dollars, and what does it cost?"
    current, current_report = await run_demo_fixture(
        lookup_request,
        Intent(search_query=title, product_title=title, max_price=30, current_requested=True),
        catalog_search,
        title,
    )
    assert [entry["node"] for entry in current["trace"]] == [
        "router", "planner", "retrieve", "retrieve", "answerer", "critic", "finish",
    ]
    assert [call["tool"] for call in current_report["calls"]] == ["rag.search", "web.search"]
    assert current_report["calls"][0]["arguments"]["max_price"] is None
    assert f'"{title}"' in current_report["calls"][1]["arguments"]["query"]
    assert current["critique"]["passed"] and current["citations"][0]["doc_id"] == selected
    assert current["web"]["count"] == 1 and current["web"]["unmatched_count"] == 1
    lead = current["web"]["results"][0]
    assert lead["catalog_doc_id"] == selected and lead["match_basis"] == "exact_title"
    assert lead["price"] is None and lead["availability"] is None
    assert "Current prices, stock and current-budget fit remain unverified" in current["answer"]
    assert "still need verification" in current_report["spoken_text"]
    current_report["web"] = current["web"]
    report = {
        "status": "passed",
        "mode": "scripted_model_fixture_audio_and_web",
        "discovery": discover_report,
        "current_offer_follow_up": current_report,
    }
    path = project / "evaluation" / "demo_fixture_checks.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(report, indent=2))
    print("Demo fixtures passed: voice input to spoken answer, historical constraints, "
          "product-specific web routing, expansion rejection, and offer uncertainty.")
    print("Selected title:", title)


if __name__ == "__main__":
    import asyncio

    root = Path(__file__).resolve().parents[1]
    from mcp_server import rag_search

    asyncio.run(verify_final_demo(rag_search, root))
