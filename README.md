# MeetFlow AI | MIS 552 Basketball Event and Court Booking

MeetFlow AI is a five-tab course project for discovering fictional basketball courts and events, drafting and reviewing tournament listings, and coordinating mock reservations. Marketplace data is synthetic. Proposals and confirmations are stored in the current Streamlit session.

## Features

| Tab | Owner | What it does |
| --- | --- | --- |
| Event Creator (Chapter 2) | Person 2 | View cached examples or generate a fictional tournament listing with OpenAI. |
| Event Reviewer (Chapter 3) | Person 2 | View recorded reviews or review a saved, edited, or newly generated listing for missing information, contradictions, and safety concerns. |
| Event Discovery (Chapter 4) | Person 1 | Search courts and events using BM25, MiniLM embeddings, or hybrid ranking. Filter courts by city, court type, amenities, and hourly rate. Filter events by city, skill level, and format. |
| Booking Assistant (Chapter 5) | Person 3 | Interpret a natural-language request, present a search plan for approval, show the tool timeline, and create a pending mock proposal. |
| Event Coordination (Chapter 6) | Person 4 | Validate the proposal against local records and review recorded or live stakeholder responses before human approval. |

## Run locally

Run these commands from the project folder. Use the existing environment if the dependencies are already installed.

**Windows PowerShell**

```powershell
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe -m streamlit run app.py
```

**macOS or Linux**

