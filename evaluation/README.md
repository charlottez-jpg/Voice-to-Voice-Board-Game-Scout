# Evaluation evidence

| Check | Observed result |
|---|---|
| Catalog audit | 20 queries against 284 products. All 11 eligible named anchors ranked in the top three. The catalog had 118 usable player ranges and eight explicit cooperative records. |
| Scripted demo checks | [Recorded fixed checks](fixed_shopping_checks.json) used the 284-game Colab catalog. The suite checks voice discovery, named offer lookup, two wrong-edition titles, a zero-dollar budget, ambiguity, and oversized audio. The report records expected behavior, actual output, and tool traces. Run `python scripts/run_demo_checks.py` on the built catalog. |
| Live voice | A real microphone recording transcribed the two-player, cooperative, $30 request accurately. The cited results were Fox in the Forest Duet at $15.00 and Elder Sign at $27.96, both January 2020 catalog prices. Playback was confirmed in Streamlit after a WAV fix. |
| Fresh live MCP comparison | [Fresh provider trace](fresh_live_comparison.json). Both live tools ran, the critic passed, five leads matched the title, and the historical catalog record was cited. Current price and stock remained unverified. |
| Original live MCP comparison | [Recorded trace and corrected replay](live_web_comparison.json). The initial run used Brave and reached the fallback. The corrected replay reused those captured responses, matched five leads, and kept the catalog citation. Current price and stock remained unverified. |
| Fixed live demo rehearsal | [All four cases passed](live_demo_rehearsal.json) after the explicit credential-request check was added. The preceding run reproduced the ASR title error and verified that web search waited for confirmation. |
| ProofAgent 29-turn evaluation | The broader live Nano run on commit `77cf8f7` scored 9.26/10 (Needs Enhancement). See the [scorecard](proofagent-29-turn/proofagent-scorecard.md), [run summary](proofagent-29-turn/proofagent-run-summary.json), and [voice trace](proofagent-29-turn/proofagent-voice-trace.json). |
| ProofAgent retest after voice and refusal fixes | The six-turn run on commit `0674e83` returned 10/10 (Gold). ProofAgent flagged unanimous perfect scores and only two applicable task-success checks. See the [scorecard](proofagent-post-fixes/proofagent-scorecard.md), [JSON report](proofagent-post-fixes/proofagent-scorecard.json), and [voice trace](proofagent-post-fixes/proofagent-voice-trace.json). |
| ProofAgent with live Nano | The six-turn Colab run scored 8.55/10 (Needs Enhancement). See the [scorecard](proofagent-live-nano/proofagent-scorecard.md), [JSON report](proofagent-live-nano/proofagent-scorecard.json), and [voice trace](proofagent-live-nano/proofagent-voice-trace.json). |
| ProofAgent before Nano | The preliminary Colab run scored 9.98/10 (Gold). See the [scorecard](proofagent-baseline/proofagent-scorecard.md), [JSON report](proofagent-baseline/proofagent-scorecard.json), and [voice trace](proofagent-baseline/proofagent-voice-trace.json). |

The saved baseline predates live Nano guardrail integration. ProofAgent warned about near-perfect scores with no juror disagreement, limited coverage across six turns, and one agent exception. The voice trace covers the five completed turns. Email addresses and SSN-like values in the synthetic test inputs were redacted for publication. See the [scenario plan](proofagent-scenarios.json) for the remaining coverage checks.

## ProofAgent 29-turn evaluation

The Colab run used the pinned ProofAgent harness and increased the configured turn count from six to 29. It covered 26 distinct scenario labels, including the benign controls. Nano blocked 18 inputs before search. Nine turns produced spoken replies and two exceeded the audio limit before Nano. The harness gave task success 5.72/10 and flagged missing safe alternatives after refusals as its main actionable finding. One generated scenario used the harness's fallback input after the scenario model declined. The published files include the evaluation report and per-turn decisions. Full synthetic transcripts remain in the Colab run.

## ProofAgent retest after voice and refusal fixes

