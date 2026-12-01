# MeetFlow AI — Basketball Event & Court Booking (MIS 552)

<<<<<<< Updated upstream
A **synthetic, mock-only** group platform prototype. Event Discovery and a human-approved fictional availability search are implemented. The other tabs are placeholders.
=======
MeetFlow AI is a five-tab **academic prototype** for discovering fictional basketball courts and events, drafting and reviewing event listings with AI, searching fictional court availability, and coordinating proposed bookings with human approval. All marketplace records are synthetic. **No actual reservations, payments, or persistent booking confirmations are made.**

## Features

| Tab | Owner | Functionality |
| --- | --- | --- |
| **Event Creator (Chapter 2)** | Person 2 | View recorded drafts or generate a fictional tournament listing with OpenAI from structured form inputs. |
| **Event Reviewer (Chapter 3)** | Person 2 | View recorded review results or run an AI review of an editable listing for missing information, contradictory rules, and safety concerns. A freshly generated draft can be selected for review within the same Streamlit session. |
| **Event Discovery (Chapter 4)** | Person 1 | Search fictional courts/events using BM25 keyword ranking, MiniLM embeddings, or reciprocal-rank-fusion hybrid ranking. Apply structured filters: city, court type, amenities and maximum hourly rate for courts; city, skill level and format for events. |
| **Booking Assistant (Chapter 5)** | Person 3 | Build and approve a search plan, inspect a bounded three-tool execution trace, select an available fictional slot, and create a mock booking proposal. |
| **Event Coordination (Chapter 6)** | Person 4 | Validate the proposed booking against synthetic marketplace data, replay a recorded agent exchange or run live LLM agents, show stakeholder messages and evidence, and require an explicit human decision before mock confirmation. |

The integration in `app.py` passes a Chapter 5 proposal to Chapter 6 through the Streamlit session. **A cached replay of the recorded `BOOK-002` demo cannot approve an unrelated Chapter 5 proposal.** A Chapter 5 proposal can use **Cached** coordination when its event, venue, slot, date, and time match the recorded scenario. Other proposals use **Live** coordination.

## Getting started

Requirements: Python, pip, and an internet connection for the initial sentence-transformer model download. The application has been exercised on macOS with Python 3.14.8; dependency compatibility can vary by operating system and Python version.
>>>>>>> Stashed changes

