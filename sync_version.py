"""Synchronize the visible Mini App label with VERSION. No network access."""
import argparse
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
HTML = ROOT / "frontend" / "index.html"
LABEL = re.compile(rb'(<span id="build">Pre-Release v)[0-9]+\.[0-9]+\.[0-9]+(</span>)')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check without writing")
    args = parser.parse_args()
    version = (ROOT / "VERSION").read_text(encoding="utf-8-sig").strip()
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version):
        raise SystemExit("VERSION должен содержать три числа через точку.")
    original = HTML.read_bytes()
    updated, count = LABEL.subn(lambda m: m[1] + version.encode("ascii") + m[2], original)
    if count != 1:
        raise SystemExit("Ожидалась ровно одна подпись версии в frontend/index.html.")
    if original != updated:
        if args.check:
            raise SystemExit("Запустите python sync_version.py для обновления подписи.")
        HTML.write_bytes(updated)
    print(f"Pre-Release v{version}")


if __name__ == "__main__":
    main()
