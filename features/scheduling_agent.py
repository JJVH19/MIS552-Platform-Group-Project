"""Offline scheduling agent for searching fictional court availability.

Planning validates the request without reading the data files. Execution requires
an explicit approval and only searches the local synthetic data; it makes no booking.
"""
from datetime import date, datetime, time
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
CACHE_FILE = ROOT / "demo" / "scheduling_cache.json"


def parse_booking_request(text: str) -> dict:
    """Interpret a limited, documented natural-language request without an LLM.

    Supported details are a city after 'in', a VEN ID, an ISO date and a
    time range introduced by 'from' or 'between'. Review the parsed plan.
    """
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Enter a booking request.")
    text = text.strip()
    if re.search(r'\b(today|tomorrow|tonight|next|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b', text, re.I):
        raise ValueError("Use an explicit date in YYYY-MM-DD format instead of a relative date or weekday.")
    dates = re.findall(r'\b\d{4}-\d{2}-\d{2}\b', text)
    if len(dates) > 1:
        raise ValueError("Please specify at most one date in YYYY-MM-DD format.")
    if re.search(r'\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b', re.sub(r'\b\d{4}-\d{2}-\d{2}\b', '', text)):
        raise ValueError("Use YYYY-MM-DD for the date.")
    venues = re.findall(r'\bVEN-\d+\b', text, re.I)
    if len(venues) > 1:
        raise ValueError("Please specify at most one venue ID.")
    city_match = re.search(r'\bin\s+([a-zA-Z]+(?:[ -][a-zA-Z]+)*?)(?=\s+(?:on|from|between|at|for|with|near)\b|[,.;!?]|$)', text, re.I)
    time_pattern = r'(\d{1,2}(?::\d{2})?\s*(?:a\.?m\.?|p\.?m\.?)?|\d{1,2}:\d{2})'
    time_match = re.search(r'\b(?:from|between)\s+' + time_pattern + r'\s*(?:to|and|[-–])\s*' + time_pattern + r'(?![\w:])', text, re.I)
    if re.search(r'\b(?:from|between)\b', text, re.I) and not time_match:
        raise ValueError("Use a time range such as 'from 10:00 to 14:00' or 'from 10am to 2pm'.")

    def normalize_time(value: str) -> str:
        value = re.sub(r'[.\s]', '', value.lower())
        for fmt in ('%I:%M%p', '%I%p', '%H:%M'):
            try:
                return datetime.strptime(value, fmt).strftime('%H:%M')
            except ValueError:
                pass
        raise ValueError("Use 24-hour HH:MM or a time with am/pm.")

    return {"city": city_match.group(1).strip() if city_match else "",
            "venue_id": venues[0].upper() if venues else "",
            "date": dates[0] if dates else "",
            "start_time": normalize_time(time_match.group(1)) if time_match else "",
            "end_time": normalize_time(time_match.group(2)) if time_match else ""}


def create_plan(request: dict | str) -> dict:
    """Prepare a reviewable search plan from a booking request or structured preferences."""
    if isinstance(request, str):
        request = parse_booking_request(request)
    if not isinstance(request, dict):
        raise ValueError("Request must be a dictionary.")
    city = str(request.get("city", "")).strip()
    venue_id = str(request.get("venue_id", "")).strip().upper()
    requested_date = str(request.get("date", "")).strip()
    start = str(request.get("start_time", "")).strip()
    end = str(request.get("end_time", "")).strip()
    if requested_date:
        try:
            if date.fromisoformat(requested_date).isoformat() != requested_date:
                raise ValueError
        except ValueError:
            raise ValueError("Date must use YYYY-MM-DD.") from None
    for value in (start, end):
        if value:
            try:
                if len(value) != 5 or time.fromisoformat(value).strftime("%H:%M") != value:
                    raise ValueError
            except ValueError:
                raise ValueError("Times must use 24-hour HH:MM.") from None
    if bool(start) != bool(end) or (start and start >= end):
        raise ValueError("Provide both times, with the end after the start.")
    filters = {"city": city, "venue_id": venue_id, "date": requested_date,
               "start_time": start, "end_time": end}
    return {"filters": filters, "steps": [
        "Find active fictional basketball facilities matching the preferences.",
        "Search fictional availability for the matching facilities.",
        "Present matching slots or look for alternatives on the requested date within any requested city."
    ], "status": "pending_approval"}


MAX_AGENT_STEPS = 3


def _find_facilities(city: str, venue_id: str) -> list:
    with (DATA_DIR / "facilities.json").open(encoding="utf-8") as file:
        facilities = json.load(file)
    return [v for v in facilities if v.get("status") == "active"
            and v.get("sport", "").casefold() == "basketball"
            and (not city or v.get("city", "").casefold() == city.casefold())
            and (not venue_id or v["venue_id"] == venue_id)]


def check_court_availability(venue_ids: list, date: str, start_time: str, end_time: str) -> list:
    """Return available fictional slots that cover the requested time range."""
    if not venue_ids:
        return []
    with (DATA_DIR / "availability.json").open(encoding="utf-8") as file:
        slots = json.load(file)
    return [s for s in slots if s.get("venue_id") in venue_ids
            and s.get("available") is True and (not date or s.get("date") == date)
            and (not start_time or (s["start_time"] <= start_time and s["end_time"] >= end_time))]