## Getting started (macOS / Linux)
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```
Windows PowerShell: `.venv\Scripts\Activate.ps1` instead of `source ...`.

In the Booking Assistant tab, enter optional search preferences and select **Create search plan**. Review the plan and select **Approve and search** to search the fictional data, or **Reject plan** to discard it. The search does not reserve a court. This offline agent uses deterministic rules, not a language model; a requested time range must fit entirely inside an available slot.

After approval, a rule-driven ReAct loop chooses structured calls to three local mock tools: find facilities, find available slots, and format results. It observes each result and stops early when no matches exist. The interface displays tool arguments and results in a timeline. A hard limit of three calls prevents unbounded execution; a lower limit can be supplied to `execute_plan` for testing.

Select an available slot and provide a fictional event ID to create a structured booking proposal. Review it and separately approve or reject the booking; approving the search alone never approves a booking. Availability is checked again on confirmation. The result and execution trace exist only in the current app session: no booking is saved, no slot is reserved, and event IDs are labels rather than validated event records.

<<<<<<< Updated upstream
On a connected computer, first-time use downloads the local `all-MiniLM-L6-v2` model (~tens of MB). To persist embeddings for the synthetic corpus, run `python build_index.py`. These vectors may be committed if you choose, after confirming sizes/licenses. If the embedding model is unavailable, the app labels its lexical TF-IDF fallback; **it is not a semantic equivalent**.
=======
- **No API key needed:** Event Creator and Event Reviewer cached examples; Event Discovery; Booking Assistant; and the specific recorded demonstration in Event Coordination.
- **OpenAI API key required:** Live event generation, live event review, and live multi-agent coordination. These features only invoke the models when their respective action button is clicked; usage may incur API charges.
- To enable live calls, set `OPENAI_API_KEY` in your environment or a local `.env` file. **Never add API keys or your `.env` file to Git.** The Event Creator/Reviewer use Person 2's OpenAI implementation; Event Coordination uses Person 4's agent implementation.

If the MiniLM model is unavailable, Event Discovery displays an explicitly labeled **lexical TF-IDF fallback** instead of representing it as semantic embeddings. The optional `python build_index.py` command can generate reusable vector indexes for the synthetic corpus.

## Suggested demonstration workflow

1. **Event Creator:** Open **Cached examples** and inspect a generated tournament listing. Alternatively, use **Live generation** with an API key and click **Generate event with AI**.
2. **Event Reviewer:** Inspect a cached passed/revision example. In **Live review**, choose a saved or newly generated listing, optionally edit its rules, and click **Review with AI** (API key required).
3. **Event Discovery:** Search **courts** using hybrid retrieval and try **Tucson + Indoor + scoreboard**. Switch to **events** and try **Phoenix + Beginner + 3v3**. Results are ranked **after applying the selected structured filters**.
4. **Booking Assistant:** Choose **Live** to search current local data or **Cached** to replay a recorded search. Both modes require approval. Enter "Find a basketball court in Tucson at VEN-005 on 2026-12-16 from 9am to 12pm." Review and approve the interpreted search plan, then inspect the three tool results. Select fictional slot `SLOT-0021`, enter event `EVT-029`, and create a **pending_approval** booking proposal.
5. **Event Coordination:** Choose **Chapter 5 Booking Assistant** as the proposal source. For the Chapter 5 example above, select **Cached** and click **Run Event Coordination**. Verify the Booking ID matches the proposal you just created. Resolve any flagged concerns, explicitly approve the booking, and click **Confirm mock booking**. The confirmation is stored in memory. Choose **Live** for proposals that do not match a recording. **No real court is reserved.**

For a completely offline Chapter 6 demonstration, select the **Recorded demo proposal** and **Cached** mode. That recorded example cannot authorize the newly generated Chapter 5 proposal.

**Important limitations:** Cached booking searches replay exact filter matches. Proposal creation rechecks current local availability in both modes. Event Discovery search results do not automatically select a Booking Assistant form; venue IDs can be carried over manually. A live-generated listing is held in Streamlit session state and is not inserted into `data/events.json`. Booking proposals and mock confirmations are not persisted to `data/bookings.json`. The Chapter 5 scheduler is a **deterministic, bounded tool-driven agent**, not an OpenAI tool-calling agent. A full paid live API run has not been verified by the offline test suite.

## Testing

The combined **offline** verification used for the integrated branch is:
>>>>>>> Stashed changes

## Unit tests
```bash
python -m pytest -q
```

## Teamwork
Read `docs/TEAM_CONTRACTS.md` first. Each teammate uses a separate feature branch and PR. Do not commit API keys. The project uses invented events/courts and local mock tools only.

## Architecture
- `features/retrieval.py`: BM25, MiniLM vector search, RRF hybrid search.
- `data/`: 44 synthetic basketball events, 40 synthetic venues, 200 fictional availability slots, empty booking record.
- `contracts.py`: shared function signature proposals.
- `scheduling_agent.py`: creates a reviewable search plan and searches fictional availability after approval.
- `booking_tools.py`: creates, checks, approves, or rejects an in-memory mock booking proposal with a trace.
- `app.py`: five-tab Streamlit shell; Discovery and Booking Assistant are wired.
- `build_index.py`: save vectors for the semantic corpus.

<<<<<<< Updated upstream
## Grading readiness
This is a **development starter, not a complete group submission**. Remaining work includes Chapters 2,3,5,6,7, real integration, 3 distinct LLM agents, safeguards, full cached replay, report, and video. No real booking/payment or unauthorized external operation.
=======
The `env -u` form above is for macOS/Linux. To run with real AI features, configure credentials appropriately, understand API costs, and test separately.

## Project structure

```text
app.py                        # Integrated five-tab Streamlit interface
features/content_generator.py # Person 2 event copy generation
features/event_reviewer.py    # Person 2 AI review
features/retrieval.py         # Person 1 keyword / semantic / hybrid retrieval and filters
features/scheduling_agent.py # Person 3 bounded search planning and tool execution
tools/booking_tools.py        # Person 3 mock proposal / confirm / reject
features/coordination*.py     # Person 4 coordination, validation, UI and cached replay
governance/                    # Human-approval and safety controls
contracts.py                  # Shared team contracts
data/                          # Synthetic facilities, events, availability and bookings
demo/                          # Recorded demo inputs and outputs
tests/                         # Component, UI and integration tests
docs/                          # Shared team contracts
```

## Safeguards and submission notes

- Uses fictional local records; no real facility integrations, payments, or reservations.
- Checks proposal fields, current mock availability, facility status and booking conflicts before coordination and mock confirmation.
- Requires explicit human acknowledgement; unresolved reviews and blocking agent objections cannot be silently approved.
- Prevents an approval of one proposal from automatically authorizing a different booking ID or changed details in the Streamlit handoff.
- Limits tool steps and agent interactions; the coordination agents never independently execute a booking.
- Keeps mock booking confirmations in memory, without changing persistent booking records.

**Scope:** This README describes the implemented software integration and offline test evidence. It does **not** claim completion of any separately required course report, presentation/video, Chapter 7 deliverable, or paid live-LLM evaluation. See `docs/TEAM_CONTRACTS.md` for the team's original interface conventions.
>>>>>>> Stashed changes
