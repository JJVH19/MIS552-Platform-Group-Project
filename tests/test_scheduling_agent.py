import pytest
from features.scheduling_agent import create_plan, execute_cached_plan, execute_plan


def test_approval_and_matching():
    plan = create_plan("Find a court at VEN-001 on 2026-12-13 between 11am and 1pm.")
    with pytest.raises(PermissionError):
        execute_plan(plan)
    result = execute_plan(plan, approved=True)
    assert [slot['slot_id'] for slot in result['results']] == ['SLOT-0002']
    assert 'No booking was created.' in result['trace']
    assert [step['tool'] for step in result['timeline']] == [
        'find_facilities', 'check_court_availability', 'format_results']
    assert all('arguments' in step and 'result' in step for step in result['timeline'])


def test_unavailable_and_modified_plan():
    plan = create_plan({'venue_id': 'VEN-001', 'date': '2026-12-13',
                        'start_time': '09:00', 'end_time': '10:00'})
    result = execute_plan(plan, approved=True)
    assert result["timeline"][1]["result"] == []
    assert result["timeline"][-1]["tool"] == "find_alternative_slots"
    first = result["results"][0]
    assert first["venue_id"] != "VEN-001"
    assert first["start_time"] <= "09:00" and first["end_time"] >= "10:00"
    assert any(slot["venue_id"] == "VEN-001" for slot in result["results"])
    assert all(slot["date"] == "2026-12-13" for slot in result["results"])
    plan['steps'].append('Make a booking')
    with pytest.raises(ValueError):
        execute_plan(plan, approved=True)


def test_invalid_times():
    with pytest.raises(ValueError):
        create_plan({'start_time': '12:00', 'end_time': '11:00'})


def test_step_limit_and_empty_results():
    plan = create_plan({'venue_id': 'VEN-001', 'date': '2026-12-13'})
    limited = execute_plan(plan, approved=True, max_steps=1)
    assert limited['status'] == 'step_limit_reached'
    assert len(limited['timeline']) == 1
    with pytest.raises(ValueError):
        execute_plan(plan, approved=True, max_steps=4)
    empty = execute_plan(create_plan({'venue_id': 'VEN-NO-SUCH-VENUE', 'city': 'Unknown city'}), approved=True)
    assert empty['status'] == 'completed'
    assert len(empty['timeline']) == 3
    assert empty['results'] == []


@pytest.mark.parametrize(("request_text", "last_tool"), [
    ("Find a court in Tucson at VEN-005 on 2026-12-16 from 9am to 12pm", "format_results"),
    ("Find a court in Phoenix at VEN-001 on 2026-12-13 from 9am to 10am", "find_alternative_slots"),
])
def test_cached_search_requires_approval_and_replays_without_tools(monkeypatch, request_text, last_tool):
    def unexpected_tool(call):
        pytest.fail(f"Cached replay executed {call}")

    monkeypatch.setattr("features.scheduling_agent._call_tool", unexpected_tool)
    plan = create_plan(request_text)
    with pytest.raises(PermissionError):
        execute_cached_plan(plan)

    replay = execute_cached_plan(plan, approved=True)
    assert replay["execution_mode"] == "cached"
    assert replay["results"]
    assert len(replay["timeline"]) == 3
    assert replay["timeline"][-1]["tool"] == last_tool
    with pytest.raises(ValueError, match="No cached search matches"):
        execute_cached_plan(create_plan({"venue_id": "VEN-099"}), approved=True)
