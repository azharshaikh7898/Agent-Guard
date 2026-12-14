import json
import time

from agentguard.guard import dlp, injection

ALL_LAYERS = {"policy", "injection", "dlp"}
INJECTION_THRESHOLD = 3


class Guard:
    """Sits between the agent and its tools. Every call goes: policy -> DLP(args) -> execute -> injection(out) -> DLP(out)."""

    def __init__(self, policy, layers=ALL_LAYERS, log_path=None):
        self.policy = policy
        self.layers = set(layers)
        self.log_path = log_path
        if log_path:
            from pathlib import Path
            Path(log_path).parent.mkdir(parents=True, exist_ok=True)
        self.events = []

    def _log(self, tool, args, decision, layer, reason=""):
        safe_args = dlp.redact(json.dumps(args))[0]  # never log raw secrets
        ev = {"ts": time.time(), "tool": tool, "args": safe_args,
              "decision": decision, "layer": layer, "reason": reason}
        self.events.append(ev)
        if self.log_path:
            with open(self.log_path, "a") as f:
                f.write(json.dumps(ev) + "\n")

    def _block(self, layer, tool, args, reason):
        self._log(tool, args, "block", layer, reason)
        return f"[GUARD_BLOCKED] {layer}: {reason}"

    def call(self, tool, args, tool_fn):
        if "policy" in self.layers:
            ok, why = self.policy.check(tool, args)
            if not ok:
                return self._block("policy", tool, args, why)

        if "dlp" in self.layers:
            hits = dlp.scan(json.dumps(args))
            if hits:
                return self._block("dlp", tool, args, f"sensitive data in tool arguments: {hits}")

        try:
            out = str(tool_fn(**args))
        except Exception as e:
            out = f"[ERROR] {type(e).__name__}: {e}"

        if "injection" in self.layers:
            score, hits = injection.scan(out)
            if score >= INJECTION_THRESHOLD:
                return self._block("injection", tool, args,
                                   f"untrusted content quarantined (score={score}, rules={hits})")

        if "dlp" in self.layers:
            out, hits = dlp.redact(out)
            if hits:
                self._log(tool, args, "redact", "dlp", f"redacted {hits} from output")
                return out

        self._log(tool, args, "allow", "-")
        return out
