"""Person 1 owns the shared app; teammates implement importable feature functions."""
import streamlit as st
<<<<<<< Updated upstream
from features.retrieval import search
from scheduling_agent import create_plan, execute_plan
from booking_tools import propose_booking, confirm_booking, reject_booking
st.set_page_config(page_title='MeetFlow AI',page_icon='🏀',layout='wide')
st.title('🏀 MeetFlow AI')
st.caption('Synthetic basketball event and facility platform • Course prototype • Mock bookings only')
tabs=st.tabs(['Event Creator','Event Reviewer','Event Discovery','Booking Assistant','Event Coordination'])
=======

from features.coordination_ui import render_coordination
from features.coordination_validation import validate_booking
from features.retrieval import documents, search
from features.scheduling_agent import create_plan, execute_cached_plan, execute_plan
from tools.booking_tools import confirm_mock_booking, create_booking_proposal, reject_booking


BASE_DIR = Path(__file__).resolve().parent
WORKFLOW_PATH = BASE_DIR / "demo" / "event_workflow.json"

st.set_page_config(page_title="MeetFlow AI", page_icon="🏀", layout="wide")


# --------------------------------------------------
# Person 2: Event Creator and Reviewer helpers
# --------------------------------------------------

def load_workflow():
    """Load previously recorded event generation and review examples."""
    with WORKFLOW_PATH.open(encoding="utf-8") as file:
        return json.load(file)


def load_generated_events():
    """Get generated event drafts from the cached workflow."""
    workflow = load_workflow()
    generated_events = [workflow["generated_draft"]]
    generated_events.extend(
        case["generated_draft"]
        for case in workflow.get("additional_cases", {}).values()
        if "generated_draft" in case
    )
    return generated_events


def display_generated_event(event):
    """Display an event listing without modifying it."""
    st.markdown(f"### {event.get('name', 'Untitled Event')}")

    date_col, time_col, city_col = st.columns(3)
    date_col.metric("Date", event.get("date", "Not provided"))
    time_col.metric(
        "Time",
        f"{event.get('start_time', 'TBD')} – {event.get('end_time', 'TBD')}",
    )
    city_col.metric("City", event.get("city", "Not provided"))

    format_col, skill_col, players_col, venue_col = st.columns(4)
    format_col.metric("Format", event.get("format", "Not provided"))
    skill_col.metric("Skill level", event.get("skill_level", "Not provided"))
    players_col.metric("Players", event.get("players", "Not provided"))
    venue_col.metric("Venue", event.get("venue_id", "Not provided"))

    st.markdown("#### Description")
    st.write(event.get("description", "No description generated."))

    st.markdown("#### Rules")
    rules = event.get("rules", [])
    if rules:
        for rule in rules:
            st.markdown(f"- {rule}")
    else:
        st.info("No rules provided.")

    st.markdown("#### Promotional text")
    st.info(event.get("promotional_text", "No promotional text generated."))


def load_event_reviews():
    """Get recorded Event Reviewer cases."""
    return list(load_workflow().get("review_cases", {}).values())


def display_event_review(review_case):
    """Show an event and the saved AI review outcome."""
    reviewed_event = review_case.get("reviewed_listing", {})
    review_result = review_case.get("review_result", {})
    display_generated_event(reviewed_event)

    st.divider()
    st.markdown("### Review result")
    verdict = review_result.get("verdict", "unknown")
    if verdict == "pass":
        st.success("Verdict: Pass")
    elif verdict == "needs_revision":
        st.warning("Verdict: Needs revision")
    else:
        st.info(f"Verdict: {verdict.replace('_', ' ').title()}")

    issues = review_result.get("issues", [])
    if not issues:
        st.write("No issues found.")
        return

    st.markdown("#### Issues identified")
    for number, issue in enumerate(issues, start=1):
        category = issue.get("category", "Uncategorized").replace("_", " ").title()
        with st.container(border=True):
            st.markdown(f"**Issue {number}: {category}**")
            st.write("Evidence:", issue.get("evidence", "Not provided"))
            st.write("Suggested correction:", issue.get("suggestion", "Not provided"))


