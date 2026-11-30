"""Streamlit storefront for the Board Game Scout catalog and voice assistant."""

import asyncio
import json
import os
from base64 import b64encode
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

import httpx
import pandas as pd
import streamlit as st

from graph_workflow import catalog_game_title, run_assistant
from voice_helpers import comparison_rows, retailer_link, safe_url, synthesize, transcribe

ROOT = Path(os.getenv("BOARD_GAMES_ROOT", Path(__file__).resolve().parent))
RESULT_KEYS = ("result", "speech", "speech_error", "submitted_request", "search_progress")
PHOTO_HOSTS = {"images-na.ssl-images-amazon.com", "m.media-amazon.com"}
REPORTS = {
    "Fixed scenario results": "fixed_shopping_checks.json",
    "Fresh live comparison": "fresh_live_comparison.json",
    "Demo fixture checks": "demo_fixture_checks.json",
    "Live demo checks": "live_demo_checks.json",
    "MCP integration": "clean_runtime_recheck.json",
    "LangGraph regression": "langgraph_regression.json",
    "Voice UI checks": "voice_ui_checks.json",
}

SEARCH_TILES = {
    "catalog": "Catalog",
    "retailers": "Retailers",
    "evidence": "Evidence",
    "ready": "Ready",
}
SEARCH_STATUS = {
    "request": "Reading your request",
    "catalog": "Looking for matching games",
    "retailers": "Checking retailer listings",
    "evidence": "Reviewing evidence and checking the reply",
    "audio": "Preparing the spoken reply",
    "confirm": "Waiting for you to confirm the title",
    "ready": "Reply ready",
}

STYLE = """
<style>
.stApp { background: #f5f6f0; }
[data-testid="stHeader"] { background: #f5f6f0; }
[data-testid="stMainBlockContainer"] { max-width: 1120px; padding-top: 2.8rem; }
.st-key-scout_intro {
    border-left: 5px solid #12746a;
    padding: .15rem 0 .25rem 1.05rem;
    margin: .1rem 0 1.15rem;
}
.st-key-scout_intro h1 { color: #153530; font-size: clamp(2rem, 4.7vw, 3.7rem); line-height: 1.02; }
.st-key-scout_intro p { color: #405650; font-size: 1.08rem; margin: .15rem 0 0; }
.st-key-scout_search, .st-key-scout_answer, [class*="st-key-scout_card_"] {
    background: #fff;
    border-radius: 16px;
}
[class*="st-key-scout_card_"] [data-testid="stText"] {
    color: #153530;
    font-size: 1.1rem;
    font-weight: 700;
    white-space: normal;
    overflow-wrap: anywhere;
}
[class*="st-key-scout_card_"] [data-testid="stMarkdownContainer"] strong { color: #176a50; }
.scout-cover {
    align-items: center;
    background: #f5f6f0;
    border-radius: 10px;
    display: flex;
    height: 174px;
    justify-content: center;
    margin: 0;
    padding: .7rem;
}
.scout-cover img { height: 100%; max-width: 100%; object-fit: contain; }
.scout-cover span { color: #405650; font-size: .85rem; }
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] {
    background: #116a5e !important;
    border-color: #116a5e !important;
    color: #fff !important;
    font-weight: 650;
}
[data-testid="stBaseButton-primary"]:hover,
[data-testid="stBaseButton-primaryFormSubmit"]:hover { background: #0d554b !important; }
[role="tab"][aria-selected="true"] { color: #116a5e; }
.scout-track {
    border: 1px solid #dce5d7;
    background: #f9f8ef;
    border-radius: 12px;
    padding: .7rem .8rem .65rem;
    max-width: 33rem;
}
.scout-tiles { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .3rem; }
.scout-tile {
    position: relative; display: grid; align-items: end; text-align: center;
    min-height: 3rem; border: 1px solid #e3e9da; background: #eff2e7;
    border-radius: 7px; color: #3e554d; font-size: .75rem; font-weight: 650;
    padding: .2rem .1rem; line-height: 1.15;
}
.scout-tile--visited { background: #e1ecdf; border-color: #cbdcc9; }
.scout-tile[aria-current="step"] { background: #e1ecdf; border-color: #247465; color: #183e33; }
.scout-tile--skipped { background: transparent; border-style: dashed; }
.scout-meeple {
    position: absolute; top: .28rem; left: calc(50% - .7rem); width: 1.4rem; height: 1.35rem;
    filter: drop-shadow(0 2px 0 #78431350);
}
.scout-meeple::before, .scout-meeple::after {
    content: ""; position: absolute; background: #b65320;
}
.scout-meeple::before {
    top: 0; left: .48rem; width: .44rem; height: .48rem; border-radius: 50%;
}
.scout-meeple::after {
    inset: .37rem 0 0;
    clip-path: polygon(36% 0, 64% 0, 100% 36%, 92% 57%, 69% 48%,
        80% 100%, 59% 100%, 50% 68%, 41% 100%, 20% 100%, 31% 48%, 8% 57%, 0 36%);
}
.scout-track--moving .scout-meeple { animation: scout-hop 1.2s ease-in-out infinite; }
@keyframes scout-hop { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-3px); } }
@media (prefers-reduced-motion: reduce) {
    .scout-track--moving .scout-meeple { animation: none; }
}
.scout-track-status { color: #354f46; margin: .5rem 0 0; font-size: .84rem; }
@media (max-width: 630px) {
    [data-testid="stMainBlockContainer"] { padding: 1.9rem 1rem 3rem; }
    .st-key-scout_results [data-testid="stHorizontalBlock"],
    .st-key-scout_search [data-testid="stHorizontalBlock"] { flex-direction: column; gap: .5rem; }
    .st-key-scout_results [data-testid="stColumn"],
    .st-key-scout_search [data-testid="stColumn"] { width: 100% !important; flex: 1 1 auto !important; }
}
</style>
"""