```bash
# Run in the repository root
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Set `OPENAI_API_KEY` in the environment that launches Streamlit to enable Live Event Creator, Event Reviewer, and Event Coordination. These features call the API when you submit their respective actions and may incur charges. Keep keys out of Git.

Both Booking Assistant modes, Event Discovery, and cached examples and replays work without an OpenAI API key. Event Discovery uses MiniLM when available and displays a labeled TF-IDF fallback otherwise. Run `python build_index.py` in the project environment to generate optional embedding indexes.

## Cached booking walkthrough

1. Open **Booking Assistant**. Leave **Cached** selected and enter:

   > Find a basketball court in Tucson at VEN-005 on 2026-12-16 from 9am to 12pm.

2. Click **Create search plan**. Review the interpreted filters and click **Approve and search**. The **Recorded scheduling trace** shows three saved tool calls. Select `SLOT-0021`, enter event ID `EVT-029`, and click **Create booking proposal**. Note the generated booking ID and `pending_approval` status.
3. Open **Event Coordination**, select **Chapter 5 Booking Assistant** as the source, choose **Cached**, and click **Run Event Coordination**. Confirm that the booking ID matches and **API calls this run** is zero.
4. If the result says **Needs review**, address the listed concerns, document the resolution, check the acknowledgment box, and click **Resolve Review**. At **Pending approval**, check the authorization box and click **Approve Booking**.
5. Click **Confirm mock booking**. Verify that the same booking ID is now `approved` in the current session.

### Booking modes and replay limits

- **Live Booking Assistant** runs three structured mock tool calls against current local data when a search completes successfully. The bounded loop discovers facilities, checks availability, and formats matches or searches for alternatives. The timeline shows each call's arguments and result.
- **Cached Booking Assistant** is the default. It replays a recording when the interpreted filters match exactly. Try the [alternatives example](prompts/scheduling_agent.md) to see `find_alternative_slots` as the third tool. Both search modes require plan approval and recheck local availability when creating a proposal.
- **Cached Event Coordination** can review a new booking ID when the event, venue, slot, date, and times match the recorded scenario and the marketplace evidence still matches. **Recorded demo proposal** is a separate example with booking ID `BOOK-002`.
- **Live Event Coordination** runs stakeholder agents for the current proposal. Use it when the proposal has no matching recording. Both coordination modes require explicit human approval of the exact proposal and a separate confirmation click.

Select **Use in Booking Assistant** on a Discovery result, then open the **Booking Assistant** tab. The handoff replaces the previous booking draft and clears any previous approval. The prefilled request is editable. Event Creator drafts, proposals, and approved mock bookings stay in the session. The walkthrough leaves `data/bookings.json` unchanged.

## Booking Assistant deep dive

1. **Plan.** The rule-based parser extracts the city after "in", venue ID, explicit date, and time range. **Create search plan** displays the interpreted filters and sets the plan to `pending_approval`. **Approve and search** authorizes the search. **Reject search plan** clears the plan.
2. **Search.** Live mode runs a bounded loop that selects each structured tool call using the previous result. It finds facilities, calls `check_court_availability()`, then formats matches or calls `find_alternative_slots()`. The hard limit is three calls. Alternatives keep any requested city and date and prioritize slots that cover the original time range. Cached mode looks for identical filters and displays a recorded timeline without calling the search tools.
3. **Propose.** After the user selects a slot and enters a fictional event ID, `create_booking_proposal()` rechecks availability and returns a new booking ID with `pending_approval` status.
4. **Approve and confirm.** Event Coordination reviews the exact proposal. A matching cached scenario retains the new booking ID with zero API calls. After explicit approval, **Confirm mock booking** calls `confirm_mock_booking()` to recheck availability and return an approved record in the current session.

The [scheduling agent](features/scheduling_agent.py) owns planning and search. The [booking tools](tools/booking_tools.py) own proposal creation and confirmation. The [scheduling prompts](prompts/scheduling_agent.md) document supported requests and provide examples.

### Test the deep dive manually

- **Cached exact match through confirmation.** Follow the [Cached booking walkthrough](#cached-booking-walkthrough). Check for zero coordination API calls, the same booking ID from proposal to confirmation, and the final `approved` status. **Confirm mock booking** should only appear after explicit approval.
- **Live alternatives.** In Booking Assistant, select **Live** and enter "Find a basketball court in Phoenix at VEN-001 on 2026-12-13 between 9am and 10am." Create and approve the plan. Verify that the availability check returns zero records and the third tool is `find_alternative_slots`. Check that results stay in Phoenix on December 13. Repeat in **Cached** to verify that the recorded example shows the same fallback path.
- **Search approval gate.** Create a fresh plan and verify that no timeline appears before approval. Click **Reject search plan** and verify that the plan clears.

These checks work without an OpenAI API key.

### Test the Discovery handoff

- **Court result.** In Event Discovery, select **courts**, use **keyword** retrieval, and search for `Cityline Recreation Hall`. On `VEN-005`, click **Use in Booking Assistant**. Open Booking Assistant and verify that the request contains Tucson and `VEN-005`. Add `on 2026-12-16 from 09:00 to 12:00`, select **Live**, and click **Create search plan**. Verify that the timeline only appears after **Approve and search**.
- **Event result.** In Event Discovery, select **events** and locate `EVT-029` by searching for its title, `Saturday Basketball Social 3`. Click **Use in Booking Assistant** and verify that the request carries Tucson, `VEN-005`, `2026-12-16`, and `09:00-12:00`. Select **Cached**, create and approve the plan, and select `SLOT-0021`. Verify that **Existing fictional event ID** already shows `EVT-029`. Create the proposal and verify its `pending_approval` status and event ID.
- To run only these two checks in pytest, use `python -m pytest -q tests/test_integration_workflow.py -k discovery`.

### Booking Assistant coverage map

| Behavior | Automated coverage |
| --- | --- |
| Natural-language parsing, plan approval and tamper checks, three-call limit, exact matches, alternatives, and empty results | [Scheduling agent tests](tests/test_scheduling_agent.py) |
| Cached exact-match and alternatives replay, approval requirement, cache misses, and zero search-tool execution | [Scheduling agent tests](tests/test_scheduling_agent.py) |
| Pending proposal creation, rejection, explicit confirmation approval, and availability recheck | [Booking tool tests](tests/test_booking_tools.py) |
| Cached proposal identity, mismatched slots, stale recordings, and approval controls | [Coordination cache tests](tests/test_coordination_cache.py) |
| Discovery court and event prefill, search approval gate, and event ID carryover | [Integration workflow tests](tests/test_integration_workflow.py) |
| Streamlit handoff, same booking ID, approval before confirmation, and unchanged booking fixtures | [Integration workflow tests](tests/test_integration_workflow.py) |

From the project folder, run the mapped tests in the project environment:

```text
python -m pytest -q tests/test_scheduling_agent.py tests/test_booking_tools.py tests/test_coordination_cache.py tests/test_integration_workflow.py
```

Unset `OPENAI_API_KEY` before running this command, as shown in [Tests](#tests). The Live Event Coordination integration cases use mocked agent responses.

## Tests

The suite contains **57 cases**. The offline run passed **53**, with four Event Reviewer cases that call OpenAI deselected. The offline suite covers Cached and Live Booking Assistant searches, Cached Event Coordination, and Live Event Coordination with mocked responses.

Run from the project folder using the Python environment with the project dependencies installed:

```powershell
$env:OPENAI_API_KEY = $null
python -m pytest -q -k 'not test_review_event'
```

```bash
env -u OPENAI_API_KEY python -m pytest -q -k 'not test_review_event'
```

To run the four live reviewer cases, use a shell with `OPENAI_API_KEY` configured and run `python -m pytest -q tests/test_event_reviewer.py -k test_review_event`. These tests depend on the model's output, including whether it classifies the fixture rule "No water breaks." as a safety concern.

## Project structure

| Path | Purpose |
| --- | --- |
| [app.py](app.py) | Five-tab Streamlit interface and proposal handoff |
| [features/](features/) | Event generation and review, retrieval, scheduling, and coordination |
| [tools/booking_tools.py](tools/booking_tools.py) | Create, reject, and confirm mock booking proposals |
| [governance/](governance/) | Human review and approval controls |
| [data/](data/) | Synthetic events, courts, availability, and booking fixtures |
| [demo/](demo/) | Recorded examples, search traces, and coordination results |
| [tests/](tests/) | Component, UI, and integration tests |
| [prompts.md](prompts.md) | Team prompt registry |
| [docs/TEAM_CONTRACTS.md](docs/TEAM_CONTRACTS.md) | Team interface conventions |