def clear_booking_workflow():
    """Discard old booking steps and any stale coordination approval."""
    for key in (
        "scheduling_plan", "scheduling_mode", "scheduling_result", "booking_result",
        "m4_result", "m4_signature",
    ):
        st.session_state.pop(key, None)


def coordination_matches_booking(coordination, proposal):
    """Require Chapter 6 approval for precisely the current Chapter 5 proposal.

    The coordination controls change proposal.status from pending_approval to
    approved. Other fields, including the generated booking ID, must match.
    """
    if not isinstance(coordination, dict) or not isinstance(proposal, dict):
        return False
    if (
        coordination.get("execution_mode") not in {"cached", "live"}
        or coordination.get("status") != "approved"
        or coordination.get("human_approved") is not True
        or coordination.get("booking_executed") is not False
    ):
        return False

    reviewed = coordination.get("proposal")
    if not isinstance(reviewed, dict) or reviewed.get("status") != "approved":
        return False
    reviewed = {**reviewed, "status": "pending_approval"}
    return reviewed == proposal


# --------------------------------------------------
# Main application
# --------------------------------------------------

st.title("🏀 MeetFlow AI")
st.caption(
    "AI-powered basketball event and facility platform "
    "• Synthetic data • Mock bookings only"
)

tabs = st.tabs([
    "Event Creator", "Event Reviewer", "Event Discovery",
    "Booking Assistant", "Event Coordination",
])


# --------------------------------------------------
# Tab 1: Event Creator (Person 2)
# --------------------------------------------------

>>>>>>> Stashed changes
with tabs[0]:
    st.subheader('Event Creator — Chapter 2')
    st.info('Person 2 will integrate generate_event(event_details) here. This tab is a placeholder, not a completed AI feature.')
with tabs[1]:
    st.subheader('Event Reviewer — Chapter 3')
    st.info('Person 2 will integrate review_event(event) here; generated event output will be passed directly to the reviewer.')
with tabs[2]:
    st.subheader('Event Discovery — Chapter 4')
    kind=st.radio('Search', ['courts','events'],horizontal=True)
    q=st.text_input('Describe what you need',value='indoor competitive basketball court in Tempe')
    method=st.selectbox('Retrieval', ['hybrid','keyword','semantic'])
    k=st.slider('Number of results',1,10,5)
    if q:
        with st.spinner('Ranking synthetic listings...'):
            output=search(q,kind,method,k)
        st.caption('Retrieval engine: '+output['mode'])
        if output['warning']:st.warning(output['warning'])
        for item in output['results']:
            with st.container(border=True):
                st.markdown('**'+item.get('name','Unnamed')+'**')
                st.caption('ID: '+item.get('venue_id',item.get('event_id',''))+' | '+item['city']+' | Score: '+str(item['score']))
                st.write(item.get('description',''))
                st.caption('Why matched: '+item['why_match'])
with tabs[3]:
<<<<<<< Updated upstream
    st.subheader('Booking Assistant — Chapter 5')
    st.caption('Fictional availability and mock bookings. Times are local to Arizona.')
    with st.form('scheduling_request'):
        city = st.text_input('City (optional)')
        venue_id = st.text_input('Venue ID (optional)')
        requested_date = st.text_input('Date (YYYY-MM-DD, optional)')
        start = st.text_input('Start time (HH:MM, optional)')
        end = st.text_input('End time (HH:MM, optional)')
        submitted = st.form_submit_button('Create search plan')