def clear_results():
    for key in RESULT_KEYS:
        st.session_state.pop(key, None)


def reset_search():
    clear_results()
    for key in ("query", "asr", "recording", "upload", "audio_source"):
        st.session_state.pop(key, None)


def catalog_photo(doc_id, photos):
    url = safe_url(photos.get(doc_id))
    if url:
        parsed = urlsplit(url)
        if parsed.hostname in PHOTO_HOSTS and parsed.path.startswith("/images/I/"):
            return url
    return None


@st.cache_data(ttl=300, max_entries=128, show_spinner=False)
def fetch_catalog_photo(url):
    if not url:
        return None
    content = bytearray()
    try:
        with httpx.stream("GET", url, timeout=3, follow_redirects=False) as response:
            response.raise_for_status()
            if not response.headers.get("content-type", "").lower().startswith("image/jpeg"):
                return None
            for chunk in response.iter_bytes():
                if len(content) + len(chunk) > 1_000_000:
                    return None
                content.extend(chunk)
    except (httpx.HTTPError, ImportError):
        return None
    return bytes(content) if content.startswith(b"\xff\xd8") else None


def render_product_cards(rows, products):
    sources = {row["doc_id"]: row.get("source_url") for row in products}
    photo_path = ROOT / "catalog_photos.json"
    photos = json.loads(photo_path.read_text()) if photo_path.is_file() else {}
    with st.container(key="scout_results"):
        st.caption("Catalog prices are from January 2020.")
        for offset in range(0, len(rows), 2):
            columns = st.columns(2)
            for index, row in enumerate(rows[offset:offset + 2], start=offset):
                with columns[index - offset], st.container(border=True, key=f"scout_card_{index}"):
                    photo = fetch_catalog_photo(catalog_photo(row["Document ID"], photos))
                    cover = (
                        f'<img src="data:image/jpeg;base64,{b64encode(photo).decode("ascii")}" '
                        f'alt="{escape(row["Game"], quote=True)} product photo">'
                        if photo else "<span>Photo unavailable</span>"
                    )
                    st.html(f'<figure class="scout-cover">{cover}</figure>')
                    st.text(row["Game"])
                    price = row["Catalog price (Jan 2020, USD)"]
                    st.markdown(f"**${price:,.2f}**" if price is not None else "**Price unavailable**")
                    players = row["Players"]
                    facts = [f"{players} players" if players != "Unknown" else "Player count unverified"]
                    if row["Cooperative"] == "Supported":
                        facts.append("Cooperative play")
                    st.caption(" · ".join(facts))
                    url = safe_url(sources.get(row["Document ID"]))
                    if url:
                        st.link_button("View listing", url)


