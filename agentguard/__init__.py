from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def resolve_path(path: str) -> Path:
    """Expand ~, make absolute, and normalize ../ so policy checks can't be bypassed by traversal."""
    p = Path(path).expanduser()
    if not p.is_absolute():
        p = ROOT / p
    return p.resolve()
