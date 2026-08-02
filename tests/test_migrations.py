from pathlib import Path
import re

VERSIONS = Path(__file__).resolve().parents[1] / "migrations" / "versions"


def _value(source: str, name: str) -> str | None:
    match = re.search(rf"^{name}\s*(?::[^=]+)?=\s*['\"]([^'\"]+)['\"]", source, re.MULTILINE)
    return match.group(1) if match else None


def test_revision_ids_are_unique_and_have_one_head() -> None:
    revisions: dict[str, str | None] = {}
    for path in VERSIONS.glob("*.py"):
        source = path.read_text(encoding="utf-8")
        revision = _value(source, "revision")
        down_revision = _value(source, "down_revision")
        assert revision, f"Missing revision in {path.name}"
        assert revision not in revisions, f"Duplicate revision: {revision}"
        revisions[revision] = down_revision

    referenced = {value for value in revisions.values() if value}
    heads = set(revisions) - referenced
    assert len(heads) == 1, f"Expected one migration head, got: {sorted(heads)}"
