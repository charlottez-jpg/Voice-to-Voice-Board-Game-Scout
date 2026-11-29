
import os, json, time, uuid
from pathlib import Path
from datetime import datetime, timezone
from typing import Annotated
import numpy as np
import pandas as pd
import faiss
from pydantic import Field
from mcp.server.fastmcp import FastMCP

ROOT = Path(os.environ.get("BOARD_GAMES_ROOT", Path(__file__).resolve().parent))
games = pd.DataFrame([json.loads(line) for line in (ROOT / "data/processed/board_games_enriched.jsonl").read_text().splitlines()])
metadata = json.loads((ROOT / "indexes/metadata.json").read_text())
assert games.doc_id.tolist() == metadata["row_doc_ids"], "Index/catalog order mismatch"
index = faiss.read_index(str(ROOT / "indexes/board_games.faiss"))
assert index.ntotal == len(games), "Index/catalog size mismatch"
encoder = None
def load_encoder():
    global encoder
    if encoder is None:
        from sentence_transformers import SentenceTransformer
        encoder = SentenceTransformer(metadata["embedding_model"], local_files_only=os.environ.get("HF_HUB_OFFLINE") == "1")
    return encoder

mcp = FastMCP("board-game-discovery")

def rag_search(query, max_price=None, k=5, players=None,
               cooperative_only=False, exclude_expansions=True):
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Provide a nonempty query.")
    if type(k) is not int or not 1 <= k <= 20:
        raise ValueError("k must be an integer from 1 to 20.")
    if players is not None and (type(players) is not int or not 1 <= players <= 99):
        raise ValueError("players must be an integer from 1 to 99.")
    if max_price is not None and (not np.isfinite(max_price) or max_price < 0):
        raise ValueError("max_price must be finite and nonnegative.")
    if type(cooperative_only) is not bool or type(exclude_expansions) is not bool:
        raise ValueError("Boolean filters must be true or false.")
    q = load_encoder().encode([query], normalize_embeddings=True).astype("float32")
    scores, positions = index.search(q, len(games))
    result = games.iloc[positions[0]].copy()
    result["score"] = scores[0]
    if max_price is not None:
        result = result.loc[result.price.notna() & result.price.le(max_price)]
    if players is not None:
        result = result.loc[result.min_players.le(players) & result.max_players.ge(players)]
    if cooperative_only:
        result = result.loc[result.cooperative_supported.eq(True)]
    if exclude_expansions:
        # Unknown standalone status is disclosed, never silently asserted.
        result = result.loc[~result.requires_base_game.eq(True) &
                            (~result.expansion_candidate | result.requires_base_game.eq(False))]
    result = result.head(k).copy()
    result["standalone_status"] = result.requires_base_game.map(
        lambda v: "requires_base_game" if v is True else
                  ("explicitly_standalone" if v is False else "unverified"))
    fields = ["doc_id","title","price","currency","price_context","features",
              "specifications","source_url","score","min_players","max_players",
              "cooperative_supported","standalone_status","expansion_candidate","attribute_evidence"]
    return json.loads(result[fields].to_json(orient="records"))


@mcp.tool(name="rag.search")
def search_catalog(
    query: Annotated[str, Field(min_length=1, max_length=2000)],
    max_price: Annotated[float | None, Field(ge=0)] = None,
    k: Annotated[int, Field(ge=1, le=20)] = 5,
    players: Annotated[int | None, Field(ge=1, le=99)] = None,
    cooperative_only: bool = False,
    exclude_expansions: bool = True,
) -> dict:
    """Search historical Amazon 2020 board-game evidence.
    Budget applies to historical USD prices, not live prices.
    Explicit player/cooperative filters exclude unknown attributes.
    Expansion exclusion is heuristic; unverified standalone status is disclosed.
    Returns document IDs, source URLs, evidence quotes and relevance scores.
    """
    request_id = str(uuid.uuid4())
    started = time.monotonic()
    arguments = dict(query=query, max_price=max_price, k=k, players=players,
                     cooperative_only=cooperative_only, exclude_expansions=exclude_expansions)
    record = {"request_id":request_id, "timestamp":datetime.now(timezone.utc).isoformat(),
              "tool":"rag.search", "arguments":arguments}
    try:
        results = rag_search(**arguments)
        response = {"request_id":request_id, "results":results, "count":len(results),
                    "price_context":"January 2020 historical USD catalog prices",
                    "warnings":["Not live availability or pricing.",
                                "Missing attributes are unknown; expansion detection is heuristic."]}
        record.update(status="ok", response=response,
                      sources=[r["source_url"] for r in results],
                      doc_ids=[r["doc_id"] for r in results])
        return response
    except Exception as exc:
        record.update(status="error", error_type=type(exc).__name__, error=str(exc))
        raise
    finally:
        record["elapsed_ms"] = round((time.monotonic()-started)*1000, 2)
        (ROOT / "artifacts").mkdir(exist_ok=True)
        with (ROOT / "artifacts/mcp_requests.jsonl").open("a") as audit:
            audit.write(json.dumps(record) + "\n")

from web_search import register_web_tool
web_adapter = register_web_tool(mcp, ROOT)

if __name__ == "__main__":
    mcp.run(transport="stdio")
