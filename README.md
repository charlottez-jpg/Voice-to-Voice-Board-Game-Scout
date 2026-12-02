# Board Game Scout

Board Game Scout is a voice-to-voice shopping assistant for board games. Speak or upload a game request, review the transcript, and get cited recommendations with an optional spoken summary. The catalog preview also supports keyword search and explicit filters without API keys.

## Run locally

Use Python 3.11 or 3.12 from the repository root.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/build_catalog.py
python scripts/run_demo_checks.py
python -m unittest discover -s tests
python scripts/audit_catalog.py
BOARD_GAMES_LIVE_ENABLED=0 python -m streamlit run streamlit_app.py
```

The build downloads [Amazon Product Dataset 2020](https://www.kaggle.com/datasets/promptcloud/amazon-product-dataset-2020) via KaggleHub. To use an existing download, run `python scripts/build_catalog.py --csv /path/to/amazon_products.csv`. The raw dataset, embeddings, and run logs are generated locally.

To enable live voice, copy `.env.example` to `.env`, set `BOARD_GAMES_LIVE_ENABLED=1`, configure `OPENAI_API_KEY` and `NANO_KEY` (a ProofAgent Guardrail key), and load the environment before launching Streamlit. Brave is required for the live web follow-up. Use your shell or your secret manager for credentials. In Colab, use Colab Secrets.

```bash
set -a
source .env
set +a
python -m streamlit run streamlit_app.py
```

Live transcription, model inference, synthesis, and web search may use paid API credits. Open the local Streamlit URL shown in your terminal. The source-only Colab copy is in [notebooks/Board_Game_Assistant_LangGraph.ipynb](notebooks/Board_Game_Assistant_LangGraph.ipynb).

## How it works

```mermaid
flowchart TD
    Voice["Microphone or audio upload"] --> ASR["Whisper transcription"]
    ASR --> Router["LangGraph router and planner"]
    Router --> Retrieve["MCP retrieval and optional web search"]
    Retrieve --> Critic["Answerer and citation critic"]
    Critic --> UI["Cited Streamlit result"]
    Critic --> TTS["Short spoken reply"]
```

- The catalog build selects the Board Games category, deduplicates product IDs, preserves missing fields, and derives player range, cooperation, and base-game status from catalog excerpts. MiniLM embeddings index titles, features, and specifications in FAISS. Metadata filters enforce supported constraints before selecting the highest-ranked matches.
- `mcp_server.py` exposes `rag.search` and `web.search` over stdio. Run `python mcp_server.py` from an MCP client after building the index. LangGraph discovers both tools at run time. The Brave adapter caches results and logs requests, responses, and source links locally.
- Catalog prices come from January 2020. A matched web title or Amazon product ID is a source lead. Current price and stock require separate verification.
- The live assistant calls the remote [ProofAgent Nano MCP guardrail](https://www.proofagent.ai/docs/guardrail) on the submitted text or transcript, each search’s arguments before the tool runs, each retrieved result before the graph uses it, and the written and spoken replies before release. Allowed and masked content proceeds with Nano's returned value. Block, review, or service failure withholds the affected content. The Agent trace shows the check and decision. Catalog preview and offline fixtures work without a Nano key.

The answerer selects private document IDs and excerpts. The critic checks citation membership and supported constraints, allows a bounded revision, and falls back if it still cannot ground the answer.
- The live UI is a poster-style bento layout: a nav bar, a “Find your next game night.” hero with three perk cards, the table photo, a peeking cat mascot and a spinning cat badge, side-by-side “Ask Scout” and voice tiles, the meeple progress board, a results bento (top-pick card with its evidence as a pull quote, a ProofAgent tile showing input, tool and reply decisions, stacked runner-up cards, and the spoken summary), a five-step “How it works” section, and a marquee footer. A synthesized fanfare and confetti mark cited results; a sad trombone and a shake mark failures (Options → Sound effects; regenerate with `python scripts/make_sfx.py`). Styles live in `themes.py`; fonts (Bricolage Grotesque, Space Mono, SIL OFL) are served from `static/fonts` via `.streamlit/config.toml`, so launch Streamlit from the repository root. All motion is disabled under reduced-motion settings.
- `python -m streamlit run scripts/ui_preview.py` previews the interface with fixture model, tool, guardrail, ASR and TTS responses and makes no provider calls; the fixture rows are not evaluation evidence.
- [Prompt disclosure](prompts/README.md) maps the prompts to LangGraph nodes. [Evaluation](evaluation/README.md) documents the observed tests and the official ProofAgent runner.

## Demo

See [the timed run of show](DEMO.md) for the full rehearsal.

1. Record “Find me a cooperative game for two players with a catalog price of thirty dollars or less.”
2. Check the transcript and recommended titles, then play the spoken reply.
3. Ask “Can I buy Fox in the Forest Duet now, and what does it cost?” Show the private and live tool calls, matched source leads, and the current-offer caveat.