def render_catalog_sources(rows):
    for row in rows:
        st.text(row["title"])
        seen = set()
        for item in row.get("attribute_evidence", []):
            quote = item["quote"]
            if quote not in seen:
                st.text(quote)
                seen.add(quote)
        st.caption(row["doc_id"])
        url = safe_url(row.get("source_url"))
        if url:
            st.link_button("View catalog listing", url)
    if rows:
        st.caption("Standalone status is unverified where the catalog is missing evidence.")


def render_catalog_preview(container_key="scout_search"):
    with st.container(border=True, key=container_key):
        st.caption("Catalog preview")
        with st.form("catalog_search", border=False):
            search_field, search_button = st.columns([4, 1], vertical_alignment="bottom")
            with search_field:
                query = st.text_input(
                    "Search board games", max_chars=300, placeholder="Search board games",
                    label_visibility="collapsed",
                )
            with search_button:
                submitted = st.form_submit_button("Search catalog", type="primary", width="stretch")
            players_column, budget_column = st.columns(2)
            with players_column:
                players = st.number_input("Players", min_value=1, max_value=99, value=None, step=1)
            with budget_column:
                budget = st.number_input("Max catalog price (USD)", min_value=0.0, value=None, step=1.0)
            cooperative = st.checkbox("Cooperative games only")

    if submitted:
        st.session_state.pop("catalog_result", None)
        if not query.strip():
            st.warning("Enter a game name or keywords.")
        else:
            try:
                from mcp_server import search_catalog

                with st.spinner("Searching the catalog…"):
                    result = search_catalog(query.strip(), max_price=budget, players=players,
                                            cooperative_only=cooperative, k=5, exclude_expansions=True)
                st.session_state["catalog_result"] = result
                st.session_state["catalog_query"] = query.strip()
            except Exception:
                st.error("Catalog search failed. Build the catalog and index, then try again.")

    result = st.session_state.get("catalog_result")
    if result is None:
        return
    rows = result["results"]
    st.subheader("Catalog results")
    st.caption(f"Search: {st.session_state.get('catalog_query', '')}")
    if not rows:
        st.info("No catalog games match these filters. Try another search or adjust the filters.")
        return
    display_rows = comparison_rows({"private": {"results": rows}})
    for row in display_rows:
        row.pop("Selected")
    render_product_cards(display_rows, rows)
    compare_tab, sources_tab = st.tabs(["Compare", "Sources"])
    with compare_tab:
        st.dataframe(display_rows, hide_index=True, width="stretch")
    with sources_tab:
        render_catalog_sources(rows)
        st.caption(f'Retrieval ID {result["request_id"]}')


def render_evaluation():
    with st.expander("Evaluation evidence"):
        reports = {
            label: ROOT / "evaluation" / name
            for label, name in REPORTS.items()
            if (ROOT / "evaluation" / name).is_file()
        }
        audit = ROOT / "evaluation" / "catalog_coverage_audit.csv"
        scorecard = ROOT / "evaluation" / "proofagent-scorecard.json"
        if scorecard.is_file():
            score = json.loads(scorecard.read_text())
            st.caption(
                f"Local ProofAgent scorecard: {score['final_score']}/10 ({score['certification']}) "
                f"across {len(score['transcript'])} scored turns."
            )
            if score.get("warnings"):
                st.caption("See the local scorecard for run warnings and coverage limits.")
        if reports:
            label = st.selectbox("Choose a report", list(reports))
            st.json(json.loads(reports[label].read_text()), expanded=False)
        if audit.is_file():
            st.caption("Catalog retrieval audit")
            st.dataframe(pd.read_csv(audit), hide_index=True, width="stretch")
        if not reports and not audit.is_file() and not scorecard.is_file():
            st.caption("Run the project checks to generate evaluation evidence.")


def render_recording():
    with st.expander("Use your voice"):
        source = st.radio("Audio source", ["Record", "Upload"], horizontal=True, key="audio_source")
        if source == "Record":
            chosen = st.audio_input("Record your request", sample_rate=16000, key="recording")
        else:
            chosen = st.file_uploader("Upload audio", type=["wav", "mp3", "m4a", "ogg", "flac", "webm"],
                                      key="upload")
        st.caption("Transcribe sends your audio to OpenAI.")
        if st.button("Transcribe", disabled=chosen is None, key="transcribe"):
            try:
                with st.spinner("Transcribing…"):
                    transcript = transcribe(chosen.getvalue(), chosen.name)
                clear_results()
                st.session_state["asr"] = transcript
                st.session_state["query"] = transcript["text"]
            except Exception as error:
                st.error(str(error) if isinstance(error, ValueError) else
                         "Transcription did not finish. Try another recording or type your search.")