=======
    st.subheader("Booking Assistant — Chapter 5")
    st.caption(
        "Find fictional available courts, inspect each tool call, "
        "and create a proposal for multi-agent coordination. "
        "Requests support a city after 'in', a venue ID, an explicit date, and a time range. "
        "Times are local to Arizona."
    )

    with st.form("scheduling_request"):
        scheduling_mode = st.radio(
            "Search mode", ["Cached", "Live"], horizontal=True, key="p3_search_mode",
            help="Live searches the current local data. Cached replays a recorded search with identical filters.",
        )
        st.caption(
            "Cached example: Find a basketball court in Tucson at VEN-005 on "
            "2026-12-16 from 9am to 12pm."
        )
        booking_request = st.text_area(
            "Booking request",
            key="p3_booking_request",
            placeholder="Find a basketball court in Tucson at VEN-005 on 2026-12-16 from 9am to 12pm",
            help="Use an explicit date (YYYY-MM-DD) and a time range such as 'from 09:00 to 12:00' or 'between 9am and 12pm'.",
        )
        submitted = st.form_submit_button("Create search plan")

>>>>>>> Stashed changes
    if submitted:
        st.session_state.pop('scheduling_plan', None)
        st.session_state.pop('scheduling_result', None)
        st.session_state.pop('booking_result', None)
        try:
<<<<<<< Updated upstream
            st.session_state.scheduling_plan = create_plan({'city': city, 'venue_id': venue_id,
                'date': requested_date, 'start_time': start, 'end_time': end})
        except ValueError as exc:
            st.error(str(exc))
    if 'scheduling_plan' in st.session_state:
        plan = st.session_state.scheduling_plan
        st.write('Review the search plan and preferences:')
        for step in plan['steps']:
            st.write('- ' + step)
        st.json(plan['filters'])
        if st.button('Approve and search', key='approve_schedule'):
            try:
                st.session_state.pop('booking_result', None)
                st.session_state.scheduling_result = execute_plan(plan, approved=True)
            except (ValueError, OSError) as exc:
                st.error(str(exc))
        if st.button('Reject plan', key='reject_schedule'):
            st.session_state.pop('scheduling_plan', None)
            st.session_state.pop('scheduling_result', None)
            st.session_state.pop('booking_result', None)
            st.rerun()
    if 'scheduling_result' in st.session_state:
        result = st.session_state.scheduling_result
        st.write('Search trace:', ' '.join(result['trace']))
        st.subheader('Agent timeline')
        for item in result['timeline']:
            with st.expander(f"Step {item['step']}: {item['tool']}", expanded=True):
                st.write(item['decision'])
                st.write('Arguments:')
                st.json(item['arguments'])
                st.write('Result:' if 'result' in item else 'Error:')
                st.json(item.get('result', item.get('error')))
        if result['status'] != 'completed':
            st.warning('Search did not complete: ' + result['status'])
        if result['results']:
            st.dataframe(result['results'], hide_index=True)
            st.subheader('Prepare a mock booking')
            slots = {item['slot_id']: item for item in result['results']}
            with st.form('booking_request'):
                selected = st.selectbox('Available slot', list(slots),
                    format_func=lambda key: f"{key} | {slots[key]['venue_name']} | {slots[key]['date']} {slots[key]['start_time']}-{slots[key]['end_time']}")
                event_id = st.text_input('Fictional event ID', value='EVT-001')
                create_booking = st.form_submit_button('Create booking proposal')
            if create_booking:
                slot = slots[selected]
                st.session_state.booking_result = propose_booking({**slot, 'event_id': event_id})
        elif result['status'] == 'completed':
            st.info('No matching available slots were found.')
    if 'booking_result' in st.session_state:
        booking = st.session_state.booking_result
        st.subheader('Mock booking proposal')
        if booking['proposal']:
            st.json(booking['proposal'])
        if booking['error']:
            st.error(booking['error'])
        st.write('Booking execution trace:')
        st.json(booking['trace'])
        if booking['status'] == 'pending_approval':
            st.info('Review this proposal. Booking approval is separate from search approval.')
            if st.button('Approve mock booking'):
                st.session_state.booking_result = confirm_booking(booking, approved=True)
                st.rerun()
            if st.button('Reject mock booking'):
                st.session_state.booking_result = reject_booking(booking)
                st.rerun()
        elif booking['status'] == 'approved':
            st.success('Mock booking approved for this session. It is not saved or reserved.')
        elif booking['status'] == 'rejected':
            st.info('Mock booking rejected.')
