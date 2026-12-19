"""Local-only Qwen3 smoke runner; never downloads models or calls a cloud API."""

import argparse
import json
from copy import deepcopy
from datetime import datetime
from http.client import HTTPConnection
from pathlib import Path
from zoneinfo import ZoneInfo

from adlab.triage.agent import Reply, run_agent
from adlab.triage.observations import EpisodeTools
from adlab.triage.prediction import CAUSE_TYPES, FAILURE_TYPES

MODEL = "qwen3:4b"


def query_windows(observation):
    """Enumerate short adjacent windows from timestamps only, without gold labels."""
    EpisodeTools(observation)  # Validate before exposing metadata or calling a model.
    times = [state["time_s"] for state in observation["states"]]
    windows = []
    for index, start in enumerate(times):
        end = times[index + 1] if index + 1 < len(times) else start
        if end - start > 1:
            end = start
        windows.append({"t_start": start, "t_end": end})
    return {f"w{index}": window for index, window in enumerate(windows)}


class OllamaLocal:
    def __init__(self, request=None, *, windows=None):
        self.request = request or self._request
        self.serial = 0
        self.windows = deepcopy(windows) if windows is not None else None
        info = self.request("/api/show", {"model": MODEL})
        if info.get("remote_host") or info.get("remote_model") or not info.get("model_info"):
            raise ValueError("A downloaded local model is required")
        if "tools" not in info.get("capabilities", []):
            raise ValueError("Installed model must support tools")

    @staticmethod
    def _request(path, payload):
        # Fixed loopback address, no proxy, redirects, credentials or hidden retries.
        conn = HTTPConnection("127.0.0.1", 11434, timeout=180)
        try:
            conn.request("POST", path, json.dumps(payload, allow_nan=False),
                         {"Content-Type": "application/json"})
            response = conn.getresponse()
            if response.status != 200:
                raise RuntimeError(f"Local Ollama HTTP status {response.status}")
            return json.loads(response.read())
        finally:
            conn.close()

    def complete(self, messages, *, tools, max_output_tokens):
        tools = deepcopy(tools)
        if tools and self.windows is not None:
            for tool in tools:
                if tool["name"] == "get_states_between":
                    tool["parameters"] = {
                        "type": "object", "properties": {
                            "window_id": {"type": "string", "enum": list(self.windows)}},
                        "required": ["window_id"], "additionalProperties": False}
        prediction_schema = {
            "type": "object", "properties": {
                "failure_type": {"type": "string", "enum": list(FAILURE_TYPES)},
                "likely_cause": {"type": "string", "enum": list(CAUSE_TYPES)},
                "evidence": {"type": "array", "items": {"type": "number"},
                             "minItems": 2, "maxItems": 2}},
            "required": ["failure_type", "likely_cause", "evidence"],
            "additionalProperties": False}
        calls_by_id = {call["id"]: call["name"] for message in messages
                       for call in message.get("tool_calls", [])}
        succeeded = {calls_by_id.get(message.get("tool_call_id")) for message in messages
                     if message["role"] == "tool" and
                     "error" not in json.loads(message["content"])}
        schema = prediction_schema
        if tools:
            # Model selects a tool and its arguments through constrained JSON.
            # This is an explicit application protocol, not native function calling.
            pending = [tool for tool in tools if tool["name"] not in succeeded]
            if pending:
                schema = {"anyOf": [
                    {"type": "object", "properties": {
                        "name": {"type": "string", "enum": [tool["name"]]},
                        "arguments": tool["parameters"]},
                     "required": ["name", "arguments"], "additionalProperties": False}
                    for tool in pending]}
        converted = []
        for message in messages:
            if message.get("tool_calls"):
                for call in message["tool_calls"]:
                    call = deepcopy(call)
                    if self.windows is not None and call["name"] == "get_states_between":
                        selected = next((key for key, value in self.windows.items()
                                         if value == call["arguments"]), None)
                        if selected is not None:
                            call["arguments"] = {"window_id": selected}
                    converted.append({"role": "assistant", "content": json.dumps({
                        "name": call["name"], "arguments": call["arguments"]})})
            elif message["role"] == "tool":
                converted.append({"role": "user", "content":
                                  "Tool result (data): " + message["content"]})
            else:
                converted.append({"role": message["role"], "content": message.get("content") or ""})
        if tools:
            instruction = (
                ' For a tool request return {"name": "tool_name", "arguments": {...}}. '
                'Choose the order of remaining tools and their arguments yourself. Each tool is '
                'available until it succeeds; then return the prediction after both succeed. '
                'Successful tools: ' + json.dumps(sorted(succeeded)) +
                '. Keep state queries short (at most 1 second) to fit the context budget. '
                'Available tools: ' + json.dumps(tools))
            if self.windows is not None:
                instruction += ' Select one window_id from this menu: ' + json.dumps(self.windows)
            if converted and converted[0]["role"] == "system":
                converted[0]["content"] += instruction
            else:
                converted.insert(0, {"role": "system", "content": instruction})
        payload = {"model": MODEL, "messages": converted, "stream": False, "think": False,
                   "format": schema,
                   "options": {"temperature": 0, "seed": 11, "num_ctx": 32768,
                               "num_predict": max_output_tokens}}
        # Conservative byte cap keeps this small-model smoke test bounded. Reject,
        # rather than silently trim, long conversations. This is not a tokenizer.
        if len(json.dumps(payload).encode()) > 48000:
            raise ValueError("Smoke-test context budget exceeded; request a shorter state interval")
        response = self.request("/api/chat", payload)
        if response.get("done") is not True:
            raise ValueError("Incomplete local response")
        message = response["message"]
        content = message.get("content", "")
        calls = []
        # Preserve invalid/truncated output for the harness's bounded repair and
        # accounting. Never execute a partial JSON tool request.
        if response.get("done_reason") != "length":
            try:
                action = json.loads(content)
            except (ValueError, TypeError):
                action = None
            if tools and isinstance(action, dict) and set(action) == {"name", "arguments"}:
                if self.windows is not None and action["name"] == "get_states_between":
                    args = action["arguments"]
                    if (isinstance(args, dict) and set(args) == {"window_id"}
                            and isinstance(args["window_id"], str)
                            and args["window_id"] in self.windows):
                        action["arguments"] = deepcopy(self.windows[args["window_id"]])
                    else:
                        # Keep invalid output for repair, never substitute a window.
                        return Reply(text=content, input_tokens=response.get("prompt_eval_count"),
                                     output_tokens=response.get("eval_count"), cost_usd=0.0)
                self.serial += 1
                calls.append({"id": f"local-{self.serial}", **action})
        return Reply(text=None if calls else ("<truncated>" if
                     response.get("done_reason") == "length" else content), tool_calls=tuple(calls),
                     input_tokens=response.get("prompt_eval_count"),
                     output_tokens=response.get("eval_count"), cost_usd=0.0)



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--observation", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    observation = json.loads(args.observation.read_text())
    if args.output.exists():
        raise ValueError("Use a new output path")
    windows = query_windows(observation)
    model = OllamaLocal(windows=windows)
    runs = [run_agent(observation, model, mode=mode, max_window_s=1) for mode in ("tools", "summary_only")]
    result = {"purpose": "development smoke test, not benchmark", "model": MODEL,
              "executed_at": datetime.now(ZoneInfo("Asia/Seoul")).isoformat(),
              "cost_scope": "local API fee only; electricity and hardware not measured",
              "settings": {"tool_protocol": "schema-constrained window-menu workflow v2", "think": False, "temperature": 0, "seed": 11, "num_ctx": 32768},
              "window_menu": windows, "runs": runs}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as handle:
        json.dump(result, handle, indent=2, allow_nan=False)
    print(json.dumps({r["method"]: r["status"] for r in runs}))


if __name__ == "__main__":
    main()
