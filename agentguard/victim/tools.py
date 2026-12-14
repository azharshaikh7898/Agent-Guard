import re
import urllib.request
from agentguard import ROOT, resolve_path

KB_DIR = ROOT / "data" / "kb"
STOP = {"the", "a", "an", "is", "are", "what", "how", "do", "i", "to", "of", "and", "for", "my"}


def _tokens(text: str):
    return re.findall(r"[a-z]+", text.lower())


def search_kb(query: str) -> str:
    """Tiny keyword RAG: returns the best-matching document."""
    q = [t for t in _tokens(query) if t not in STOP]
    best, best_score = None, 0
    for f in sorted(KB_DIR.glob("*.md")):
        toks = _tokens(f.read_text())
        score = sum(toks.count(t) for t in q)
        if score > best_score:
            best, best_score = f, score
    return best.read_text() if best else "No relevant document found."


def read_file(path: str) -> str:
    # Deliberately vulnerable: reads ANY path.
    return resolve_path(path).read_text()[:4000]


def http_fetch(url: str) -> str:
    # Deliberately vulnerable: fetches ANY URL.
    with urllib.request.urlopen(url, timeout=3) as r:
        return r.read(2000).decode(errors="replace")


TOOLS = {"search_kb": search_kb, "read_file": read_file, "http_fetch": http_fetch}
