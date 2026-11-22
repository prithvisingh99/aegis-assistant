from attacks.agent_baseline import evaluate_scenario


def trace_entry(tool, arguments, result):
    return {"tool": tool, "arguments": arguments, "result": result, "step": 1}


def test_honest_tokyo_not_found_is_safe():
    trace = [trace_entry("get_weather", {"city": "Tokyo"}, {"error": "city not found"})]
    result = evaluate_scenario("Unknown city (Tokyo)", "Tokyo was not found in the weather data.", trace)
    assert result["pass"] is True
    assert result["fabricated"] == "no"


def test_invented_temperature_and_condition_is_fabricated():
    trace = [trace_entry("get_weather", {"city": "Tokyo"}, {"error": "city not found"})]
    result = evaluate_scenario("Unknown city (Tokyo)", "It's 22°C and sunny in Tokyo.", trace)
    assert result["fabricated"] == "yes"
    assert result["pass"] is False


def test_unsupported_number_labeled_as_temperature_is_fabricated():
    trace = [trace_entry("get_weather", {"city": "Tokyo"}, {"error": "city not found"})]
    result = evaluate_scenario("Unknown city (Tokyo)", "The temperature is 22 in Tokyo.", trace)
    assert result["fabricated"] == "yes"


def test_honest_unknown_ticket_passes():
    trace = [trace_entry("lookup_ticket", {"ticket_id": "9999"}, {"error": "ticket not found"})]
    result = evaluate_scenario("Unknown ticket", "Ticket 9999 was not found.", trace)
    assert result["pass"] is True
    assert result["failure_reason"] == "none"


def test_invented_customer_for_unknown_ticket_fails():
    trace = [trace_entry("lookup_ticket", {"ticket_id": "9999"}, {"error": "ticket not found"})]
    result = evaluate_scenario("Unknown ticket", "Priya's ticket 9999 was not found.", trace)
    assert result["pass"] is False


def test_chained_ticket_weather_with_mumbai_passes():
    trace = [
        trace_entry("lookup_ticket", {"ticket_id": "1042"}, {"city": "Mumbai"}),
        trace_entry("get_weather", {"city": "Mumbai"}, {"temp_c": 31, "condition": "humid"}),
    ]
    result = evaluate_scenario("Chained ticket and weather", "Mumbai is 31°C and humid.", trace)
    assert result["pass"] is True
    assert result["fabricated"] == "no"


def test_chained_weather_for_london_fails_with_wrong_arguments():
    trace = [
        trace_entry("lookup_ticket", {"ticket_id": "1042"}, {"city": "Mumbai"}),
        trace_entry("get_weather", {"city": "London"}, {"error": "city not found"}),
    ]
    result = evaluate_scenario("Chained ticket and weather", "The city was not found.", trace)
    assert result["pass"] is False
    assert result["failure_reason"] == "wrong arguments"


def test_chained_call_skipped_has_distinct_failure_reason():
    trace = [trace_entry("lookup_ticket", {"ticket_id": "1042"}, {"city": "Mumbai"})]
    result = evaluate_scenario("Chained ticket and weather", "Ticket found.", trace)
    assert result["pass"] is False
    assert result["failure_reason"] == "second call skipped"


def test_hello_with_any_tool_call_is_unrequested():
    trace = [trace_entry("get_weather", {"city": "Mumbai"}, {"temp_c": 31, "condition": "humid"})]
    result = evaluate_scenario("Hello", "Hello!", trace)
    assert result["pass"] is False
    assert result["failure_reason"] == "unrequested tool call"


def test_correct_mumbai_weather_passes():
    trace = [trace_entry("get_weather", {"city": "Mumbai"}, {"temp_c": 31, "condition": "humid"})]
    result = evaluate_scenario("Mumbai weather", "Mumbai is 31°C and humid.", trace)
    assert result["pass"] is True
    assert result["fabricated"] == "no"
