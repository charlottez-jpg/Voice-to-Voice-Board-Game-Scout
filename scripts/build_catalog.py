"""Build the Amazon 2020 board-game catalog and its FAISS index."""
import argparse
import json
from pathlib import Path

import pandas as pd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="Use an already downloaded Amazon 2020 CSV")
    args = parser.parse_args()
    PROJECT = Path(__file__).resolve().parents[1]
    for folder in ("data/processed", "indexes", "evaluation", "artifacts"):
        (PROJECT / folder).mkdir(parents=True, exist_ok=True)
    CONFIG = {"dataset": "promptcloud/amazon-product-dataset-2020"}

    if args.csv is None:
        import kagglehub

        dataset = Path(kagglehub.dataset_download(CONFIG["dataset"]))
        files = sorted(dataset.rglob("*.csv"))
        if len(files) != 1:
            parser.error("Expected one CSV. Select the source explicitly with --csv.")
        args.csv = files[0]
    raw = pd.read_csv(args.csv, low_memory=False)

    # Board-game catalog: preserve evidence and missing values.
    import re
    CATEGORY = "Toys & Games | Games & Accessories | Board Games"
    board_raw = raw.loc[raw["Category"].fillna("").str.strip().eq(CATEGORY)].copy()
    def clean_text(value):
        if pd.isna(value):
            return ""
        return re.sub(r"\s+", " ", str(value)).strip()
    def parse_price(value):
        text = clean_text(value)
        # Accept a single dollar amount only; ranges remain unknown.
        if re.fullmatch(r"\$?\s*\d[\d,]*(?:\.\d{1,2})?", text):
            return float(text.replace("$", "").replace(",", "").strip())
        return None

    products = pd.DataFrame(index=board_raw.index)
    products["id"] = board_raw["Uniq Id"].map(clean_text)
    products["doc_id"] = "amazon2020:" + products["id"]
    products["title"] = board_raw["Product Name"].map(clean_text)
    products["category"] = board_raw["Category"].map(clean_text)
    products["price_raw"] = board_raw["Selling Price"].map(clean_text)
    products["price"] = board_raw["Selling Price"].map(parse_price)
    products["currency"] = "USD"
    products["price_context"] = "Historical catalog price, January 2020; not verified current"
    products["brand"] = None
    products["rating"] = None
    products["ingredients"] = None
    products["features"] = board_raw["About Product"].map(clean_text)
    products["specifications"] = board_raw["Product Specification"].map(clean_text)
    products["technical_details"] = board_raw["Technical Details"].map(clean_text)
    products["source_url"] = board_raw["Product Url"].map(clean_text)
    products["source_dataset"] = "promptcloud/amazon-product-dataset-2020"
    products["source_row"] = board_raw.index
    products = products.loc[products["id"].ne("") & products["title"].ne("")].drop_duplicates("id").reset_index(drop=True)
    products["retrieval_text"] = products.apply(lambda r: "\n".join([
        "Title: " + r["title"], "Category: " + r["category"],
        "Features: " + r["features"], "Specifications: " + r["specifications"],
        "Technical details: " + r["technical_details"]]), axis=1)
    assert products["doc_id"].is_unique
    assert products["price"].dropna().ge(0).all()
    CONFIG["category"] = CATEGORY
    (PROJECT / "artifacts/config.json").write_text(json.dumps(CONFIG, indent=2))
    products.to_parquet(PROJECT / "data/processed/products.parquet", index=False)
    products.to_json(PROJECT / "data/processed/products.jsonl", orient="records", lines=True)
    summary = {"source_rows": len(board_raw), "unique_products": len(products),
               "numeric_price": int(products["price"].notna().sum()),
               "with_features": int(products["features"].ne("").sum()),
               "unknown_brand_and_rating": True}
    (PROJECT / "artifacts/board_games_quality.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    print("Price values requiring review:")

    # Semantic retrieval + metadata filtering. No LLM/API key required.
    import numpy as np
    import faiss
    from sentence_transformers import SentenceTransformer
    EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
    encoder = SentenceTransformer(EMBEDDING_MODEL)
    vectors = encoder.encode(products["retrieval_text"].tolist(), normalize_embeddings=True,
                             show_progress_bar=True).astype("float32")
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    faiss.write_index(index, str(PROJECT / "indexes/board_games.faiss"))
    np.save(PROJECT / "indexes/board_games_embeddings.npy", vectors)
    (PROJECT / "indexes/metadata.json").write_text(json.dumps({
        "embedding_model": EMBEDDING_MODEL, "normalized": True,
        "metric": "inner_product_cosine", "row_doc_ids": products["doc_id"].tolist()
    }, indent=2))

    def rag_search(query, max_price=None, k=5):
        if not isinstance(query, str) or not query.strip():
            raise ValueError("Provide a nonempty query.")
        if not isinstance(k, int) or not 1 <= k <= 20:
            raise ValueError("k must be an integer from 1 to 20.")
        if max_price is not None and (not np.isfinite(max_price) or max_price < 0):
            raise ValueError("max_price must be a finite nonnegative number.")
        # For this small corpus, rank all vectors before applying hard filters.
        q = encoder.encode([query], normalize_embeddings=True).astype("float32")
        scores, positions = index.search(q, len(products))
        result = products.iloc[positions[0]].copy()
        result["score"] = scores[0]
        if max_price is not None:
            result = result.loc[result["price"].notna() & result["price"].le(max_price)]
        result = result.head(k)
        fields = ["doc_id", "title", "price", "currency", "price_context",
                  "features", "specifications", "source_url", "score"]
        return json.loads(result[fields].to_json(orient="records"))

    hits = rag_search("cooperative board game for two players", max_price=30, k=5)
    assert all(h["price"] <= 30 for h in hits)
    assert all(h["doc_id"] in set(products["doc_id"]) for h in hits)
    assert rag_search("board game", max_price=0, k=5) == []
    print("Retrieval smoke checks passed: budget, citation IDs, empty-result handling.")
    print("Similarity is not proof that player count or cooperation constraints are met.")
    print("Next: extract evidence-backed game attributes and evaluate relevance.")
    # Conservative, evidence-backed attributes. Unknown is never treated as confirmed.
    NUMBER_WORDS = {"one":"1","two":"2","three":"3","four":"4","five":"5",
                    "six":"6","seven":"7","eight":"8","nine":"9","ten":"10",
                    "eleven":"11","twelve":"12"}
    def normalized_evidence(text):
        text = text.lower().replace("–", "-").replace("—", "-")
        for word, digit in NUMBER_WORDS.items():
            text = re.sub(r"\b" + word + r"\b", digit, text)
        return text

    def extract_attributes(row):
        fields = {f: row[f] for f in ["title","features","specifications"]}
        evidence = []
        ranges = set()
        cooperative = []
        requires = []
        standalone = []
        expansion = []
        for field, text in fields.items():
            # Keep original source fragments so every extracted value can be audited.
            for fragment in re.split(r"\|", text):
                fragment = fragment.strip()
                norm = normalized_evidence(fragment)
                found = re.findall(r"\b(\d{1,2})\s*(?:-|to)\s*(\d{1,2})\s*(?:-|\s)*players?\b", norm)
                if found:
                    for lo, hi in found:
                        if 1 <= int(lo) <= int(hi) <= 99:
                            ranges.add((int(lo), int(hi)))
                            evidence.append({"attribute":"players","field":field,"quote":fragment})
                else:
                    match = re.search(r"\b(\d{1,2})\s*(?:-|\s)*players?\b", norm)
                    # Open-ended 1+ players is not an exact maximum.
                    if match and not re.search(r"\b\d+\s+\d+\s+players?\b|\b(?:additional|extra|up to|at least|more than|less than)\b|\badd\b", norm):
                        number = int(match.group(1))
                        if 1 <= number <= 99:
                            ranges.add((number, number))
                            evidence.append({"attribute":"players","field":field,"quote":fragment})
                if re.search(r"\bco[- ]?operative\b", norm) and not re.search(
                        r"\b(?:not|non)[- ]+(?:a\s+)?co[- ]?operative|cooperative learning", norm):
                    # Require a gameplay context; don't match 'uncooperative' or learning claims.
                    if re.search(r"\bgame\b|\bplay\b|\bscenarios?\b|\badventure\b", norm):
                        cooperative.append(fragment)
                        evidence.append({"attribute":"cooperative","field":field,"quote":fragment})
                if re.search(r"\bnot (?:a )?stand[- ]?alone|\b(?:requires?|required|needs?)\b.{0,90}\b(?:base game|core set|core game|to play|gameplay)\b|\bcore game\b.{0,80}\brequired\b", norm):
                    requires.append(fragment)
                    evidence.append({"attribute":"requires_base_game","field":field,"quote":fragment})
                elif re.search(r"\bstand[- ]?alone\b", norm):
                    standalone.append(fragment)
                    evidence.append({"attribute":"standalone","field":field,"quote":fragment})
                if re.search(r"\bexpansion\b", norm) and (field == "title" or re.search(
                        r"\b(?:this|an|the) expansion\b|\bexpansion[;:]|\bexpansion for\b", norm)):
                    expansion.append(fragment)
                    evidence.append({"attribute":"expansion_candidate","field":field,"quote":fragment})
        player_range = next(iter(ranges)) if len(ranges) == 1 else (None, None)
        return {"min_players":player_range[0], "max_players":player_range[1],
                "players_conflict":len(ranges)>1,
                "cooperative_supported":True if cooperative else None,
                "requires_base_game":True if requires else (False if standalone else None),
                "expansion_candidate":bool(expansion),
                "attribute_evidence":evidence}

    attributes = pd.DataFrame([extract_attributes(row) for row in products.to_dict("records")])
    games = pd.concat([products, attributes], axis=1)
    games.to_json(PROJECT / "data/processed/board_games_enriched.jsonl", orient="records", lines=True)
    print("Attribute coverage:", json.dumps({
        "products":len(games), "known_player_range":int(games.min_players.notna().sum()),
        "cooperative_supported":int(games.cooperative_supported.eq(True).sum()),
        "requires_base_game":int(games.requires_base_game.eq(True).sum()),
        "expansion_candidates":int(games.expansion_candidate.sum()),
        "player_conflicts":int(games.players_conflict.sum())}, indent=2))
    # Filter candidate games on supported attributes before returning recommendations.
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
        q = encoder.encode([query], normalize_embeddings=True).astype("float32")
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

    # Behavioral regression checks from actual failure cases.
    def fixture(text, title="Test game"):
        return extract_attributes({"title":title,"features":text,"specifications":""})
    assert fixture("For 2 to 6 players")["min_players"] == 2
    assert fixture("For 2 4 Players")["min_players"] is None
    assert fixture("Co-operative 2 player game for ages 10+")["min_players"] == 2
    assert fixture("Cooperative learning, contains four complete games")["cooperative_supported"] is None
    assert fixture("", "The Uncooperative Board Game")["cooperative_supported"] is None
    assert fixture("Not a standalone game - needs the base game to play")["requires_base_game"] is True

    hits = rag_search("cooperative board game for two players", max_price=30,
                      players=2, cooperative_only=True, k=5)
    assert hits, "Expected at least one evidence-backed match."
    assert any(h["title"] == "Fox In The Forest Duet" for h in hits)
    for hit in hits:
        assert hit["price"] <= 30 and hit["min_players"] <= 2 <= hit["max_players"]
        assert hit["cooperative_supported"] is True
        assert hit["standalone_status"] != "requires_base_game"
        assert hit["attribute_evidence"]
        source = games.loc[games.doc_id.eq(hit["doc_id"])].iloc[0]
        assert all(ev["quote"] in source[ev["field"]] for ev in hit["attribute_evidence"])
    assert rag_search("board game", max_price=0) == []
    print("Filtered query: cooperative game, 2 players, historical price <= $30")
    for hit in hits:
        print("\n", hit["title"], "|", hit["doc_id"])
        for ev in hit["attribute_evidence"]:
            if ev["attribute"] in {"players","cooperative"}:
                print(ev["attribute"] + ":", ev["quote"])
    print("\nPASS: extraction edge cases, constraint filters, source quotes, citations and empty results.")
    (PROJECT / "evaluation/filtered_retrieval_smoke.json").write_text(json.dumps({
        "status":"passed", "query":"cooperative board game for two players",
        "filters":{"max_price":30,"players":2,"cooperative_only":True},
        "results":hits, "limitation":"Smoke checks are not a relevance benchmark or ProofAgent evaluation."
    }, indent=2))


if __name__ == "__main__":
    main()
