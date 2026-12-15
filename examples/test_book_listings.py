#!/usr/bin/env python3
"""
AsciiDoc Book Code, Manuscript & HTML Lint Verifier for Computer Vision (CMU 16-385).

Usage:
  python3 examples/test_book_listings.py                        # AST syntax + manuscript lint
  python3 examples/test_book_listings.py --lint-html index.html # Verify built HTML & manuscript
  python3 examples/test_book_listings.py --run                  # Execute pure NumPy listings
"""

from __future__ import annotations

import argparse
import ast
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX_ADOC = ROOT / "index.adoc"

PYTHON_BLOCK_RE = re.compile(
    r"\[source,\s*python[^\]]*\]\s*\n----\n(.*?)\n----",
    re.DOTALL,
)


def get_ordered_adoc_files() -> list[Path]:
    if INDEX_ADOC.exists():
        text = INDEX_ADOC.read_text(encoding="utf-8")
        includes = re.findall(r"^include::([^\[]+)\[\]", text, flags=re.M)
        files = [ROOT / inc for inc in includes if (ROOT / inc).exists()]
        if files:
            return files
    return sorted(p for p in ROOT.glob("*.adoc") if p.name != "index.adoc")


def extract_listings() -> list[tuple[str, int, str]]:
    listings: list[tuple[str, int, str]] = []
    for path in get_ordered_adoc_files():
        text = path.read_text(encoding="utf-8")
        for idx, m in enumerate(PYTHON_BLOCK_RE.finditer(text), start=1):
            listings.append((path.name, idx, m.group(1)))
    return listings


def lint_manuscript() -> list[str]:
    """Check AsciiDoc source files for structural, encoding, and LaTeX regressions."""
    errors: list[str] = []
    files = get_ordered_adoc_files()
    if INDEX_ADOC.exists():
        files = [INDEX_ADOC] + files

    for path in files:
        raw_bytes = path.read_bytes()
        # 1. Zero NUL bytes
        if b"\x00" in raw_bytes:
            errors.append(f"{path.name}: Contains NUL (\\x00) byte(s)")

        text = raw_bytes.decode("utf-8")
        lines = text.splitlines()

        # 2. Stray LaTeX table spec llX@{}
        if "llX@{}" in text:
            errors.append(f"{path.name}: Contains stray LaTeX table spec 'llX@{{}}'")

        # 3. Balanced |=== table delimiters (outside fenced code/pass/literal blocks)
        in_fence = False
        fence_delim = ""
        in_sidebar = False
        in_stem = False
        pending_stem = False
        table_delim_count = 0
        prev_list_level = 0

        for lineno, line in enumerate(lines, start=1):
            stripped = line.strip()

            # Track fenced blocks: ----, ++++, ....
            if stripped in ("----", "++++", "...."):
                if not in_fence:
                    in_fence = True
                    fence_delim = stripped
                    if stripped == "++++" and pending_stem:
                        in_stem = True
                    pending_stem = False
                elif stripped == fence_delim:
                    in_fence = False
                    fence_delim = ""
                    in_stem = False
                continue

            if in_fence:
                # Check raw \begin{equation} inside non-stem pass/code blocks?
                # Inside [stem]\n++++, \begin{equation} is allowed; outside it is flagged below.
                continue

            # Track [stem] / [latexmath] attribute right before ++++
            if re.match(r"^\[(stem|latexmath)\b", stripped):
                pending_stem = True
            elif stripped != "":
                pending_stem = False

            # Track sidebar blocks (****)
            if stripped == "****":
                in_sidebar = not in_sidebar
                continue

            # Track table delimiters
            if stripped == "|===":
                table_delim_count += 1
                continue

            # 4. Stray .[source,python] or .[source,...]
            if re.match(r"^\.\[source,", stripped):
                errors.append(f"{path.name}:{lineno}: Stray leading dot on source attribute: {stripped}")

            # 5. Raw \begin{equation} outside stem block
            if r"\begin{equation}" in line:
                errors.append(f"{path.name}:{lineno}: Raw \\begin{{equation}} outside [stem] block")

            # 6. Raw \[ or \] inside sidebars (outside stem/fenced blocks and valid latexmath:[...] macros)
            if in_sidebar:
                line_no_macros = re.sub(r"latexmath:\[(?:\\\]|[^\]])*\]", "", line)
                if re.search(r"(^|[^\\])\\[\[\]]", line_no_macros):
                    errors.append(f"{path.name}:{lineno}: Raw '\\[' or '\\]' inside sidebar block")

            # 7. Top-level *** list item (without active ** list parent)
            m_list = re.match(r"^(\*{1,4})\s+\S", line)
            if m_list:
                level = len(m_list.group(1))
                if level == 3 and prev_list_level < 2:
                    errors.append(
                        f"{path.name}:{lineno}: Top-level '*** ' list item without parent '** ' list"
                    )
                prev_list_level = level
            elif stripped == "" or re.match(r"^={1,5}\s+", line):
                if re.match(r"^={1,5}\s+", line):
                    prev_list_level = 0
                # Blank line resets list context if next non-blank is not a continuation;
                # to avoid false positives on blank-separated multi-paragraph lists, reset on headings
                # and also catch *** right after a blank line when no ** preceded it.

            # 8. Missing blank line before === / ==== / == headings
            if re.match(r"^={2,5}\s+\S", line) and lineno > 1:
                prev = lines[lineno - 2].strip()
                if prev and not (
                    prev.startswith("[[")
                    or prev.startswith("[")
                    or prev.startswith("//")
                    or prev.startswith(":")
                ):
                    errors.append(
                        f"{path.name}:{lineno}: Missing blank line before heading '{stripped}' (prev: '{prev[:60]}')"
                    )

        if table_delim_count % 2 != 0:
            errors.append(
                f"{path.name}: Unbalanced '|===' table delimiters (count={table_delim_count})"
            )
        if in_sidebar:
            errors.append(f"{path.name}: Unclosed '****' sidebar block")
        if in_fence:
            errors.append(f"{path.name}: Unclosed '{fence_delim}' fenced block")

    return errors


