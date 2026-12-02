"""Validate extensionless Wiki routes, source links, index coverage and example APIs."""

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlsplit


LINK = re.compile(r"!?\[[^\]\n]*\]\(<?([^\s)>]+)>?(?:\s+\"[^\"]*\")?\)")
FENCE = re.compile(r"^```[^\n]*\n.*?^```\s*$", re.MULTILINE | re.DOTALL)
CSHARP = re.compile(r"^```csharp\s*\n(.*?)^```\s*$", re.MULTILINE | re.DOTALL)
RETIRED = re.compile(
    r"\b(?:RegisterCommandUndo|IAsyncCliCommand|ICliCommandStatus|ICliUndoSource|"
    r"CliUndoAction|CliCommandUndo)\b|override\s+void\s+Undo\s*\("
)
SOURCE_PREFIX = "/PXY2333/pmr_-framework/blob/master/"
WIKI_PREFIX = "/PXY2333/pmr_-framework.wiki/raw/master/"


def anchors(content):
    result = set(re.findall(r'<a\s+(?:id|name)=[\"\']([^\"\']+)', content))
    seen = {}
    for match in re.finditer(r"^#{1,6}\s+(.+?)\s*#*\s*$", FENCE.sub("", content), re.MULTILINE):
        title = re.sub(r"!?\[([^]]*)\]\([^)]*\)", r"\1", match.group(1))
        title = re.sub(r"<[^>]*>", "", title).replace("`", "").lower()
        slug = "".join(c for c in title if c.isalnum() or c in " _-").replace(" ", "-")
        number = seen.get(slug, 0)
        seen[slug] = number + 1
        result.add(slug if number == 0 else f"{slug}-{number}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wiki-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--framework-root", type=Path)
    args = parser.parse_args()
    root = args.wiki_root.resolve()
    framework = args.framework_root.resolve() if args.framework_root else None
    if framework and not (framework / "PMRFramework.asmdef").is_file():
        parser.error("--framework-root must contain PMRFramework.asmdef")
    pages = {p.resolve(): p.read_text(encoding="utf-8-sig") for p in root.rglob("*.md") if ".git" not in p.parts}
    errors = []
    links = 0
    source_links = 0
    indexed = set()
    inbound = {p: set() for p in pages}
    for page, content in pages.items():
        relative = page.relative_to(root).as_posix()
        for block in CSHARP.finditer(content):
            for old in RETIRED.finditer(block.group(1)):
                line = content[:block.start(1) + old.start()].count("\n") + 1
                errors.append(f"{relative}:{line}: retired example API: {old.group()}")
        for match in LINK.finditer(FENCE.sub("", content)):
            links += 1
            target = urlsplit(match.group(1))
            destination = None
            local_anchor = False
            if target.scheme in {"https", "http"}:
                if target.netloc == "gitee.com" and target.path.startswith(SOURCE_PREFIX) and framework:
                    destination = framework / unquote(target.path[len(SOURCE_PREFIX):])
                    source_links += 1
                elif target.netloc == "gitee.com" and target.path.startswith(WIKI_PREFIX):
                    destination = root / unquote(target.path[len(WIKI_PREFIX):])
            elif not target.scheme and not target.netloc:
                destination = page.parent / unquote(target.path) if target.path else page
                local_anchor = True
                if target.path.endswith(".md"):
                    errors.append(f"{relative}: use an extensionless Wiki route: {match.group(1)}")
                # Gitee Wiki routes omit .md; local files retain their extension.
                if target.path and not destination.is_file():
                    wiki_page = destination.with_name(destination.name + ".md")
                    if wiki_page.is_file():
                        destination = wiki_page
            if destination is None:
                continue
            destination = destination.resolve()
            if not destination.exists():
                errors.append(f"{relative}: missing link target: {match.group(1)}")
                continue
            if destination in pages:
                inbound[destination].add(page)
                if page.name == "文档索引.md":
                    indexed.add(destination)
                if local_anchor and target.fragment and unquote(target.fragment) not in anchors(pages[destination]):
                    errors.append(f"{relative}: missing anchor: {match.group(1)}")
        if len(re.findall(r"^```", content, re.MULTILINE)) % 2:
            errors.append(f"{relative}: unclosed code fence")
    for page in pages:
        if page.name not in {"Home.md", "PMR框架wiki.md", "文档索引.md"}:
            if page not in indexed:
                errors.append(f"文档索引.md: unindexed page: {page.relative_to(root).as_posix()}")
            if not inbound[page]:
                errors.append(f"orphan page: {page.relative_to(root).as_posix()}")
    svg_count = 0
    for svg in root.rglob("*.svg"):
        if ".git" in svg.parts:
            continue
        svg_count += 1
        try:
            tree = ET.parse(svg)
            if tree.getroot().tag != "{http://www.w3.org/2000/svg}svg":
                errors.append(f"{svg.relative_to(root)}: root element is not SVG")
        except ET.ParseError as error:
            errors.append(f"{svg.relative_to(root)}: invalid SVG XML: {error}")
    diagrams = root / "07-框架架构图"
    sources = {p.stem for p in (diagrams / "图源").glob("*.puml")}
    generated = {p.stem for p in (diagrams / "图片").glob("*.svg")}
    for stem in sources - generated:
        errors.append(f"PlantUML source has no generated SVG: {stem}")
    for svg in (diagrams / "图片").rglob("*.svg"):
        if svg.stem not in sources:
            errors.append(f"architecture SVG has no PlantUML source: {svg.relative_to(root)}")
        if "<!--SRC=[" not in svg.read_text(encoding="utf-8"):
            errors.append(f"architecture SVG has no PlantUML generation metadata: {svg.relative_to(root)}")
    for obsolete in diagrams.rglob("*.mmd"):
        errors.append(f"unsupported architecture source: {obsolete.relative_to(root)}")
    if errors:
        print("\n".join(errors))
        print(f"FAILED: {len(errors)} issue(s)")
        return 1
    print(f"PASS: {len(pages)} pages, {links} links, {source_links} source links, {svg_count} SVGs, {len(sources)} PlantUML sources; index and example APIs valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
