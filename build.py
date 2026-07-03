#!/usr/bin/env python3
"""Render the catechism site to a static HTML file for GitHub Pages."""

import json
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

OUTPUT_DIR = Path("dist")


def main():
    data_file = Path("data/questions.json")
    questions = json.loads(data_file.read_text(encoding="utf-8"))

    env = Environment(loader=FileSystemLoader("templates"))
    template = env.get_template("index.html")
    html = template.render(questions=questions)

    OUTPUT_DIR.mkdir(exist_ok=True)
    (OUTPUT_DIR / "index.html").write_text(html, encoding="utf-8")
    print(f"Wrote {OUTPUT_DIR / 'index.html'} ({len(html)} bytes)")


if __name__ == "__main__":
    main()
