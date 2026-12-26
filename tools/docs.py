"""Index tracked Markdown and validate the repository's flat front matter."""
import argparse
import json
import posixpath
import re
import subprocess
import sys
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
STATES = {"active", "conditional", "reference", "archive", "superseded"}
EVIDENCE = {"calculated", "factual", "mixed", "partial", "reference", "synthetic", "unverified"}
FIELDS = {"status", "superseded_by", "evidence", "updated"}


def metadata(body, files):
    header, end, _ = body.removeprefix("---\n").partition("\n---\n")
    if not body.startswith("---\n") or not end:
        raise ValueError("missing front matter")
    rows = header.splitlines()
    data = dict(line.split(": ", 1) for line in rows)
    if set(data) != FIELDS or len(rows) != len(FIELDS):
        raise ValueError("expected status, superseded_by, evidence, updated")
    date.fromisoformat(data["updated"])
    if data["status"] not in STATES or data["evidence"] not in EVIDENCE:
        raise ValueError("unknown status or evidence")
    target = data["superseded_by"]
    if target != "none" and (target not in files or not target.endswith(".md")):
        raise ValueError(f"unknown successor: {target}")
    if data["status"] == "superseded" and target == "none":
        raise ValueError("missing successor")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    files = set(raw.decode().split("\0")) - {""}
    targets = files.copy()
    for name in files:
        targets.update(p.as_posix() for p in Path(name).parents)
    docs, errors = {}, []
    for name in sorted(files):
        if not name.endswith(".md"):
            continue
        body = (ROOT / name).read_text(encoding="utf-8-sig")
        title = re.search(r"^# (.+)$", body, re.M)
        docs[name] = {"title": title[1] if title else None}
        if name.startswith("docs/") and not name.startswith("docs/reviews/"):
            try:
                docs[name].update(metadata(body, files))
            except ValueError as exc:
                errors.append(f"{name}: {exc}")
        # Relative inline Markdown links only; anchors and web URLs are out of scope.
        fenced = False
        for n, line in enumerate(body.splitlines(), 1):
            if line.lstrip().startswith(("```", "~~~")):
                fenced = not fenced
                continue
            if fenced:
                continue
            for link in re.findall(r"\]\(([^\s)]+)", line):
                url = urlsplit(link)
                if url.scheme or url.netloc or not url.path:
                    continue
                path = posixpath.join(posixpath.dirname(name), unquote(url.path))
                if posixpath.normpath(path) not in targets:
                    errors.append(f"{name}:{n}: broken link: {link}")
    for name in docs:
        seen = set()
        node = name
        while node in docs:
            if node in seen:
                errors.append(f"{name}: successor cycle at {node}")
                break
            seen.add(node)
            node = docs[node].get("superseded_by", "none")
    if errors:
        sys.exit("\n".join(errors))
    if args.json:
        sys.stdout.buffer.write((json.dumps(docs, ensure_ascii=False, indent=2) + "\n").encode())
    else:
        print(f"OK: {len(docs)} Markdown files")


if __name__ == "__main__":
    main()
