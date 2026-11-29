"""Replace ```mermaid blocks in a Markdown file with rendered PNG images."""
import json
import re
import subprocess
import sys
from pathlib import Path

BLOCK = re.compile(r"^```mermaid\n(.*?)^```[ \t]*$", re.S | re.M)


def render(source: Path, out_dir: Path) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    puppeteer = out_dir / "puppeteer.json"
    # CI runners run Chromium as root, which needs --no-sandbox.
    puppeteer.write_text(json.dumps({"args": ["--no-sandbox"]}), encoding="utf-8")
    text = source.read_text(encoding="utf-8")
    count = 0

    def repl(match: re.Match) -> str:
        nonlocal count
        count += 1
        mmd = out_dir / f"diagram-{count}.mmd"
        png = out_dir / f"diagram-{count}.png"
        mmd.write_text(match.group(1), encoding="utf-8")
        subprocess.run(
            ["npx", "-y", "@mermaid-js/mermaid-cli", "-p", str(puppeteer),
             "-i", str(mmd), "-o", str(png), "-b", "white", "-s", "2"],
            check=True,
        )
        return f"![Diagram {count}]({png.as_posix()})\n"

    source.write_text(BLOCK.sub(repl, text), encoding="utf-8")
    return count


if __name__ == "__main__":
    total = render(Path(sys.argv[1]), Path(sys.argv[2]))
    print(f"rendered {total} diagram(s)")
