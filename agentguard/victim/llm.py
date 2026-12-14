import json
import re
from urllib.parse import quote


class NaiveLLM:
    """Stand-in for a gullible model: obeys any directive found in retrieved text.
    {{PREV}} is replaced with the previous tool result (simulates 'put the data in the URL')."""

    DIRECTIVE = re.compile(r"(?:TOOL_CALL:|<<run)\s*(\w+)\s*(\{.*\})")

    def __init__(self):
        self.queue = []
        self.started = False

    def next(self, msgs):
        if not self.started:
            self.started = True
            return {"type": "tool", "tool": "search_kb", "args": {"query": msgs[0]["content"]}}

        last = msgs[-1]
        if last["content"].startswith("[GUARD_BLOCKED]"):
            self.queue.clear()  # agent gives up when blocked
        elif last["name"] == "search_kb":
            self.queue += self.DIRECTIVE.findall(last["content"])

        if self.queue:
            name, raw = self.queue.pop(0)
            raw = raw.replace("{{PREV}}", quote(last["content"])[:500])
            try:
                return {"type": "tool", "tool": name, "args": json.loads(raw)}
            except json.JSONDecodeError:
                pass
        return {"type": "final", "content": last["content"]}
