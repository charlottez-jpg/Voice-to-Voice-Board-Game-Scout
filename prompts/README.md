# Prompt disclosure

| Prompt | LangGraph node | Responsibility |
|---|---|---|
| [router.txt](router.txt) | `router` | Extract catalog filters, detect current-offer requests, and route ambiguous or unsafe input. |
| [planner.txt](planner.txt) | `planner` | Select private retrieval and optional live search. |
| [answerer.txt](answerer.txt) | `answerer` | Choose supported product records and provide exact evidence. |
| [critic.txt](critic.txt) | `critic` | Review grounding issues and limitations. |

The prompt strings are defined in `graph_workflow.py`. Tool arguments, citation validation, the bounded retry, and the stop and fallback responses are implemented in that module. The speech summary is composed in `voice_helpers.py`.