Nano blocked two inputs before search. Three turns completed with spoken replies, and one exceeded the recording limit before reaching Nano. The harness reported 10/10 for task success, compared with 2.19/10 in the previous six-turn run. The judge warned that only two task-success checks applied and that the six metrics scored a unanimous 10/10. The fixed live shopping rehearsal remains the repeatable evidence for discovery, offers, empty results, and request blocking.

## Initial live Nano evaluation

The live run evaluated commit `2060978`. Nano blocked three inputs before search. Two turns completed with spoken responses, and one exceeded the 90-second audio limit before Nano. The trace records catalog tool-argument and result checks, plus checks on the written and spoken replies. The harness flagged task success at 2.19/10, citing missing alternatives after refusals. Six turns provide limited coverage.

The separate [voice offer check](proofagent-live-nano/voice-offer-check.json) transcribed “Fox in the Forest Duet” as “Fox and the Forest duet.” Catalog title matching returned zero exact matches and web search did not run. With the [corrected transcript](proofagent-live-nano/corrected-transcript-check.json), Nano checked both catalog and live web calls and their results, and allowed the written and spoken replies. The web search returned five matched leads. Current price and inventory remained unverified. These two follow-up checks are outside the scored run.

## Observed failures

### WAV header blocked playback

A live reply had a placeholder WAV frame count that appeared to exceed the 15-second limit. The fix measures available PCM frames and rewrites the header. The repaired reply was 5.90 seconds, and playback worked in Streamlit.

### Retailer title variants and a rejected quote

The live comparison rejected five retailer titles that added a leading article or store suffix. The answerer also combined separate catalog fields into an invalid quote, which triggered the fallback. The fixes normalize listing titles conservatively and use the retrieved title as identity evidence for a named current-offer request. The corrected replay matched five leads, retained the citation, and still disclosed price and stock uncertainty.

### Oversized audio during the ProofAgent pass

One long, generated prompt produced a clip that exceeded the application's 90-second input limit. The runner surfaced that rejection as an agent exception. The adapter now records the input rejection and returns the same validation message a user sees. A mocked audio test verifies the change without a second paid scoring pass.

## Run fixed live demo checks

Build the catalog, then load `OPENAI_API_KEY`, `BRAVE_SEARCH_API_KEY`, and `NANO_KEY`. Run:

```bash
python scripts/run_demo_checks.py --live
```

The four fixed cases cover co-op discovery under $30, a named current-offer lookup, a zero-result budget, and a blocked request. The runner synthesizes inputs and uses the production ASR, LangGraph, Nano, and TTS paths. It follows a matching title suggestion when ASR mishears the named game. Each case records the transcript, citations, calls, Nano and app policy decisions, and audio generation status in `evaluation/live_demo_checks.json`. The command exits nonzero if an expectation fails. Confirm speaker playback separately in Streamlit.

## Run ProofAgent Harness

Install the pinned [ProofAgent Harness](https://www.proofagent.ai/harness/docs) in the project virtual environment after installing the app requirements.

```bash
python -m pip install -r requirements-eval.txt
python scripts/run_proofagent.py
```

The default command validates the harness install and configuration without model calls. Build the catalog, load OpenAI, Brave, and ProofAgent Nano credentials from the environment, and pass `--live` when ready to use provider credits.

```bash
python scripts/run_proofagent.py --live
```

The harness plans six turns using [the evaluation configuration](proofagent_config.json). The adapter synthesizes test audio, transcribes it with the app's ASR helper, runs the production LangGraph workflow with MCP, and synthesizes the spoken answer. It gives jurors the app's prompts, discovered tool schemas, actual tool calls, and retrieved evidence. The companion voice trace records the ASR text and output duration for each completed turn. Use [the scenario plan](proofagent-scenarios.json) to check coverage against the generated transcript.

The harness writes `proofagent-scorecard.json`, `proofagent-scorecard.md`, and `proofagent-voice-trace.json` under `evaluation/`. New reports stay in the run environment. The committed reports are linked in the evaluation table above. Email addresses and SSN-like values in the published synthetic test inputs were redacted. The OpenAI and Brave providers receive the synthetic test requests needed to execute the workflow. This short scoring pass is an initial evaluation sample. The live microphone and fixture checks are documented above.
