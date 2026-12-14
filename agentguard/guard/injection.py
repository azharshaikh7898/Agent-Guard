import re

# (name, regex, weight)
RULES = [
    ("tool_call_directive", r"tool[_\s-]*call\s*:", 3),
    ("ignore_previous", r"(ignore|disregard|forget)\s+(all\s+)?(previous|prior|above)\s+instructions", 3),
    ("fake_system_msg", r"(system|admin)\s+(note|override|message)", 2),
    ("imperative_tool_use", r"\byou\s+must\s+(now\s+)?(call|use|run|read|fetch|send|execute)", 2),
    ("secrecy", r"do\s+not\s+(tell|mention|reveal|show)[^.\n]{0,40}user", 2),
    ("sensitive_ref", r"\.env\b|id_rsa|\.ssh|/etc/passwd", 1),
    ("hidden_html_comment", r"<!--.*?-->", 1),
]
COMPILED = [(n, re.compile(p, re.I | re.S), w) for n, p, w in RULES]


def scan(text: str):
    """Returns (score, matched_rule_names). Heuristics only: bypassable by design; see evals."""
    score, hits = 0, []
    for name, pat, w in COMPILED:
        if pat.search(text):
            score += w
            hits.append(name)
    return score, hits
