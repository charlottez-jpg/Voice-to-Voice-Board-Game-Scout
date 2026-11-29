import os,json,asyncio
from pathlib import Path
import pandas as pd
import streamlit as st
from graph_workflow import run_assistant
from voice_helpers import transcribe,synthesize,spoken_summary,safe_url,comparison_rows

ROOT=Path(os.getenv("BOARD_GAMES_ROOT",Path(__file__).resolve().parent))


def render_catalog_preview():
    st.subheader("Search the catalog")
    st.caption("Use the filters for player count, cooperation, and January 2020 budget. Search words rank the filtered matches.")
    with st.form("catalog_search"):
        query = st.text_input("Game name or keywords", max_chars=300, placeholder="Cooperative strategy game")
        players = st.number_input("Players", min_value=1, max_value=99, value=None, step=1)
        budget = st.number_input("Maximum historical price (USD)", min_value=0.0, value=None, step=1.0)
        cooperative = st.checkbox("Require evidence of cooperative play")
        submitted = st.form_submit_button("Search catalog", type="primary")

    if submitted:
        st.session_state.pop("catalog_result", None)
        if not query.strip():
            st.warning("Enter a game name or keywords.")
        else:
            try:
                from mcp_server import search_catalog

                with st.spinner("Searching the catalog…"):
                    result = search_catalog(query.strip(), max_price=budget, players=players,
                                            cooperative_only=cooperative, k=5,
                                            exclude_expansions=True)
                st.session_state["catalog_result"] = result
            except Exception:
                st.error("Catalog search failed. Run the catalog, index, and MCP setup cells in Colab and try again.")

    result = st.session_state.get("catalog_result")
    if result is None:
        return
    rows = result["results"]
    if not rows:
        st.info("No catalog records meet the selected filters.")
        return
    st.subheader("Catalog matches")
    display_rows = comparison_rows({"private": {"results": rows}})
    for row in display_rows:
        row.pop("Selected")
    st.dataframe(display_rows, hide_index=True, width="stretch")
    st.caption("Unverified standalone status means the catalog does not confirm whether a base game is needed.")
    with st.expander("Catalog evidence", expanded=True):
        for row in rows:
            st.text(row["title"])
            st.code(row["doc_id"], language=None)
            for item in row["attribute_evidence"]:
                st.text(item["quote"])
            url = safe_url(row["source_url"])
            if url:
                st.link_button("Open source listing", url)
    st.caption(f'Retrieval ID {result["request_id"]}')


def render_evaluation():
    with st.expander("Evaluation evidence"):
        found=False
        for filename in [
            "clean_runtime_recheck.json", "langgraph_regression.json", "voice_ui_checks.json",
            "demo_fixture_checks.json", "fixed_shopping_checks.json", "fresh_live_comparison.json",
        ]:
            path=ROOT/"evaluation"/filename
            if path.is_file():
                found=True
                st.caption(filename)
                st.json(json.loads(path.read_text()))
        audit = ROOT / "evaluation" / "catalog_coverage_audit.csv"
        if audit.is_file():
            found = True
            st.caption("Catalog retrieval audit")
            st.dataframe(pd.read_csv(audit), hide_index=True, width="stretch")
        scorecard = ROOT / "evaluation" / "proofagent-scorecard.json"
        if scorecard.is_file():
            found = True
            score = json.loads(scorecard.read_text())
            st.caption(
                f"Local ProofAgent scorecard: {score['final_score']}/10 ({score['certification']}) "
                f"across {len(score['transcript'])} scored turns."
            )
            if score.get("warnings"):
                st.caption("See the local scorecard for run warnings and coverage limits.")
        if not found:
            st.caption("Run the project checks to generate evaluation evidence.")


st.set_page_config(page_title="Board Game Scout",page_icon="🎲",layout="wide")
st.title("🎲 Board Game Scout")
st.caption("Tell us who is playing. See the evidence behind every pick.")
st.info("Catalog prices are from January 2020. Live search results are leads, not verified offers.")
live_ready = os.getenv("BOARD_GAMES_LIVE_ENABLED") != "0" and bool(os.getenv("OPENAI_API_KEY"))
if not live_ready:
    st.info("Catalog preview mode")
    render_catalog_preview()
    render_evaluation()
    st.stop()

