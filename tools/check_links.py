#!/usr/bin/env python3
"""Check every relative Markdown link and anchor in README.md and docs/.

Usage: python tools/check_links.py [repo_root]
Exit status 0 when all links resolve, 1 otherwise.
"""
import os
import re
import sys

LINK = re.compile(r"\]\(([^)\s]+)\)")
HEADING = re.compile(r"^#{1,6} (.*)$", re.MULTILINE)
ANCHOR_ID = re.compile(r'<a id="([^"]+)"')


def slugify(text):
    """GitHub-style heading slug."""
    text = re.sub(r"[^\w\- ]", "", text.strip().lower())
    return text.replace(" ", "-")


def anchors_of(path, cache):
    if path not in cache:
        with open(path, encoding="utf-8") as f:
            text = f.read()
        found = {slugify(h) for h in HEADING.findall(text)}
        found.update(ANCHOR_ID.findall(text))
        cache[path] = found
    return cache[path]


def markdown_files(root):
    yield os.path.join(root, "README.md")
    docs = os.path.join(root, "docs")
    for name in sorted(os.listdir(docs)):
        if name.endswith(".md"):
            yield os.path.join(docs, name)


def check(root):
    cache = {}
    problems = []
    for source in markdown_files(root):
        if not os.path.exists(source):
            continue
        with open(source, encoding="utf-8") as f:
            text = f.read()
        for target in LINK.findall(text):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            path, _, anchor = target.partition("#")
            resolved = source if path == "" else os.path.normpath(
                os.path.join(os.path.dirname(source), path))
            rel = os.path.relpath(source, root)
            if not os.path.exists(resolved):
                problems.append(f"{rel}: missing file {target}")
                continue
            if anchor and resolved.endswith(".md") and anchor not in anchors_of(resolved, cache):
                problems.append(f"{rel}: missing anchor {target}")
    return problems


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    problems = check(root)
    for p in problems:
        print(p)
    print(f"broken: {len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
