import json

import pytest
from test_triage_observations import records

from adlab.triage.agent import Reply, run_agent
from adlab.triage.observations import export_observations

pytestmark = pytest.mark.req("MLR-001")
FINAL = json.dumps({"failure_type": "collision", "likely_cause": "uncertain", "evidence": [0, 1]})


def call(cid, name="get_episode_summary", **arguments):
    return {"id": cid, "name": name, "arguments": arguments}


def reply(text=None, calls=()):
    return Reply(text=text, tool_calls=calls, input_tokens=10, output_tokens=5, cost_usd=0.01)


class ScriptedModel:
    def __init__(self, replies):
        self.replies = iter(replies)
        self.requests = []

    def complete(self, messages, **kwargs):
        self.requests.append({"messages": messages, **kwargs})
        response = next(self.replies)
        if isinstance(response, Exception):
            raise response
        return response


def run(replies, **kwargs):
    model = ScriptedModel(replies)
    return run_agent(export_observations(records()), model, **kwargs), model


def two_tools():
    return reply(calls=(call("1"), call("2", "get_states_between", t_start=0, t_end=1)))


def test_two_distinct_successful_tools_then_valid_prediction():
    result, model = run([two_tools(), reply(FINAL)])
    assert result["status"] == "ok"
    assert len(result["tool_trace"]) == 2
    assert all(t["status"] == "ok" for t in result["tool_trace"])
    assert len(model.requests[1]["messages"]) == 5
    assert result["input_tokens"] == 20
    assert result["cost_usd"] == pytest.approx(0.02)
    assert result["latency_s"] >= sum(t["latency_s"] for t in result["tool_trace"])


def test_summary_ablation_same_summary_budget_but_no_tools():
    tools, a = run([two_tools(), reply(FINAL)])
    summary, b = run([reply(FINAL)], mode="summary_only")
    assert summary["status"] == tools["status"] == "ok"
    assert a.requests[0]["messages"][1] == b.requests[0]["messages"][1]
    assert a.requests[0]["max_output_tokens"] == b.requests[0]["max_output_tokens"]
    assert b.requests[0]["tools"] == [] and summary["tool_trace"] == []


def test_final_before_tools_can_repair_once():
    result, _ = run([reply(FINAL), two_tools(), reply(FINAL)])
    assert result["status"] == "ok" and result["repairs"] == 1


def test_two_calls_to_same_tool_do_not_satisfy_protocol():
    result, _ = run([reply(calls=(call("1"), call("2"))), reply(FINAL), reply(FINAL)])
    assert result["status"] == "error"
    assert result["error"] == "invalid_final_after_repair"
    assert result["prediction"] is None


def test_rejected_query_does_not_count_as_success():
    result, _ = run([reply(calls=(call("1"), call("2", "get_states_between", t_start=0, t_end=9))),
                     reply(FINAL), reply(FINAL)])
    assert result["tool_trace"][1]["status"] == "error"
    assert result["status"] == "error"


def test_invalid_final_after_repair_retains_all_costs():
    result, _ = run([reply('{"failure_type":"invented"}'), reply("not json")], mode="summary_only")
    assert result["error"] == "invalid_final_after_repair"
    assert result["output_tokens"] == 10
    assert result["cost_usd"] == pytest.approx(0.02)


def test_tool_budget_counts_rejected_calls():
    result, _ = run([reply(calls=(call("1", "read_file", path="annotations"), call("2")))],
                    max_tool_calls=1)
    assert result["error"] == "tool_call_budget_exhausted"
    assert len(result["tool_trace"]) == 1
    assert result["tool_trace"][0]["status"] == "error"


def test_model_budget_stops_without_final():
    result, model = run([two_tools()], max_model_calls=1)
    assert result["error"] == "model_call_budget_exhausted"
    assert len(model.requests) == 1


def test_summary_only_rejects_any_tool_request():
    result, _ = run([two_tools()], mode="summary_only")
    assert result["error"] == "unexpected_tool_response"
    assert result["tool_trace"] == []


@pytest.mark.req("MLR-002")
def test_transport_error_is_not_counted_as_free():
    result, _ = run([two_tools(), TimeoutError("do not expose provider secrets")])
    assert result["cost_usd"] is None and result["input_tokens"] is None
    assert result["model_trace"][0]["cost_usd"] == 0.01
    assert result["model_trace"][1]["error_type"] == "TimeoutError"
    assert "secrets" not in json.dumps(result)


@pytest.mark.req("MLR-002")
def test_unknown_cost_and_usage_remain_unknown():
    result, _ = run([Reply(text=FINAL)], mode="summary_only")
    assert result["status"] == "ok"
    assert result["cost_usd"] is None and result["output_tokens"] is None


def test_duplicate_call_id_rejected():
    result, _ = run([reply(calls=(call("1"), call("1", "get_states_between", t_start=0, t_end=1))),
                     reply(FINAL), reply(FINAL)])
    assert result["tool_trace"][1]["status"] == "error"
    assert result["status"] == "error"


@pytest.mark.parametrize("mode,budget", [("invalid", 8), ("tools", True), ("tools", 0)])
def test_invalid_configuration_rejected(mode, budget):
    with pytest.raises(ValueError):
        run([], mode=mode, max_model_calls=budget)
