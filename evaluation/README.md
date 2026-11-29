# Evaluation evidence

| Check | Observed result |
|---|---|
| Catalog audit | 20 queries against 284 products. All 11 eligible named anchors ranked in the top three. The catalog had 118 usable player ranges and eight explicit cooperative records. |
| Scripted demo checks | The fixture suite checks voice input through result synthesis, historical filters, tool routing, mismatched expansions, and offer uncertainty. Run `python scripts/run_demo_checks.py` on the built catalog. |
| Live voice | A real microphone recording transcribed the two-player, cooperative, $30 request accurately. The cited results were Fox in the Forest Duet at $15.00 and Elder Sign at $27.96, both January 2020 catalog prices. Playback was confirmed in Streamlit after a WAV fix. |
| Live MCP comparison | [Recorded trace and corrected replay](live_web_comparison.json). The initial run used Brave and reached the fallback. The corrected replay reused those captured responses, matched five leads, and kept the catalog citation. Current price and stock remained unverified. |
| ProofAgent | End-to-end scorecard pending. [Scenario draft](proofagent-scenarios.json) summarizes candidate checks for the course harness. |

## Observed failures

### WAV header blocked playback

A live reply had a placeholder WAV frame count that appeared to exceed the 15-second limit. The fix measures available PCM frames and rewrites the header. The repaired reply was 5.90 seconds, and playback worked in Streamlit.

### Retailer title variants and a rejected quote

The live comparison rejected five retailer titles that added a leading article or store suffix. The answerer also combined separate catalog fields into an invalid quote, which triggered the fallback. The fixes normalize listing titles conservatively and use the retrieved title as identity evidence for a named current-offer request. The corrected replay matched five leads, retained the citation, and still disclosed price and stock uncertainty.