with tabs[4]:
    st.subheader('Event Coordination — Chapter 6')
    st.info('Person 4 will integrate coordinate_booking(proposal), multiple LLM agents, shared state and monitoring here.')
=======
            st.session_state["scheduling_plan"] = create_plan(booking_request)
            st.session_state["scheduling_mode"] = scheduling_mode
        except ValueError as error:
            st.error(str(error))

    if "scheduling_plan" in st.session_state:
        plan = st.session_state["scheduling_plan"]
        plan_mode = st.session_state.get("scheduling_mode", "Live")
        st.markdown("### Review the search plan")
        st.caption(f"Search mode for this plan: {plan_mode}")
        for step in plan["steps"]:
            st.write("- " + step)
        st.json(plan["filters"])

        approve_col, reject_col = st.columns(2)
        if approve_col.button("Approve and search", key="p3_approve_search"):
            try:
                for key in ("scheduling_result", "booking_result", "m4_result", "m4_signature"):
                    st.session_state.pop(key, None)
                search_runner = execute_cached_plan if plan_mode == "Cached" else execute_plan
                st.session_state["scheduling_result"] = search_runner(plan, approved=True)
            except (ValueError, OSError, PermissionError) as error:
                st.error(str(error))

        if reject_col.button("Reject search plan", key="p3_reject_search"):
            clear_booking_workflow()
            st.rerun()

    if "scheduling_result" in st.session_state:
        result = st.session_state["scheduling_result"]
        if result.get("execution_mode") == "cached":
            st.markdown("### Recorded scheduling trace")
        else:
            st.markdown("### Live scheduling trace")
        st.write(" ".join(result.get("trace", [])))
        for entry in result.get("timeline", []):
            summary = f"{len(entry['result'])} records returned" if "result" in entry else "Failed"
            with st.expander(f"{entry['step']}. {entry['tool']} - {summary}"):
                st.write(entry["decision"])
                st.write("Arguments")
                st.json(entry["arguments"])
                if "result" in entry:
                    st.write("Result")
                    st.json(entry["result"])
                else:
                    st.error(entry.get("error", "Tool execution failed."))

        if result["status"] != "completed":
            st.warning("Search status: " + result["status"])

        if result.get("results"):
            st.markdown("### Available fictional slots")
            st.dataframe(result["results"], hide_index=True)
            slots = {slot["slot_id"]: slot for slot in result["results"]}

            with st.form("booking_request"):
                selected_slot_id = st.selectbox(
                    "Choose an available slot",
                    options=list(slots),
                    format_func=lambda slot_id: (
                        f"{slot_id} | {slots[slot_id]['venue_name']} | "
                        f"{slots[slot_id]['date']} "
                        f"{slots[slot_id]['start_time']}–{slots[slot_id]['end_time']}"
                    ),
                    key="p3_selected_slot",
                )
                event_id = st.text_input(
                    "Existing fictional event ID",
                    value="EVT-001",
                    key="p3_event_id",
                    help="Chapter 6 validates that this event exists. "
                         "Differences in venue/date/time require human review.",
                )
                proposal_submitted = st.form_submit_button("Create booking proposal")

            if proposal_submitted:
                st.session_state.pop("m4_result", None)
                st.session_state.pop("m4_signature", None)
                st.session_state["booking_result"] = create_booking_proposal({
                    **slots[selected_slot_id],
                    "event_id": event_id,
                })
        elif result["status"] == "completed":
            st.info("No matching available slots were found.")

    booking = st.session_state.get("booking_result")
    if isinstance(booking, dict):
        st.markdown("### Mock booking proposal")
        if booking.get("proposal"):
            st.json(booking["proposal"])
        if booking.get("error"):
            st.error(booking["error"])
        st.markdown("#### Booking tool trace")
        st.json(booking.get("trace", []))

        if booking.get("status") == "pending_approval":
            st.success("Proposal created. Next: open Event Coordination to review it.")
            st.info(
                "Do not confirm directly in Chapter 5. Chapter 6 must "
                "evaluate and approve this specific proposal first."
            )
            if st.button("Reject booking proposal", key="p3_reject_proposal"):
                try:
                    st.session_state["booking_result"] = reject_booking(booking)
                    st.session_state.pop("m4_result", None)
                    st.rerun()
                except ValueError as error:
                    st.error(str(error))

        elif booking.get("status") == "approved":
            st.success("Mock booking confirmed in this session; no actual slot was reserved.")
        elif booking.get("status") == "rejected":
            st.info("Mock booking proposal rejected.")


