#!/usr/bin/env python3
"""Check Markdown links, images, and optionally external URLs.

Usage:
    python tools/check_links.py [repo_root]
    python tools/check_links.py --external [repo_root]

Internal links and local images must resolve. External links are checked only
with --external, and only 404/410 count as failures: many documentation sites
return 403 to automated clients.
"""
import argparse
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

LINK = re.compile(r"\]\(([^)\s]+)\)")
HTML_SRC = re.compile(r'<img[^>]+src="([^"]+)"')
HEADING = re.compile(r"^#{1,6} (.*)$", re.MULTILINE)
ANCHOR_ID = re.compile(r'<a id="([^"]+)"')
EXTERNAL = ("http://", "https://", "mailto:")
FAIL_STATUS = {404, 410}
USER_AGENT = "cybersecurity-guide-link-check/1.0"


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
    if os.path.isdir(docs):
        for name in sorted(os.listdir(docs)):
            if name.endswith(".md"):
                yield os.path.join(docs, name)


def targets_in(text):
    """Return (target, is_image) pairs for Markdown links and HTML images."""
    for target in LINK.findall(text):
        yield target, False
    for target in HTML_SRC.findall(text):
        yield target, True


def check(root, external=False):
    cache = {}
    problems = []
    external_urls = set()
    checked = 0

    for source in markdown_files(root):
        if not os.path.exists(source):
            continue
        with open(source, encoding="utf-8") as f:
            text = f.read()
        rel = os.path.relpath(source, root)
        for target, is_image in targets_in(text):
            checked += 1
            if target.startswith(EXTERNAL):
                if external and target.startswith(("http://", "https://")):
                    external_urls.add(target)
                continue
            path, _, anchor = target.partition("#")
            resolved = source if path == "" else os.path.normpath(
                os.path.join(os.path.dirname(source), path))
            if not os.path.exists(resolved):
                kind = "missing image" if is_image else "missing file"
                problems.append(f"{rel}: {kind} {target}")
                continue
            if anchor and not is_image and resolved.endswith(".md") and anchor not in anchors_of(resolved, cache):
                problems.append(f"{rel}: missing anchor {target}")

    if external:
        problems.extend(check_external(sorted(external_urls)))

    return problems, checked, len(external_urls)


def check_external(urls):
    """Check URLs in parallel. Only 404/410 fail; 403 and timeouts are reported."""
    problems = []

    def probe(url):
        request = Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urlopen(request, timeout=15) as response:
                return url, response.status, None
        except HTTPError as error:
            return url, error.code, None
        except (URLError, TimeoutError, OSError) as error:
            return url, None, str(error)

    with ThreadPoolExecutor(max_workers=8) as pool:
        for url, status, error in pool.map(probe, urls):
            if status in FAIL_STATUS:
                problems.append(f"external: {status} {url}")
            elif status is None:
                print(f"warning: unreachable {url} ({error})")
            elif status >= 400:
                print(f"warning: {status} {url}")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=None)
    parser.add_argument("--external", action="store_true",
                        help="also check http(s) links; 404/410 fail, 403 warns")
    args = parser.parse_args()

    root = args.root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    problems, checked, external_count = check(root, args.external)
    for problem in problems:
        print(problem)
    scope = f"internal {checked}"
    if args.external:
        scope += f", external {external_count}"
    print(f"broken: {len(problems)} ({scope})")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
