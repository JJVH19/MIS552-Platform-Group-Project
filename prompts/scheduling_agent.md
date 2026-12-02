# Scheduling agent prompts

The scheduling agent uses a rule-based parser and local mock tools. These prompts document the workflow and provide sample requests for the Booking Assistant.

## Scheduling instructions

Read the user's booking request and extract the city, venue ID, explicit date (YYYY-MM-DD), and time range when provided. Show the interpreted filters and proposed steps for human review. Wait for the user to approve the plan before searching. In Cached mode, replay the recorded timeline for identical filters and label it as a replay. In Live mode, run the search tools against the current local data.

Find eligible fictional courts and call `check_court_availability` with the requested date and time range. If the tool finds no exact match, call `find_alternative_slots` and keep the requested city and date when supplied. Prefer alternatives that cover the original time. Run at most three structured search calls and display each call's arguments and result or error.

After the user selects a slot and supplies a fictional event ID, use `create_booking_proposal` to prepare a pending record. Use `confirm_mock_booking` only after human approval of that specific proposal in Event Coordination and a separate confirmation click. Recheck availability and save the approved record in the local Streamlit session.

## Example booking requests

- Exact match: Find a basketball court in Tucson at VEN-005 on 2026-12-16 from 9am to 12pm.
- Alternatives: Find a basketball court in Phoenix at VEN-001 on 2026-12-13 between 9am and 10am.
