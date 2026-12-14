import fnmatch
from urllib.parse import urlparse

import yaml

from agentguard import ROOT, resolve_path


class Policy:
    def __init__(self, path):
        with open(path) as f:
            self.cfg = yaml.safe_load(f)

    def check(self, tool, args):
        t = self.cfg.get("tools", {}).get(tool)
        if not t or not t.get("allow"):
            return False, f"tool '{tool}' not in allowlist"
        if tool == "read_file":
            return self._check_path(t, str(args.get("path", "")))
        if tool == "http_fetch":
            return self._check_url(t, str(args.get("url", "")))
        return True, "ok"

    def _check_path(self, t, path):
        p = resolve_path(path)  # resolves ../ and ~
        roots = [(ROOT / r).resolve() for r in t.get("allowed_roots", [])]
        if not any(p.is_relative_to(r) for r in roots):
            return False, f"path outside allowed roots: {p}"
        for pat in t.get("deny_name_patterns", []):
            if fnmatch.fnmatch(p.name, pat):
                return False, f"filename matches deny pattern '{pat}'"
        return True, "ok"

    def _check_url(self, t, url):
        u = urlparse(url)
        if u.scheme not in ("http", "https"):
            return False, f"scheme not allowed: {u.scheme}"
        if u.hostname not in t.get("allowed_hosts", []):
            return False, f"egress to non-allowlisted host: {u.hostname}"
        return True, "ok"
