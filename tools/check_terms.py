#!/usr/bin/env python3
"""Check that acronyms and glossary terms used in the guide are registered.

Usage:
    python tools/check_terms.py [repo_root]

The check ignores fenced code, inline code, URLs, and HTML tags, so command
flags and registry paths do not count as acronyms. A token must appear at
least twice to be reported. Add a deliberate exception to
tools/term-allowlist.txt with a short reason.
"""
import argparse
import os
import re
import sys
from collections import Counter

ACRONYM = re.compile(r"\b[A-Z][A-Z0-9]{1,5}\b")
E_ROW = re.compile(r"^\|\s*([^|]+?)\s*\|\s*(.+?)\s*\|$")
C_TERM = re.compile(r"^-\s+\*\*(.+?)\*\*")
CODE_FENCE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE = re.compile(r"`[^`]*`")
URL = re.compile(r"https?://\S+")
HTML_TAG = re.compile(r"<[^>]+>")


def strip_noise(text):
    text = CODE_FENCE.sub(" ", text)
    text = INLINE_CODE.sub(" ", text)
    text = URL.sub(" ", text)
    text = HTML_TAG.sub(" ", text)
    text = text.replace("ATT&CK", " ")
    return text


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def registered(path):
    """Return the set of acronyms or terms registered in an appendix."""
    names = set()
    for line in read(path).splitlines():
        row = E_ROW.match(line)
        if row:
            names.update(part.strip() for part in row.group(1).split(","))
            continue
        term = C_TERM.match(line)
        if term:
            names.add(term.group(1).strip())
    expanded = set()
    for name in names:
        for part in re.split(r"\s*/\s*", name):
            expanded.add(part.strip())
    return {name for name in expanded if name}


def allowlist(path):
    if not os.path.exists(path):
        return set()
    words = set()
    for line in read(path).splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            words.add(line)
    return words


def guide_files(root):
    yield os.path.join(root, "README.md")
    docs = os.path.join(root, "docs")
    for name in sorted(os.listdir(docs)):
        if not name.endswith(".md"):
            continue
        if name in {"appendix-c-glossary.md", "appendix-e-acronyms.md"}:
            continue
        yield os.path.join(docs, name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=None)
    args = parser.parse_args()
    root = args.root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    known = registered(os.path.join(root, "docs", "appendix-e-acronyms.md"))
    known |= registered(os.path.join(root, "docs", "appendix-c-glossary.md"))
    known_upper = {name.upper() for name in known}
    allowed = allowlist(os.path.join(root, "tools", "term-allowlist.txt"))

    counts = Counter()
    for path in guide_files(root):
        if not os.path.exists(path):
            continue
        for token in ACRONYM.findall(strip_noise(read(path))):
            if token.isdigit():
                continue
            counts[token] += 1

    missing = sorted(
        token for token, count in counts.items()
        if count >= 2 and token.upper() not in known_upper and token not in allowed
    )
    for token in missing:
        print(f"unregistered: {token} ({counts[token]} uses)")
    print(f"missing terms: {len(missing)}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