def _format_results(facilities: list, slots: list) -> list:
    venues = {v["venue_id"]: v for v in facilities}
    results = [{**s, "venue_name": venues[s["venue_id"]]["name"],
                "city": venues[s["venue_id"]]["city"],
                "hourly_rate": venues[s["venue_id"]].get("hourly_rate")}
               for s in slots]
    return sorted(results, key=lambda x: (x["date"], x["start_time"], x["venue_name"]))


def find_alternative_slots(city: str, date: str, start_time: str, end_time: str) -> list:
    """Find other courts or times within the requested city and date, if supplied."""
    facilities = _find_facilities(city, "")
    venue_ids = [facility["venue_id"] for facility in facilities]
    slots = check_court_availability(venue_ids, date, "", "")
    results = _format_results(facilities, slots)
    # Prefer courts that can cover the original time range.
    if start_time:
        results.sort(key=lambda slot: not (
            slot["start_time"] <= start_time and slot["end_time"] >= end_time
        ))
    return results


# Fixed allowlist and argument schemas for structured function calls. The agent
# cannot call arbitrary Python functions or modify files.
TOOLS = {
    "find_facilities": (_find_facilities, {"city": str, "venue_id": str}),
    "check_court_availability": (
        check_court_availability, {"venue_ids": list, "date": str, "start_time": str, "end_time": str}
    ),
    "find_alternative_slots": (
        find_alternative_slots, {"city": str, "date": str, "start_time": str, "end_time": str}
    ),
    "format_results": (_format_results, {"facilities": list, "slots": list}),
}


def _call_tool(call: dict):
    name, arguments = call["name"], call["arguments"]
    if name not in TOOLS or not isinstance(arguments, dict):
        raise ValueError("Invalid tool call.")
    function, schema = TOOLS[name]
    if set(arguments) != set(schema) or any(not isinstance(arguments[k], t) for k, t in schema.items()):
        raise ValueError("Invalid tool arguments.")
    return function(**arguments)


def _approved_filters(plan: dict, approved: bool) -> dict:
    if approved is not True:
        raise PermissionError("Human approval is required before executing the plan.")
    if not isinstance(plan, dict) or plan.get("status") != "pending_approval":
        raise ValueError("A pending plan is required.")
    validated = create_plan(plan.get("filters"))
    if plan != validated:
        raise ValueError("The plan was changed; create and review a new plan.")
    return validated["filters"]


def execute_cached_plan(plan: dict, *, approved: bool = False) -> dict:
    """Replay a recorded search with the same approved filters."""
    filters = _approved_filters(plan, approved)
    with CACHE_FILE.open(encoding="utf-8") as file:
        examples = json.load(file)
    for example in examples:
        if example["filters"] == filters:
            result = example["result"]
            result["trace"].insert(1, "Replayed a recorded timeline. Search tools were not run.")
            return {**result, "execution_mode": "cached"}
    raise ValueError("No cached search matches these filters. Choose a recorded example or submit a Live plan.")


def execute_plan(plan: dict, *, approved: bool = False, max_steps: int = MAX_AGENT_STEPS) -> dict:
    """Run a bounded, rule-driven ReAct loop after explicit human approval.

    Each iteration chooses one structured tool call based on prior observations.
    This local policy does not use an LLM and performs no booking.
    """
    filters = _approved_filters(plan, approved)
    if type(max_steps) is not int or not 1 <= max_steps <= MAX_AGENT_STEPS:
        raise ValueError(f"max_steps must be between 1 and {MAX_AGENT_STEPS}.")
    time_filters = {key: filters[key] for key in ("date", "start_time", "end_time")}
    observations = {}
    timeline = []
    for step in range(1, max_steps + 1):
        if "facilities" not in observations:
            decision = "Find facilities matching the requested location."
            call = {"name": "find_facilities", "arguments": {"city": filters["city"], "venue_id": filters["venue_id"]}}
            key = "facilities"
        elif "slots" not in observations:
            decision = "Search availability for the facilities found."
            call = {"name": "check_court_availability", "arguments": {
                "venue_ids": [v["venue_id"] for v in observations["facilities"]], **time_filters,
            }}
            key = "slots"
        elif not observations["slots"]:
            decision = "No exact match. Look for other courts or times within the approved city and date."
            call = {"name": "find_alternative_slots", "arguments": {"city": filters["city"], **time_filters}}
            key = "results"
        else:
            decision = "Combine matching slots with their facility details."
            call = {"name": "format_results", "arguments": {"facilities": observations["facilities"], "slots": observations["slots"]}}
            key = "results"
        try:
            result = _call_tool(call)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            timeline.append({"step": step, "decision": decision, "tool": call["name"],
                             "arguments": call["arguments"], "error": str(exc)})
            return {"status": "error", "results": [], "timeline": timeline, "execution_mode": "live",
                    "trace": ["Tool failed; search stopped.", "No booking was created."]}
        timeline.append({"step": step, "decision": decision, "tool": call["name"],
                         "arguments": call["arguments"], "result": result})
        observations[key] = result
        if key == "results":
            break
    complete = "results" in observations
    results = observations.get("results", [])
    if not complete:
        summary = "Search stopped at the step limit before completion."
    elif not observations["slots"]:
        summary = f"No exact matches. Found {len(results)} alternative fictional slots."
    else:
        summary = f"Found {len(results)} matching fictional availability slots."
    return {"status": "completed" if complete else "step_limit_reached", "results": results,
            "timeline": timeline, "execution_mode": "live",
            "trace": ["Human approved the search plan.", summary,
                "No booking was created."]}
