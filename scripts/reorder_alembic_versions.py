#!/usr/bin/env python3
from pathlib import Path
import re
import sys

VERSIONS_DIR = Path("app/alembic/primary_db/versions")

# Match:
# revision: str = 'abc'
REVISION_RE = re.compile(
    r"^revision\s*:\s*[^=]+=\s*['\"](.+?)['\"]",
    re.M,
)

# Match:
# down_revision: str | None = 'abc'
# down_revision: str | None = None
DOWN_REV_RE = re.compile(
    r"^(down_revision\s*:\s*[^=]+=\s*).+",
    re.M,
)

def get_revision(path: Path) -> str:
    text = path.read_text()
    m = REVISION_RE.search(text)
    if not m:
        raise RuntimeError(
            f"❌ revision not found in {path.name}"
        )
    return m.group(1)

def rewrite_down_revision(path: Path, down_revision: str | None):
    text = path.read_text()

    # Capture revision BEFORE edit
    original_revision = get_revision(path)

    # Rewrite only down_revision
    if down_revision is None:
        text = DOWN_REV_RE.sub(r"\1None", text)
    else:
        text = DOWN_REV_RE.sub(rf"\1'{down_revision}'", text)

    path.write_text(text)

    # Verify revision unchanged
    new_revision = get_revision(path)
    if original_revision != new_revision:
        raise RuntimeError(
            f"🚨 REVISION MODIFIED in {path.name}! "
            f"{original_revision} → {new_revision}"
        )

def main():
    if not VERSIONS_DIR.exists():
        print(f"❌ Versions directory not found: {VERSIONS_DIR}")
        sys.exit(1)

    files = sorted(
        p for p in VERSIONS_DIR.iterdir()
        if p.suffix == ".py"
    )

    if not files:
        print("❌ No migration files found")
        sys.exit(1)

    print("\n📦 Migration order (source of truth):")
    for f in files:
        print("  -", f.name)

    prev_revision = None

    for idx, f in enumerate(files):
        current_revision = get_revision(f)

        rewrite_down_revision(f, prev_revision)

        print(
            f"✔ {f.name}\n"
            f"    revision      = {current_revision}\n"
            f"    down_revision = {prev_revision}"
        )

        prev_revision = current_revision

    print("\n✅ down_revision chain fixed safely")
    print("🔒 revision values preserved")

if __name__ == "__main__":
    main()