def lint_html(html_path: Path) -> list[str]:
    if not html_path.exists():
        return [f"HTML file not found: {html_path}"]
    raw_bytes = html_path.read_bytes()
    errors: list[str] = []

    if b"\x00" in raw_bytes:
        errors.append(f"{html_path.name}: Contains NUL (\\x00) byte(s)")

    html = raw_bytes.decode("utf-8")

    if "llX@{}" in html:
        errors.append(f"Found stray 'llX@{{}}' in {html_path.name}")

    raw_latexmath = re.findall(r"latexmath:\[", html)
    if raw_latexmath:
        errors.append(f"Found {len(raw_latexmath)} unprocessed 'latexmath:[' tokens in {html_path.name}")

    prose = re.sub(r"<(pre|code|script|style)[^>]*>.*?</\1>", "", html, flags=re.S)
    leaked_backticks = prose.count("`")
    if leaked_backticks:
        errors.append(f"Found {leaked_backticks} leaked backtick(s) in HTML prose")

    unrendered_stem = re.findall(r"\[stem\]", prose)
    if unrendered_stem:
        errors.append(f"Found {len(unrendered_stem)} unrendered '[stem]' token(s) in {html_path.name}")

    for m in re.finditer(r"<p>([^<]*\\begin\{equation\}[^<]*)</p>", html):
        errors.append(f"Raw \\begin{{equation}} leaked in <p>: {m.group(1)[:80]}")
    for m in re.finditer(r"<pre[^>]*>([^<]*\\begin\{equation\}[^<]*)</pre>", html):
        errors.append(f"Raw \\begin{{equation}} leaked in <pre>: {m.group(1)[:80]}")

    for m in re.finditer(r"<p>(.*?)</p>", html, flags=re.S):
        p_text = m.group(1)
        if re.search(r"(?:^|\n)={2,5}\s+\S", p_text):
            snippet = p_text.strip().replace("\n", " ")[:100]
            errors.append(f"Swallowed AsciiDoc heading inside <p>: {snippet}")

    if re.search(r'<div class="title">[^<]*\[source,', html):
        errors.append("Found stray '.[source,...]' rendered as a block title in HTML")

    # Dead internal #anchor links
    defined_ids = set(re.findall(r'\bid="([^"]+)"', html))
    href_anchors = re.findall(r'href="#([^"]+)"', html)
    dead_anchors = sorted({a for a in href_anchors if a not in defined_ids})
    if dead_anchors:
        errors.append(f"Found {len(dead_anchors)} dead #anchor link(s) in {html_path.name}: {dead_anchors[:10]}")

    # Raw LaTeX in TOC
    toc_m = re.search(r'<div id="toc".*?</div>\s*</div>', html, flags=re.S)
    if toc_m:
        raw_toc_tex = re.findall(r"\\[a-zA-Z]+", toc_m.group(0))
        if raw_toc_tex:
            errors.append(f"Found raw LaTeX command(s) in TOC: {raw_toc_tex[:5]}")

    for img_m in re.finditer(r"<img\s+[^>]*>", html):
        tag = img_m.group(0)
        if re.search(r'height="[^0-9"]', tag):
            errors.append(f"Malformed height attribute (unquoted comma in alt?): {tag[:100]}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify AsciiDoc Python code listings, manuscript, and HTML output."
    )
    parser.add_argument("--run", action="store_true", help="Execute extracted Python listings in subprocesses.")
    parser.add_argument("--timeout", type=int, default=60, help="Per-listing execution timeout in seconds.")
    parser.add_argument("--lint-html", type=Path, default=None, help="Lint a built HTML file for markup leaks.")
    args = parser.parse_args()

    listings = extract_listings()
    print(f"Found {len(listings)} Python code listings across AsciiDoc chapters.")

    syntax_errors = 0
    for fname, idx, code in listings:
        try:
            ast.parse(code)
        except SyntaxError as exc:
            print(f"[SYNTAX ERROR] {fname} #{idx}: {exc}")
            syntax_errors += 1

    if syntax_errors:
        print(f"Syntax check FAILED ({syntax_errors} error(s)).")
        return 1
    print(f"Syntax check PASSED ({len(listings)}/{len(listings)}).")

    manuscript_errors = lint_manuscript()
    if manuscript_errors:
        for err in manuscript_errors:
            print(f"[MANUSCRIPT LINT ERROR] {err}")
        return 1
    print("Manuscript lint PASSED.")

    if args.lint_html is not None:
        html_errors = lint_html(args.lint_html)
        if html_errors:
            for err in html_errors:
                print(f"[HTML LINT ERROR] {err}")
            return 1
        print(f"HTML lint PASSED ({args.lint_html}).")

    if args.run:
        passed = 0
        skipped = 0
        failed = 0
        with tempfile.TemporaryDirectory() as tmpdir:
            for fname, idx, code in listings:
                if "import torch" in code or "import cv2" in code:
                    print(f"[SKIP-OPTIONAL] {fname} #{idx}")
                    skipped += 1
                    continue
                script = Path(tmpdir) / f"{fname.replace('.', '_')}_{idx}.py"
                script.write_text(code, encoding="utf-8")
                proc = subprocess.run(
                    [sys.executable, str(script)],
                    capture_output=True,
                    text=True,
                    timeout=args.timeout,
                )
                if proc.returncode != 0:
                    print(f"[RUN FAIL] {fname} #{idx}:\n{proc.stderr.strip()}")
                    failed += 1
                else:
                    passed += 1
        print(f"Execution summary: {passed} passed, {skipped} skipped (optional deps), {failed} failed.")
        if failed:
            return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
