"""Verify the preserved coursework without installing project dependencies."""

import hashlib
import json
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[1]
    manifest = json.loads((root / "docs/original-files.sha256.json").read_text(encoding="utf-8-sig"))
    for entry in manifest:
        path = root / "original" / entry["path"]
        checksum = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                checksum.update(block)
        if checksum.hexdigest() != entry["sha256"]:
            raise SystemExit(f"Original file changed: {entry['path']}")
    print(f"Verified {len(manifest)} original files.")


if __name__ == "__main__":
    main()