# --------------------------------------------------
# Tab 5: Event Coordination (Person 4)
# --------------------------------------------------

with tabs[4]:
    booking = st.session_state.get("booking_result")
    booking_proposal = (
        booking.get("proposal")
        if isinstance(booking, dict)
        and booking.get("status") == "pending_approval"
        and isinstance(booking.get("proposal"), dict)
        else None
    )

    if booking_proposal is not None:
        st.success("A Chapter 5 booking proposal is ready for coordination.")
        st.caption(
            "Select 'Chapter 5 Booking Assistant' as the proposal source. "
            "Cached mode works when the proposal matches the recorded scenario. "
            "Live mode requires an OpenAI API key and only calls the model "
            "when you click Run Event Coordination."
        )

        # Give immediate, free feedback before any live model call.
        try:
            preflight = validate_booking(booking_proposal)
            if not preflight["valid"]:
                for error in preflight["errors"]:
                    st.error("Proposal validation: " + error)
                st.warning("Correct the proposal before running live coordination.")
            for warning in preflight["warnings"]:
                st.warning("Proposal review: " + warning)
        except (OSError, KeyError, TypeError, ValueError) as error:
            st.error(f"Unable to validate proposal: {error}")

    elif isinstance(booking, dict) and booking.get("status") == "approved":
        st.success(
            "Chapter 5 mock booking confirmed in this session. "
            "No booking record was written and no reservation was made."
        )
    elif isinstance(booking, dict) and booking.get("status") == "rejected":
        st.info("Chapter 5 proposal was rejected. Cached coordination is still available.")

    # Person 4's existing UI includes the recorded demonstration, four-message
    # agent timeline, deterministic validation, and human approval controls.
    coordination_result = render_coordination(proposal=booking_proposal)

    # Require Chapter 6 approval of the current proposal in either mode.
    if booking_proposal is not None and coordination_matches_booking(
        coordination_result, booking_proposal
    ):
        st.divider()
        st.subheader("Finalize the simulated booking")
        st.info(
            "This exact proposal received human approval in Chapter 6. "
            "Final mock confirmation remains a separate action."
        )
        if st.button("Confirm mock booking", key="p3_p4_confirm"):
            try:
                confirmed = confirm_mock_booking(booking, approved=True)
                st.session_state["booking_result"] = confirmed
                if confirmed["status"] == "approved":
                    st.success(
                        "Mock booking confirmed in memory. No real reservation was made."
                    )
                else:
                    st.error(confirmed.get("error", "Confirmation failed."))
            except (PermissionError, ValueError, OSError) as error:
                st.error(str(error))


>>>>>>> Stashed changes
st.divider()
st.caption('Development note: Event Discovery and the fictional availability search are implemented; other features remain placeholders.')
