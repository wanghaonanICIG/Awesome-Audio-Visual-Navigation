"""Check this repository's paper lists, citations and local links offline."""

import csv
import json
import re
import subprocess
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def pandoc(path, source, target):
    return subprocess.check_output(
        ["pandoc", "--fail-if-warnings", "--mathml", "--no-highlight",
         "-f", source, "-t", target, path],
        cwd=ROOT, encoding="utf-8",
    )


def unique(values, label):
    counts = Counter(values)
    for value, count in counts.items():
        if count > 1:
            raise ValueError(f"{label} 重复 {count} 次：{value}")


def same_author(author, full_name):
    # Pandoc stores family name particles such as "van der" separately.
    fields = ("given", "dropping-particle", "non-dropping-particle", "family", "suffix")
    parts = " ".join(author.get(k, "") for k in fields).split()
    words = full_name.split()
    # A bibliography may abbreviate given names, e.g. S. B. for Sean B.
    return len(parts) == len(words) and all(
        a == b or a == b[0] + "." for a, b in zip(parts, words)
    )


def check_bib(rows):
    entries = json.loads(pandoc("references.bib", "biblatex", "csljson"))
    unique((entry["id"] for entry in entries), "BibTeX key")
    unique((entry["DOI"].casefold() for entry in entries if entry.get("DOI")), "DOI")
    bib = {entry["id"]: entry for entry in entries}
    keys = {row["key"] for row in rows}
    if keys != bib.keys():
        raise ValueError(f"CSV 和 BibTeX 的 key 不一致：{sorted(keys ^ bib.keys())}")

    for row in rows:
        key = row["key"]
        entry = bib[key]
        # Some proceedings name the conference year but appear a year later.
        venue = entry.get("container-title", "arXiv").casefold()
        year = str(entry["issued"]["date-parts"][0][0])
        expected = row["venue"].casefold()
        valid = {
            (expected, row["year"]),
            (f"{expected} {row['year']}", str(int(row["year"]) + 1)),
        }
        if (venue, year) not in valid:
            raise ValueError(f"{key}：请核对会议年份和出版年份")
        if not entry.get("author") or not same_author(entry["author"][0], row["first_author"]):
            raise ValueError(f"{key}：BibTeX 与 CSV 的第一作者不一致")
        if entry["URL"] != row["paper_url"]:
            raise ValueError(f"{key}：BibTeX 与 CSV 的论文链接不一致")
        if entry["title"].replace("^2", "²") != row["title"]:
            raise ValueError(f"{key}：BibTeX 与 CSV 的标题不一致")


def check_lists(rows, readme, related):
    counts = Counter(row["section"] for row in rows)
    projects = sum(bool(row["project_url"]) for row in rows)
    totals = [
        f"badge/papers-{len(rows)}-", f"[{counts['支撑']} 篇支撑研究]",
        f"共 **{len(rows)} 篇**，其中 {counts['主线']} 篇主线、"
        f"{counts['综述']} 篇综述、{counts['支撑']} 篇支撑研究。",
        f"。{projects} 篇附有",
    ]
    for text in totals:
        if text not in readme:
            raise ValueError(f"README.md 应包含 {text!r}")
    if f"这里收录 {counts['支撑']} 篇" not in related:
        raise ValueError("请同步 docs/related.md 的篇数")

    sections = {
        "主线": readme.split("## Papers\n")[1].split("## Projects\n")[0],
        "综述": readme.split("## Surveys\n")[1].split("## Papers\n")[0],
        "支撑": related,
    }
    for name, text in sections.items():
        if len(re.findall(r"^- \*\*.*<br>$", text, re.M)) != counts[name]:
            raise ValueError(f"{name}：Markdown 与 CSV 条目数不同")
    for row in rows:
        section = row["section"]
        text = sections[section]
        line = "- **{venue} {year}** · [{title}]({paper_url}) · {first_author}".format(**row)
        if section == "主线":
            text = text.partition(f"### {row['year']}\n")[2].split("\n### ")[0]
            line += f" · `{row['topic']}`"
        elif section == "支撑":
            text = text.partition(f"## {row['topic']}\n")[2].split("\n## ")[0]
        if row["project_url"]:
            line += f" · [项目]({row['project_url']})"
        if line + "<br>\n  " + row["summary_zh"] + "\n" not in text + "\n":
            raise ValueError(f"{row['key']}：请核对{section}列表中的位置、题录、项目和摘要")


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.links = []
        self.feed(pandoc(path, "gfm", "html5"))
        self.close()

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name == "id":
                self.ids.add(value)
            if name in ("href", "src"):
                self.links.append(value)


def check_links():
    paths = [ROOT / "README.md", *sorted((ROOT / "docs").rglob("*.md"))]
    pages = {path: Page(path) for path in paths}
    count = 0
    for path, page in pages.items():
        for link in page.links:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            target = (path.parent / unquote(url.path)).resolve() if url.path else path
            if not target.is_file():
                raise ValueError(f"{path.name}：找不到 {link}")
            if url.fragment and (
                target not in pages or unquote(url.fragment) not in pages[target].ids
            ):
                raise ValueError(f"{path.name}：找不到锚点 {link}")
            count += 1
    return count


def main():
    with (ROOT / "papers.csv").open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        fields = "key section topic year venue title first_author paper_url project_url summary_zh"
        if reader.fieldnames != fields.split():
            raise ValueError("请核对 papers.csv 表头")
        rows = list(reader)
    for i, row in enumerate(rows, 2):
        if None in row or any(
            v is None or (k != "project_url" and not v.strip()) for k, v in row.items()
        ):
            raise ValueError(f"papers.csv 第 {i} 行缺少必填字段或多出列")
        for field in ("paper_url", "project_url"):
            if row[field]:
                url = urlsplit(row[field])
                if url.scheme not in ("http", "https") or not url.hostname:
                    raise ValueError(f"{row['key']}：{field} 需要完整的网页地址")
    for field in ("key", "title", "paper_url"):
        unique((row[field].casefold() for row in rows), field)
    check_bib(rows)
    check_lists(
        rows,
        (ROOT / "README.md").read_text(encoding="utf-8"),
        (ROOT / "docs/related.md").read_text(encoding="utf-8"),
    )
    print(f"检查通过，共 {len(rows)} 篇论文，{check_links()} 个本地链接及锚点。")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, csv.Error, KeyError, IndexError, subprocess.CalledProcessError) as exc:
        sys.exit(f"检查失败：{exc}")
