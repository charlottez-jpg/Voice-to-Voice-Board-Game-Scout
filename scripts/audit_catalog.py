"""Run the notebook's catalog coverage benchmark on the built index."""
import sys
from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))

from mcp_server import games, rag_search

from collections import Counter

AUDIT_CASES = [
    ("Q01", "Cooperative board game for two players for $30 or less", 30, 2, True, "fox in the forest duet"),
    ("Q02", "Cooperative board game for one player for $30 or less", 30, 1, True, "elder sign"),
    ("Q03", "Cooperative board game for six people for $40 or less", 40, 6, True, "elder sign"),
    ("Q04", "Cooperative board game for eight people for $40 or less", 40, 8, True, "elder sign"),
    ("Q05", "Cooperative board game for ten people for $40 or less", 40, 10, True, None),
    ("Q06", "Two-player cooperative game for $10 or less", 10, 2, True, None),
    ("Q07", "Find Fox in the Forest Duet for $15 or less", 15, 2, True, "fox in the forest duet"),
    ("Q08", "Find the base Pandemic board game for $40 or less", 40, None, False, "=pandemic"),
    ("Q09", "Find the base Pandemic board game for $30 or less", 30, None, False, "=pandemic"),
    ("Q10", "Find Codenames for $25 or less", 25, None, False, "=czech games codenames"),
    ("Q11", "Find classic wooden chess for $20 or less", 20, None, False, "classic wood chess set"),
    ("Q12", "Find Scrabble Junior for $20 or less", 20, None, False, "scrabble junior game"),
    ("Q13", "Find the retro Clue board game for $25 or less", 25, None, False, "retro series clue"),
    ("Q14", "Find Ticket to Ride: Nordic Countries for $45 or less", 45, None, False, "ticket to ride: nordic countries"),
    ("Q15", "Find Ticket to Ride: Nordic Countries for $35 or less", 35, None, False, "ticket to ride: nordic countries"),
    ("Q16", "Find the base Catan board game, not the Star Trek expansion", None, None, False, "=catan"),
    ("Q17", "Find Azul, the tile-laying board game", None, None, False, "=azul"),
    ("Q18", "Solo board game for $25 or less", 25, 1, False, "thinkfun solitaire chess"),
    ("Q19", "Two-player board game for $20 or less", 20, 2, False, None),
    ("Q20", "Board game for six people for $30 or less", 30, 6, False, None),
]

def eligible_games(catalog, budget, players, cooperative):
    pool = catalog.loc[
        ~catalog.requires_base_game.eq(True)
        & (~catalog.expansion_candidate | catalog.requires_base_game.eq(False))
    ]
    if budget is not None:
        pool = pool.loc[pool.price.notna() & pool.price.le(budget)]
    if players is not None:
        pool = pool.loc[pool.min_players.le(players) & pool.max_players.ge(players)]
    if cooperative:
        pool = pool.loc[pool.cooperative_supported.eq(True)]
    return pool

def is_anchor(title, anchor):
    normalized = " ".join(title.casefold().split())
    return normalized == anchor[1:] if anchor.startswith("=") else anchor in normalized

audit_rows = []
for case_id, query, budget, num_players, cooperative, anchor in AUDIT_CASES:
    pool = eligible_games(games, budget, num_players, cooperative)
    hits = rag_search(query, max_price=budget, k=3, players=num_players,
                      cooperative_only=cooperative, exclude_expansions=True)
    assert len(hits) == min(3, len(pool))
    assert {hit["doc_id"] for hit in hits} <= set(pool.doc_id)
    full_catalog_matches = sum(is_anchor(title, anchor) for title in games.title) if anchor else None
    eligible_matches = sum(is_anchor(title, anchor) for title in pool.title) if anchor else None
    rank = next((i for i, hit in enumerate(hits, 1) if is_anchor(hit["title"], anchor)), None) if anchor else None
    if anchor:
        status = ("Named match absent" if not full_catalog_matches else
                  "Named match fails budget or evidence filter" if not eligible_matches else
                  "Named match in top 3" if rank is not None else
                  "Ranking miss on eligible named match")
    else:
        status = "No evidence-backed candidates" if pool.empty else "Manual relevance review needed"
    audit_rows.append({"id": case_id, "query": query, "eligible_count": len(pool),
                       "named_rank": rank, "audit_status": status,
                       "top3_titles": " | ".join(hit["title"] for hit in hits),
                       "top3_doc_ids": " | ".join(hit["doc_id"] for hit in hits)})

catalog_audit = pd.DataFrame(audit_rows)
audit_coverage = {
    "products": len(games),
    "historical numeric price": int(games.price.notna().sum()),
    "known player range": int(games.min_players.notna().sum()),
    "conflicting player ranges": int(games.players_conflict.sum()),
    "explicit cooperative evidence": int(games.cooperative_supported.eq(True).sum()),
}
print(audit_coverage)
print(dict(Counter(catalog_audit.audit_status)))
print(catalog_audit[["id", "eligible_count", "named_rank", "audit_status"]].to_string(index=False))
catalog_audit.to_csv(PROJECT / "evaluation/catalog_coverage_audit.csv", index=False)
