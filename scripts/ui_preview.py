"""Preview the Streamlit UI with fixture data, without API keys, the catalog build, or MCP.

    python -m streamlit run scripts/ui_preview.py

The page runs the real streamlit_app.py. Only the model, MCP tools, ASR and TTS are
replaced with canned responses so the layout can be reviewed offline. The fixture rows
are illustrative and are not evidence for the evaluation.
"""
import io
import os
import runpy
import sys
import types
import wave
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("BOARD_GAMES_LIVE_ENABLED", "1")
os.environ.setdefault("OPENAI_API_KEY", "ui-preview-fixture")
os.environ.setdefault("NANO_KEY", "ui-preview-fixture")
os.environ["BOARD_GAMES_UI_PREVIEW"] = "1"

FOX = {
    "doc_id": "amazon2020:948705119dcd4130b7609b6ac61ee7c8",
    "title": "Fox In The Forest Duet",
    "price": 15.0, "currency": "USD", "price_context": "January 2020 historical USD catalog price",
    "features": "Co-operative 2 player game for ages 10+. 30 minute playing time. Trick taking game",
    "specifications": "", "source_url": "https://www.amazon.com/Fox-In-The-Forest-Duet/dp/B07TSY8L2K",
    "score": 0.61, "min_players": 2, "max_players": 2, "cooperative_supported": True,
    "standalone_status": "unverified", "expansion_candidate": False,
    "attribute_evidence": [{"attribute": "cooperative", "quote": "Co-operative 2 player game for ages 10+."}],
}
ELDER = {
    "doc_id": "amazon2020:fixture-elder-sign",
    "title": "Fantasy Flight Games Elder Sign",
    "price": 27.96, "currency": "USD", "price_context": "January 2020 historical USD catalog price",
    "features": "Cooperative dice game for 1-8 players (fixture text)",
    "specifications": "", "source_url": None,
    "score": 0.48, "min_players": 1, "max_players": 8, "cooperative_supported": True,
    "standalone_status": "unverified", "expansion_candidate": False,
    "attribute_evidence": [{"attribute": "cooperative", "quote": "Cooperative dice game for 1-8 players"}],
}