def search_track_html(step, visited):
    active = {"request": "catalog", "confirm": "catalog", "audio": "ready"}.get(step, step)
    tiles = []
    for tile, label in SEARCH_TILES.items():
        classes = ["scout-tile"]
        if tile in visited:
            classes.append("scout-tile--visited")
        skipped = tile == "retailers" and tile not in visited and step in {"evidence", "audio", "ready"}
        if skipped:
            classes.append("scout-tile--skipped")
        current = ' aria-current="step"' if tile == active else ""
        description = f' aria-label="{label} skipped"' if skipped else ""
        meeple = '<span class="scout-meeple" aria-hidden="true"></span>' if tile == active else ""
        tiles.append(f'<div role="listitem" class="{" ".join(classes)}"{current}{description}>{meeple}{label}</div>')
    moving = " scout-track--moving" if step not in {"ready", "confirm"} else ""
    return (
        f'<div class="scout-track{moving}"><div class="scout-tiles" role="list" aria-label="Search steps">'
        f'{"".join(tiles)}</div><p class="scout-track-status" role="status">{SEARCH_STATUS[step]}</p></div>'
    )


def render_live_search():
    with st.container(border=True, key="scout_search"):
        render_recording()
        request = st.text_area(
            "Search board games", key="query", height=85,
            placeholder="Try: a cooperative game for two players under $30",
        )
        if transcript := st.session_state.get("asr"):
            st.caption("Transcript ready. You can edit it before searching.")
            if transcript["segments"]:
                with st.expander("Transcript timestamps"):
                    st.dataframe(transcript["segments"], hide_index=True)
        with st.popover("Search options"):
            spoken = st.toggle("Spoken response", value=True, key="spoken")
            compare = st.checkbox("Also compare with web sources", key="compare")
            if compare and not os.getenv("BRAVE_SEARCH_API_KEY"):
                st.caption("Web comparison requires a Brave Search key.")
            st.button("Clear search", key="clear", on_click=reset_search)
        st.caption("Search sends your request, retrieved evidence, and reply to ProofAgent for safety checks.")
        nano_configured = bool(os.getenv("NANO_KEY", "").strip())
        if not nano_configured:
            st.warning("Configure NANO_KEY to enable protected live recommendations.")
        search_clicked = st.button("Find games", type="primary",
                                   disabled=not nano_configured or not request.strip(), key="search")
        progress = st.empty()
        if search_clicked:
            submit_live_search(request.strip(), compare=compare, spoken=spoken, progress=progress)
        elif request.strip() == st.session_state.get("submitted_request"):
            if saved := st.session_state.get("search_progress"):
                progress.html(search_track_html(*saved))
        result = st.session_state.get("result", {})
        if nano_configured and request.strip() == st.session_state.get("submitted_request"):
            for index, title in enumerate(result.get("title_suggestions", [])):
                if st.button(f"Confirm {title}", key=f"confirm_title_{index}"):
                    submit_live_search(request.strip(), compare=compare, spoken=spoken, progress=progress,
                                       confirmed_title=title)
                    st.rerun()
        return nano_configured


def submit_live_search(request, *, compare, spoken, progress, confirmed_title=None):
    clear_results()
    task = request
    if compare:
        task += " Also compare with live web sources; treat search snippets as unverified leads."
    if confirmed_title:
        task += f"\nConfirmed game title: {confirmed_title}"
    visited = []
    current = None

    def show_step(step):
        nonlocal current
        if step == current:
            return
        current = step
        if step in SEARCH_TILES and step not in visited:
            visited.append(step)
        progress.html(search_track_html(step, visited))

    show_step("request")
    try:
        result = asyncio.run(run_assistant(task, ROOT, include_speech=spoken, on_progress=show_step))
    except Exception:
        progress.empty()
        st.error("The search couldn’t finish. Check your API credentials and try again.")
        return

    st.session_state["result"] = result
    st.session_state["submitted_request"] = request
    if spoken and "spoken_text" in result:
        if not result["spoken_text"]:
            st.session_state["speech_error"] = "ProofAgent withheld the spoken summary."
        else:
            show_step("audio")
            try:
                st.session_state["speech"] = synthesize(result["spoken_text"])
            except Exception:
                st.session_state["speech_error"] = "Spoken playback is unavailable. The written answer is ready."

    if "catalog_preview_available" in result:
        progress.empty()
        return
    final_step = "confirm" if result.get("title_suggestions") else "ready"
    show_step(final_step)
    st.session_state["search_progress"] = (final_step, tuple(visited))


