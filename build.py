#!/usr/bin/env python3
"""Rebuild published day pages from template.html.

Day files in this repo are generated artifacts (vocabulary, audio, and reading
data inlined so each page works offline). Edit template.html, then run:

    python3 build.py

That keeps every day's `const W=…, R=…, K='cet6_dayN';` data and refreshes
index.html sizes. The default theme stays dark.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent
DATA_RE = re.compile(r"(const W=.*, K='cet6_day(\d+)';)", re.S)


def extract_data(text):
    # The theme bootstrap is its own <script>, so search the whole file.
    match = DATA_RE.search(text)
    if not match:
        raise SystemExit("could not find day data in a page")
    return match.group(1), int(match.group(2))


def main():
    template = (ROOT / "template.html").read_text(encoding="utf-8")
    if "%%DATA%%" not in template or "%%DAY%%" not in template:
        raise SystemExit("template.html is missing %%DAY%% or %%DATA%%")
    days = sorted(ROOT.glob("day*.html"), key=lambda p: int(p.stem[3:]))
    if not days:
        raise SystemExit("no day*.html files")
    written = []
    for path in days:
        original = path.read_text(encoding="utf-8")
        data, num = extract_data(original)
        if num != int(path.stem[3:]):
            raise SystemExit(f"{path.name} data says day {num}")
        page = template.replace("%%DATA%%", data, 1).replace("%%DAY%%", str(num))
        if "%%DATA%%" in page or "%%DAY%%" in page:
            raise SystemExit(f"unreplaced token in {path.name}")
        path.write_text(page, encoding="utf-8")
        again, num2 = extract_data(page)
        if again != data or num2 != num:
            raise SystemExit(f"data changed while rebuilding {path.name}")
        written.append((num, path.stat().st_size))
        print(f"rebuilt day{num}.html")
    refresh_index(written)
    print(f"rebuilt {len(written)} days")


def refresh_index(written):
    index_path = ROOT / "index.html"
    html = index_path.read_text(encoding="utf-8")
    start = "<!-- DAY_LINKS_START -->"
    end = "<!-- DAY_LINKS_END -->"
    if start not in html or end not in html:
        raise SystemExit("index.html is missing DAY_LINKS markers")
    links = []
    for num, size in sorted(written, key=lambda item: item[0], reverse=True):
        kb = size // 1024
        links.append(
            f'<a class="d" href="day{num}.html"><b>第 {num} 天</b>'
            f"<span>六级词汇 · 第{num}天</span><i>{kb} KB · 可离线</i></a>"
        )
    block = start + "\n" + "\n".join(links) + "\n" + end
    html = html[: html.index(start)] + block + html[html.index(end) + len(end) :]
    index_path.write_text(html, encoding="utf-8")
    print("refreshed index.html")


if __name__ == "__main__":
    main()
