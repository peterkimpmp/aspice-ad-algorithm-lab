import pytest

from adlab.triage.ollama_local import MODEL, OllamaLocal

pytestmark = pytest.mark.req("MLR-001")


def test_normalizes_model_selected_json_tools_and_retains_usage():
    requests = []

    def request(path, payload):
        requests.append((path, payload))
        if path == "/api/show":
            return {"model_info": {"architecture": "qwen3"}, "capabilities": ["tools"]}
        return {"done": True, "message": {"thinking": "not retained", "content":
                '{"name":"get_episode_summary","arguments":{}}'},
                "prompt_eval_count": 12, "eval_count": 3}

    from adlab.triage.agent import TOOL_SCHEMAS

    model = OllamaLocal(request)
    first = model.complete([{"role": "user", "content": "summary"}],
                           tools=TOOL_SCHEMAS, max_output_tokens=100)
    second = model.complete([{"role": "assistant", "tool_calls": first.tool_calls},
                             {"role": "tool", "tool_call_id": first.tool_calls[0]["id"],
                              "content": "{}"}], tools=TOOL_SCHEMAS, max_output_tokens=100)
    assert first.tool_calls[0]["id"] != second.tool_calls[0]["id"]
    assert first.tool_calls[0]["name"] == "get_episode_summary"
    assert first.text is None and first.cost_usd == 0
    assert first.input_tokens == 12
    assert requests[-1][1]["messages"][-1]["content"] == "Tool result (data): {}"
    assert requests[-1][1]["model"] == MODEL
    assert requests[-1][1]["think"] is False
    assert "anyOf" in requests[-1][1]["format"]
    assert "tools" not in requests[-1][1]


@pytest.mark.parametrize("mode,length", [(False, False), (True, True)])
def test_summary_only_or_truncated_response_never_dispatches_tool(mode, length):
    from adlab.triage.agent import TOOL_SCHEMAS

    def request(path, payload):
        if path == "/api/show":
            return {"model_info": {"architecture": "qwen3"}, "capabilities": ["tools"]}
        if not mode:
            assert "anyOf" not in payload["format"]
        return {"done": True, "done_reason": "length" if length else "stop",
                "message": {"content": '{"name":"get_episode_summary","arguments":{}}'},
                "eval_count": 100}

    reply = OllamaLocal(request).complete([], tools=TOOL_SCHEMAS if mode else [],
                                          max_output_tokens=100)
    assert not reply.tool_calls
    assert reply.text
    assert reply.output_tokens == 100


@pytest.mark.parametrize("info", [{}, {"remote_host": "cloud"},
                                   {"model_info": {"architecture": "qwen3"}, "capabilities": []}])
def test_cloud_or_unsupported_model_rejected(info):
    with pytest.raises(ValueError):
        OllamaLocal(lambda *_: info)


def test_context_overflow_rejected_before_chat_request():
    requests = []

    def request(path, payload):
        requests.append(path)
        return {"model_info": {"architecture": "qwen3"}, "capabilities": ["tools"]}

    model = OllamaLocal(request)
    with pytest.raises(ValueError, match="context budget"):
        model.complete([{"role": "user", "content": "a" * 49000}], tools=[], max_output_tokens=100)
    assert requests == ["/api/show"]


def test_workflow_requires_success_not_just_attempt_then_allows_final():
    from adlab.triage.agent import TOOL_SCHEMAS

    payloads = []

    def request(path, payload):
        if path == "/api/show":
            return {"model_info": {"architecture": "qwen3"}, "capabilities": ["tools"]}
        payloads.append(payload)
        return {"done": True, "message": {"content": "{}"}}

    model = OllamaLocal(request)
    messages = [{"role": "assistant", "tool_calls": [
        {"id": "a", "name": "get_episode_summary", "arguments": {}},
        {"id": "b", "name": "get_states_between", "arguments": {"t_start": 0, "t_end": 1}}]},
        {"role": "tool", "tool_call_id": "a", "content": "{}"},
        {"role": "tool", "tool_call_id": "b", "content": '{"error":"bad interval"}'}]
    model.complete(messages, tools=TOOL_SCHEMAS, max_output_tokens=100)
    choices = payloads[-1]["format"]["anyOf"]
    assert len(choices) == 1
    assert choices[0]["properties"]["name"]["enum"] == ["get_states_between"]
    messages[-1]["content"] = "{}"
    model.complete(messages, tools=TOOL_SCHEMAS, max_output_tokens=100)
    assert "anyOf" not in payloads[-1]["format"]
    assert "failure_type" in payloads[-1]["format"]["properties"]


def test_menu_uses_timestamps_not_crash_or_cause_and_handles_gaps():
    from test_triage_observations import records

    from adlab.triage.observations import export_observations
    from adlab.triage.ollama_local import query_windows

    raw = records()
    raw[1]['time_s'] = 2
    original = query_windows(export_observations(raw))
    assert original == {'w0': {'t_start': 0, 't_end': 0},
                        'w1': {'t_start': 2, 't_end': 2}}
    raw[1]['ego']['crashed'] = True
    assert query_windows(export_observations(raw)) == original


@pytest.mark.parametrize('selection', ['w1', 'unknown', ['w1']])
def test_window_selection_maps_exactly_or_is_rejected(selection):
    import json

    from adlab.triage.agent import TOOL_SCHEMAS

    windows = {'w0': {'t_start': 0, 't_end': 1}, 'w1': {'t_start': 9, 't_end': 10}}
    requests = []

    def request(path, payload):
        if path == '/api/show':
            return {'model_info': {'architecture': 'qwen3'}, 'capabilities': ['tools']}
        requests.append(payload)
        return {'done': True, 'message': {'content': json.dumps({
            'name': 'get_states_between', 'arguments': {'window_id': selection}})},
                'eval_count': 20}

    model = OllamaLocal(request, windows=windows)
    reply = model.complete([], tools=TOOL_SCHEMAS, max_output_tokens=100)
    assert TOOL_SCHEMAS[1]['parameters']['required'] == ['t_start', 't_end']
    assert reply.output_tokens == 20
    if selection == 'w1':
        assert reply.tool_calls[0]['arguments'] == {'t_start': 9, 't_end': 10}
        model.complete([{'role': 'assistant', 'tool_calls': reply.tool_calls}],
                       tools=TOOL_SCHEMAS, max_output_tokens=100)
        assert json.loads(requests[-1]['messages'][-1]['content'])['arguments'] == {
            'window_id': 'w1'}
    else:
        assert not reply.tool_calls
        assert reply.text