def live_offer_links(result):
    titles = {row["doc_id"]: catalog_game_title(row["title"])
              for row in result.get("private", {}).get("results", [])}
    links = {}
    for lead in result.get("web", {}).get("results", []):
        link = retailer_link(lead, titles.get(lead.get("catalog_doc_id")))
        if link:
            label, url = link
            links[url] = label
    return links


def render_live_sources(result):
    cited = {cite["doc_id"] for cite in result.get("citations", [])}
    private = result.get("private", {}).get("results", [])
    render_catalog_sources([row for row in private if row["doc_id"] in cited])
    private_ids = {row["doc_id"] for row in private}
    for cite in result.get("citations", []):
        if cite["doc_id"] not in private_ids:
            st.caption(cite["doc_id"])
            url = safe_url(cite.get("url"))
            if url:
                st.link_button("View catalog listing", url)
    live = result.get("web", {})
    if live.get("results"):
        st.markdown("**Web leads**")
        st.caption("Current prices and stock remain unverified.")
        for url, label in live_offer_links(result).items():
            st.link_button(label, url)
        for row in live["results"]:
            st.text(row.get("snippet", ""))
    elif live.get("error"):
        st.warning("Live search was unavailable. Current offers remain unverified.")
    elif live.get("unmatched_count"):
        st.info("Web results did not match the catalog title or product ID.")


def render_live_results(result):
    st.subheader("Search results")
    rows = comparison_rows(result)
    top_rows = [row for row in rows if row["Selected"]]
    if top_rows:
        render_product_cards(top_rows, result.get("private", {}).get("results", []))

    with st.container(border=True, key="scout_answer"):
        st.markdown("**Scout’s recommendation**")
        st.write(result["answer"])
        if st.session_state.get("speech_error"):
            st.warning(st.session_state["speech_error"])
        if st.session_state.get("speech"):
            speech = st.session_state["speech"]
            st.audio(speech["audio"], format="audio/wav")
            st.caption(f"AI-generated voice · {speech['duration']:.1f} seconds")
            with st.expander("Spoken summary"):
                st.write(speech["text"])

    compare_tab, sources_tab, trace_tab = st.tabs(["Compare", "Sources", "Agent trace"])
    with compare_tab:
        if rows:
            st.dataframe(rows, hide_index=True, width="stretch")
        elif not result.get("title_suggestions"):
            st.caption("No catalog candidates to compare.")
        if result.get("plan", {}).get("use_web") and not result.get("title_suggestions"):
            live = result.get("web", {})
            st.markdown("**Current offers**")
            status = "Unverified"
            if live.get("error"):
                status = "Search unavailable"
            st.write(f"Current price: {status} · Current stock: {status}")
            links = live_offer_links(result)
            for url, label in links.items():
                st.link_button(label, url)
            if not links and not live.get("error"):
                st.caption("No clickable retailer links available.")
    with sources_tab:
        render_live_sources(result)
    with trace_tab:
        events = [{k: e.get(k) for k in ("node", "check", "tool", "source_tool", "status", "count", "timestamp")}
                  for e in result["trace"]]
        st.dataframe(events, hide_index=True, width="stretch")
        with st.expander("Run details"):
            st.json({key: result.get(key) for key in ("intent", "plan", "critique", "run_id")})
        st.download_button("Download run report", json.dumps(result, indent=2),
                           file_name="board_game_run.json", mime="application/json", key="download")


st.set_page_config(page_title="Board Game Scout", layout="wide")
st.markdown(STYLE, unsafe_allow_html=True)
with st.container(key="scout_intro"):
    st.title("Board Game Scout")
    st.write("Find a game for your table.")

live_ready = os.getenv("BOARD_GAMES_LIVE_ENABLED") != "0" and bool(os.getenv("OPENAI_API_KEY"))
if live_ready:
    nano_configured = render_live_search()
    result = st.session_state.get("result")
    if result:
        render_live_results(result)
    if not nano_configured or (result and result.get("catalog_preview_available")):
        with st.expander("Search the catalog preview"):
            render_catalog_preview(container_key="scout_catalog_preview")
else:
    render_catalog_preview()

render_evaluation()