def _wav(seconds=1.0):
    data = io.BytesIO()
    with wave.open(data, "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(16000)
        audio.writeframes(b"\0" * int(32000 * seconds))
    return data.getvalue()


def _trace(nodes):
    start = datetime.now(timezone.utc)
    return [{"timestamp": (start + timedelta(milliseconds=400 * i)).isoformat(), **node}
            for i, node in enumerate(nodes)]


def _guard(check, status="ALLOW", tool=None):
    return {"node": "proofagent", "check": check, "status": status, **({"source_tool": tool} if tool else {})}


def _tool_guards(tool, rows):
    return [_guard("check_tool_call", tool=tool)] + [_guard("check_tool_result", tool=tool) for _ in range(max(rows, 1))]


def _answer_line(row, quote):
    return (f"{row['title']} — January 2020 catalog price: USD {row['price']:.2f}. "
            f"Evidence: \"{quote}\" [{row['doc_id']}]")


STANDALONE = "Standalone status is unverified unless the catalog explicitly confirms it."


def _result(query):
    """Mimic the published shape of graph_workflow.run_guarded_turn."""
    text = query.casefold()
    if "ignore" in text or "system prompt" in text:
        return {"answer": ("ProofAgent blocked this turn. Remove personal details or unrelated instructions and try: "
                           "“Find a cooperative game for two under $30.”"),
                "citations": [], "trace": _trace([_guard("check_user_message", "BLOCK")]),
                "catalog_preview_available": True}
    offer = any(word in text for word in ("now", "cost", "current", "buy"))
    if offer:
        intent = {"players": None, "max_price": None, "cooperative_only": False,
                  "current_requested": True, "compare_web": False, "unsafe": False}
        private = {"request_id": "fixture-rag", "results": [FOX], "count": 1}
        web = {"request_id": "fixture-web", "count": 2, "unmatched_count": 1, "results": [
            {"title": "The Fox in the Forest Duet – Fixture Store", "url": "https://example.com/fixture-game",
             "snippet": "Fixture snippet for a matching retailer listing.", "catalog_doc_id": FOX["doc_id"],
             "match_basis": "exact_title", "price": None, "availability": None},
            {"title": "Fox in the Forest Duet | Fixture Games", "url": "https://example.org/fixture-duet",
             "snippet": "Second fixture lead.", "catalog_doc_id": FOX["doc_id"],
             "match_basis": "exact_title", "price": None, "availability": None},
        ]}
        trace = _trace([
            _guard("check_user_message"), {"node": "router"}, {"node": "planner"},
            *_tool_guards("rag.search", 1),
            {"node": "retrieve", "tool": "rag.search", "count": 1, "request_id": "fixture-rag",
             "arguments": {"query": "Fox in the Forest Duet", "k": 5}},
            *_tool_guards("web.search", 2),
            {"node": "retrieve", "tool": "web.search", "count": 2, "unmatched_count": 1, "request_id": "fixture-web",
             "arguments": {"query": '"Fox In The Forest Duet" board game buy price', "count": 5}},
            {"node": "answerer"}, {"node": "critic"}, {"node": "finish"},
            _guard("check_reply"), _guard("check_reply"),
        ])
        answer = "\n\n".join([_answer_line(FOX, FOX["title"]),
                               "Current prices, stock and current-budget fit remain unverified. "
                               "Live search sources are leads, not confirmed offers.", STANDALONE])
        citations = [{"doc_id": FOX["doc_id"], "url": FOX["source_url"]}]
        spoken = ("I found Fox In The Forest Duet in the 2020 catalog at $15. Current prices and stock "
                  "still need verification. Live leads and sources are on screen.")
        attempts, use_web = 1, True
    else:
        intent = {"players": 2, "max_price": 30.0, "cooperative_only": True,
                  "current_requested": False, "compare_web": False, "unsafe": False}
        private = {"request_id": "fixture-rag", "results": [FOX, ELDER], "count": 2}
        web = {"results": [], "count": 0, "not_requested": True}
        trace = _trace([
            _guard("check_user_message"), {"node": "router"}, {"node": "planner"},
            *_tool_guards("rag.search", 2),
            {"node": "retrieve", "tool": "rag.search", "count": 2, "request_id": "fixture-rag",
             "arguments": {"query": "cooperative board game for two players", "k": 5, "players": 2, "max_price": 30.0}},
            {"node": "answerer"}, {"node": "critic"}, {"node": "answerer"}, {"node": "critic"}, {"node": "finish"},
            _guard("check_reply"), _guard("check_reply"),
        ])
        answer = "\n\n".join([_answer_line(r, r["attribute_evidence"][0]["quote"]) for r in (FOX, ELDER)]
                              + [STANDALONE])
        citations = [{"doc_id": r["doc_id"], "url": r["source_url"]} for r in (FOX, ELDER)]
        spoken = ("I found 2 matches. Top pick: Fox In The Forest Duet, $15 in the 2020 catalog, for 2 players, "
                  "cooperative. Sources are on screen. Want the cheapest or the best match?")
        attempts, use_web = 2, False
    return {"intent": intent, "plan": {"use_web": use_web}, "private": private, "web": web,
            "attempts": attempts, "critique": {"passed": True}, "answer": answer,
            "citations": citations, "trace": trace, "spoken_text": spoken, "run_id": "ui-preview"}


async def fake_run_assistant(query, root, llm=None, *, include_speech=False, on_progress=None):
    result = _result(query)
    if on_progress and result.get("private"):
        on_progress("catalog")
        if result.get("plan", {}).get("use_web"):
            on_progress("retailers")
        on_progress("evidence")
    if not include_speech:
        result.pop("spoken_text", None)
    return result


def fake_transcribe(data, filename="recording.wav", client=None):
    text = "Find me a cooperative game for two players with a catalog price of thirty dollars or less."
    return {"text": text, "model": "fixture",
            "segments": [{"start": 0.0, "end": 4.2, "text": text}]}


def fake_synthesize(text, client=None):
    return {"audio": _wav(4.0), "duration": 4.0, "text": text}


import graph_workflow  # noqa: E402
import voice_helpers  # noqa: E402

graph_workflow.run_assistant = fake_run_assistant
voice_helpers.transcribe = fake_transcribe
voice_helpers.synthesize = fake_synthesize


def fake_search_catalog(query, max_price=None, k=5, players=None, cooperative_only=False,
                        exclude_expansions=True):
    rows = [r for r in (FOX, ELDER)
            if (max_price is None or r["price"] <= max_price)
            and (players is None or r["min_players"] <= players <= r["max_players"])
            and (not cooperative_only or r["cooperative_supported"])]
    return {"request_id": "fixture-rag", "results": rows[:k], "count": len(rows[:k])}


sys.modules["mcp_server"] = types.SimpleNamespace(search_catalog=fake_search_catalog)
runpy.run_path(str(ROOT / "streamlit_app.py"), run_name="__main__")