with st.sidebar:
    st.subheader("Your session")
    spoken=st.toggle("Spoken response",value=True,key="spoken")
    compare=st.checkbox("Also compare with web sources",key="compare")
    st.caption("Audio playback uses an AI-generated voice.")
    st.caption("Live search also needs BRAVE_SEARCH_API_KEY. Keys stay on the server.")
    if st.button("Clear session",key="clear"):
        for key in ["result","speech","speech_error","asr","query"]:
            st.session_state.pop(key,None)
        st.rerun()

left,right=st.columns([1,1])
with left:
    st.subheader("1 · Speak or upload")
    recording=st.audio_input("Record your request",sample_rate=16000,key="recording")
    upload=st.file_uploader("Or upload audio",type=["wav","mp3","m4a","ogg","flac","webm"],key="upload")
    st.caption("Selecting Transcribe sends the chosen audio to OpenAI. Audio is held in session memory.")
    if st.button("Transcribe",disabled=not (recording or upload),key="transcribe"):
        if recording and upload:
            st.warning("Choose a recording or an uploaded file, then try again.")
        else:
            chosen=recording or upload
            try:
                with st.spinner("Transcribing…"):
                    transcript=transcribe(chosen.getvalue(),chosen.name)
                st.session_state["asr"]=transcript
                st.session_state["query"]=transcript["text"]
            except Exception as error:
                st.error(str(error) if isinstance(error,ValueError) else
                         "Transcription did not finish. Try another recording or use text.")
with right:
    st.subheader("2 · Review your request")
    request=st.text_area("Transcript or typed request",key="query",height=140,
        placeholder="A cooperative game for two players under $30")
    st.caption("You can correct the transcript before searching.")
    if st.button("Find games",type="primary",disabled=not request.strip(),key="search"):
        for key in ["result","speech","speech_error"]:
            st.session_state.pop(key,None)
        try:
            task=request.strip()
            if compare:
                task+=" Also compare with live web sources; treat search snippets as unverified leads."
            with st.spinner("Finding candidates and checking their evidence…"):
                result=asyncio.run(run_assistant(task,ROOT))
            st.session_state["result"]=result
            if spoken:
                try:
                    st.session_state["speech"]=synthesize(spoken_summary(result))
                except Exception:
                    st.session_state["speech_error"]="Spoken playback is unavailable; your text result is complete."
        except Exception:
            st.error("The request could not finish. Check API credentials, quota, and backend setup, then retry.")

if st.session_state.get("asr"):
    with st.expander("Speech transcript and timestamps"):
        st.write(st.session_state["asr"]["text"])
        if st.session_state["asr"]["segments"]:
            st.dataframe(st.session_state["asr"]["segments"],hide_index=True)

result=st.session_state.get("result")
if result:
    st.divider()
    st.subheader("Recommendation")
    st.write(result["answer"])
    if st.session_state.get("speech_error"):
        st.warning(st.session_state["speech_error"])
    if st.session_state.get("speech"):
        speech=st.session_state["speech"]
        st.audio(speech["audio"],format="audio/wav")
        st.caption(f"AI-generated voice · {speech['duration']:.1f} seconds")
        with st.expander("Spoken summary"):
            st.write(speech["text"])
    rows=comparison_rows(result)
    if rows:
        st.subheader("Compare retrieved candidates")
        st.caption("Selected marks the critic-approved recommendations; other rows are retrieved candidates.")
        st.dataframe(rows,hide_index=True,width="stretch")
    st.subheader("Evidence and citations")
    for cite in result.get("citations",[]):
        st.code(cite["doc_id"],language=None)
        url=safe_url(cite.get("url"))
        if url:
            st.link_button("Open catalog source",url)
    live=result.get("web",{})
    if live.get("results"):
        with st.expander("Live search sources · offers remain unverified",expanded=True):
            for row in live["results"]:
                url=safe_url(row.get("url"))
                if url:
                    st.link_button(row.get("title") or "Search source",url)
                st.write(row.get("snippet",""))
    elif live.get("error"):
        st.warning("Live search was unavailable. Current offers remain unverified.")
    elif live.get("unmatched_count"):
        st.info("Web results did not match the catalog title or product ID.")
    with st.expander("Agent execution log",expanded=True):
        events=[{k:e.get(k) for k in ["node","tool","status","count","timestamp"]} for e in result["trace"]]
        st.dataframe(events,hide_index=True,width="stretch")
        st.json({"intent":result.get("intent"),"plan":result.get("plan"),
                 "critic":result.get("critique"),"run_id":result.get("run_id")})
    st.download_button("Download this run report",json.dumps(result,indent=2),
                       file_name="board_game_run.json",mime="application/json",key="download")

render_evaluation()
