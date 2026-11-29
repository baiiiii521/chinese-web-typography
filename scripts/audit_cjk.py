#!/usr/bin/env python3
"""audit_cjk.py — lint/fix CJK typography in HTML, Markdown and plain text.

Rules (all conservative, copy-editing only):
  space       missing space between CJK and Latin letters (and digits where not a measure word)
  punct       half-width punctuation touching CJK  ( , ; : ! ? ( ) )
  space-punct space immediately before full-width punctuation
  repeat      run of identical punctuation marks (！！  。。)
  width       full-width Latin letters / digits (ＡＢＣ１２３)
  ellipsis    three ASCII dots inside CJK text

Usage:
  python3 audit_cjk.py FILE_OR_DIR [...] [--fix] [--json] [--level strict|relaxed]
                                [--include .html,.md,.txt] [--exclude PATTERN]
Exit code: 0 clean, 1 issues found (suppressed by --no-fail), 2 bad usage.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

CJK = r"\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff"
CJK_RE = re.compile(f"[{CJK}]")

# Lexicalised CJK+Latin compounds: official/common form has no space.
DEFAULT_ALLOW = [
    "A股", "B股", "B超", "T恤", "U盘", "X光", "X光片", "C位", "K歌", "O型", "AB型",
    "pH值", "卡拉OK", "维生素C", "维生素D", "3D打印", "4K", "5G", "8K", "VR眼镜",
    "APP", "PPT", "PDF", "Word文档",
]

# Measure words / date parts that conventionally hug the preceding number.
MEASURE = (
    "年|月|日|号|岁|个|次|人|天|周|点|分|秒|层|楼|路|届|期|章|节|页|条|款|项|名|位|"
    "家|台|件|张|本|部|集|季|代|成|折|元|块|万|亿|倍|米|公里|公斤|克|升|毫升|度"
)
MEASURE_CHARS = set(MEASURE.replace("|", ""))
QUANTIFIER_PREFIX = set("第共约近超达逾计")
UNIT2 = {"小时", "分钟", "公里", "公斤", "毫升", "厘米", "毫米", "英寸", "英尺", "美元", "欧元"}


def numeral_unit_follows(text: str, pos: int) -> bool:
    """True if the numeral at pos is immediately followed by a unit/measure word.

    Such tokens (2026年, 5000元, 7x24小时) are treated as inseparable: the linter
    leaves both sides alone instead of producing a half-spaced "在 2026年".
    """
    m = re.match(r"\d[\d,]*(?:\.\d+)?(?:[x×]\d+)*", text[pos:])
    if not m:
        return False
    end = pos + m.end()
    if end >= len(text):
        return False
    if text[end] in "%°℃‰" or text[end] in MEASURE_CHARS:
        return True
    return text[end:end + 2] in UNIT2

PUNCT_MAP = {
    ",": "，", ";": "；", ":": "：", "!": "！", "?": "？",
    "(": "（", ")": "）",
}

MASK_TAGS = re.compile(r"<(script|style|pre|code|textarea|kbd|samp)\b[^>]*>.*?</\1\s*>", re.I | re.S)
ANY_TAG = re.compile(r"<[^>]*>")
MD_FENCE = re.compile(r"^(```|~~~).*?^\1[^\n]*$", re.M | re.S)
MD_INLINE_CODE = re.compile(r"`[^`\n]*`")
MD_LINK_URL = re.compile(r"\]\([^)\n]*\)")


@dataclass
class Issue:
    path: str
    line: int
    col: int
    rule: str
    message: str
    context: str


MASK_CHAR = "\u200b"  # zero-width space: keeps offsets, never matches [ \t] or CJK


def mask_span(chars: list[str], start: int, end: int) -> None:
    for i in range(start, end):
        if chars[i] != "\n":
            chars[i] = MASK_CHAR


def masked_view(text: str, kind: str) -> str:
    """Return text of identical length where non-prose regions are blanked."""
    chars = list(text)
    if kind == "html":
        for m in MASK_TAGS.finditer(text):
            mask_span(chars, m.start(), m.end())
        masked = "".join(chars)
        for m in ANY_TAG.finditer(masked):
            mask_span(chars, m.start(), m.end())
    elif kind == "md":
        # frontmatter
        if text.startswith("---"):
            end = text.find("\n---", 3)
            if end != -1:
                mask_span(chars, 0, end + 4)
        base = "".join(chars)
        for m in MD_FENCE.finditer(base):
            mask_span(chars, m.start(), m.end())
        masked = "".join(chars)
        for m in MD_INLINE_CODE.finditer(masked):
            mask_span(chars, m.start(), m.end())
        masked = "".join(chars)
        for m in MD_LINK_URL.finditer(masked):
            mask_span(chars, m.start(), m.end())
    return "".join(chars)


def kind_of(path: Path) -> str | None:
    s = path.suffix.lower()
    if s in {".html", ".htm", ".xhtml", ".vue", ".svelte"}:
        return "html"
    if s in {".md", ".markdown", ".mdx"}:
        return "md"
    if s in {".txt", ".text"}:
        return "txt"
    return None


def iter_lines(text: str):
    for i, line in enumerate(text.splitlines(), 1):
        yield i, line


def make_issues(path: str, line_no: int, masked_line: str, original: str,
                allow: list[str], level: str, english_ctx: bool = False) -> list[tuple[Issue, tuple[int, int, str]]]:
    """Return (issue, (start, end, replacement)) triples. replacement '' means delete."""
    out: list[tuple[Issue, tuple[int, int, str]]] = []

    def add(start: int, end: int, rule: str, message: str, repl: str) -> None:
        ctx = original[max(0, start - 12): min(len(original), end + 12)].strip()
        out.append((Issue(path, line_no, start + 1, rule, message, ctx), (start, end, repl)))

    # ---- space: CJK <-> Latin letters -------------------------------------
    for m in re.finditer(f"(?<=[{CJK}])(?=[A-Za-z])|(?<=[A-Za-z])(?=[{CJK}])", masked_line):
        pos = m.start()
        window = original[max(0, pos - 8): pos + 8]
        if any(tok in window for tok in allow):
            continue
        add(pos, pos, "space", "中英文之间缺少空格", " ")

    # ---- space: CJK <-> digits, skipping measure words ---------------------
    if level == "strict":
        for m in re.finditer(f"(?<=[{CJK}])(?=[0-9])", masked_line):
            pos = m.start()
            prev = original[pos - 1] if pos > 0 else ""
            if prev in QUANTIFIER_PREFIX:
                continue
            if prev in MEASURE_CHARS and pos >= 2 and original[pos - 2].isdigit():
                continue  # 11月29日
            if numeral_unit_follows(original, pos):
                continue  # 2026年 / 5000元: leave the whole token alone
            if any(tok in original[max(0, pos - 8): pos + 8] for tok in allow):
                continue
            add(pos, pos, "space", "中文与数字之间缺少空格", " ")
        for m in re.finditer(f"(?<=[0-9])(?=[{CJK}])", masked_line):
            pos = m.start()
            if pos < len(original) and (original[pos] in MEASURE_CHARS
                                        or original[pos:pos + 2] in UNIT2):
                continue  # 5000元 / 2026年 / 24小时
            if any(tok in original[max(0, pos - 8): pos + 8] for tok in allow):
                continue
            add(pos, pos, "space", "数字与中文之间缺少空格", " ")

    # ---- punct: half-width punctuation touching CJK ------------------------
    lctx = CJK + "，。；：！？、）】」』》"
    rctx = CJK + "，。；：！？、（【「『《"
    for m in re.finditer(rf"(?<=[{lctx}])([,;:!?()])|([,;:!?()])(?=[{rctx}])", masked_line):
        if english_ctx:
            continue  # `(中文文案)` and `中文, English` are correct in an English sentence
        ch = m.group(1) or m.group(2)
        pos = m.start(1) if m.group(1) else m.start(2)
        if ch in "()":
            add(pos, pos + 1, "punct", "中文语境应使用全角括号", PUNCT_MAP[ch])
            continue
        # never touch decimals / times / ratios
        prev_c = original[pos - 1] if pos > 0 else ""
        next_c = original[pos + 1] if pos + 1 < len(original) else ""
        if ch == ":" and prev_c.isdigit() and next_c.isdigit():
            continue
        add(pos, pos + 1, "punct", f"中文语境应使用全角「{PUNCT_MAP[ch]}」", PUNCT_MAP[ch])

    # ---- space immediately before full-width punctuation ------------------
    if not english_ctx:
        for m in re.finditer(rf"[ \t]+(?=[，。；：！？、）】」』》])", masked_line):
            add(m.start(), m.end(), "space-punct", "全角标点前不应有空格", "")

    # ---- repeated identical punctuation -----------------------------------
    for m in re.finditer(r"([！？。，、；：])\1+", masked_line):
        add(m.start() + 1, m.end(), "repeat", "标点符号不应重复", "")

    # ---- full-width alphanumerics ----------------------------------------
    width_map = {chr(0xFF10 + i): str(i) for i in range(10)}
    width_map.update({chr(0xFF21 + i): chr(ord("A") + i) for i in range(26)})
    width_map.update({chr(0xFF41 + i): chr(ord("a") + i) for i in range(26)})
    for m in re.finditer(r"[０-９Ａ-Ｚａ-ｚ]+", masked_line):
        add(m.start(), m.end(), "width", "全角字母/数字应改为半角",
            "".join(width_map[c] for c in m.group(0)))

    # ---- ASCII ellipsis in CJK text --------------------------------------
    for m in re.finditer(r"\.{3,}", masked_line):
        before = original[max(0, m.start() - 1): m.start()]
        after = original[m.end(): m.end() + 1]
        if (before and CJK_RE.match(before)) or (after and CJK_RE.match(after)):
            add(m.start(), m.end(), "ellipsis", "中文省略号应使用「……」", "……")

    return out


DISABLE_BLOCK = re.compile(r"cjk-lint-disable(?!-line|-next-line)")
ENABLE_BLOCK = re.compile(r"cjk-lint-enable")
DISABLE_LINE = re.compile(r"cjk-lint-disable-line")
DISABLE_NEXT = re.compile(r"cjk-lint-disable-next-line")


def disabled_lines(lines: list[str]) -> set[int]:
    """1-based line numbers excluded by `cjk-lint-disable` markers."""
    out: set[int] = set()
    off = False
    nxt = False
    for i, line in enumerate(lines, 1):
        if nxt:
            out.add(i)
            nxt = False
        if DISABLE_LINE.search(line):
            out.add(i)
            continue
        if DISABLE_NEXT.search(line):
            nxt = True
            continue
        if DISABLE_BLOCK.search(line):
            off = True
            out.add(i)
            continue
        if ENABLE_BLOCK.search(line):
            off = False
            out.add(i)
            continue
        if off:
            out.add(i)
    return out


def audit_file(path: Path, allow: list[str], level: str) -> tuple[list[Issue], list[tuple[int, int, int, str]]]:
    kind = kind_of(path)
    if kind is None:
        return [], []
    text = path.read_text(encoding="utf-8", errors="replace")
    masked = masked_view(text, kind)
    issues: list[Issue] = []
    edits: list[tuple[int, int, int, str]] = []  # line, start, end, repl
    lines = text.splitlines()
    skip = disabled_lines(lines)
    for line_no, (line, mline) in enumerate(zip(lines, masked.splitlines()), 1):
        if line_no in skip:
            continue
        latin = len(re.findall(r"[A-Za-z]", mline))
        cjk = len(CJK_RE.findall(mline))
        english_ctx = latin > cjk * 2 and latin > 10
        for issue, (s, e, repl) in make_issues(str(path), line_no, mline, line, allow,
                                               level, english_ctx):
            issues.append(issue)
            if repl or e > s:
                edits.append((line_no, s, e, repl))
    return issues, edits


def apply_edits(path: Path, edits: list[tuple[int, int, int, str]]) -> None:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
    by_line: dict[int, list[tuple[int, int, str]]] = {}
    for line_no, s, e, repl in edits:
        by_line.setdefault(line_no, []).append((s, e, repl))
    for line_no, items in by_line.items():
        idx = line_no - 1
        if idx >= len(lines):
            continue
        line = lines[idx]
        for s, e, repl in sorted(items, key=lambda x: x[0], reverse=True):
            line = line[:s] + repl + line[e:]
        lines[idx] = line
    path.write_text("".join(lines), encoding="utf-8")


def collect(targets: list[str], includes: set[str], excludes: list[str]) -> list[Path]:
    files: list[Path] = []
    for t in targets:
        p = Path(t).expanduser()
        if p.is_file():
            files.append(p)
            continue
        if not p.is_dir():
            print(f"skip: {t} (not found)", file=sys.stderr)
            continue
        for root, dirs, names in os.walk(p):
            dirs[:] = [d for d in dirs if d not in {".git", "node_modules", "dist", "build", ".venv", "venv"}]
            for n in names:
                f = Path(root) / n
                if f.suffix.lower() not in includes:
                    continue
                if any(re.search(x, str(f)) for x in excludes):
                    continue
                files.append(f)
    return sorted(set(files))


def main() -> int:
    ap = argparse.ArgumentParser(description="CJK typography linter / fixer")
    ap.add_argument("targets", nargs="+")
    ap.add_argument("--fix", action="store_true", help="rewrite files with safe fixes")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--level", choices=["relaxed", "strict"], default="relaxed",
                    help="relaxed = CJK<->Latin only; strict = also CJK<->digits")
    ap.add_argument("--include", default=".html,.htm,.md,.markdown,.mdx,.txt,.vue,.svelte")
    ap.add_argument("--exclude", action="append", default=[])
    ap.add_argument("--allow", action="append", default=[], help="extra fused terms, e.g. 微信App")
    ap.add_argument("--no-fail", action="store_true", help="always exit 0")
    args = ap.parse_args()

    includes = {s if s.startswith(".") else "." + s for s in args.include.split(",")}
    allow = DEFAULT_ALLOW + args.allow
    files = collect(args.targets, includes, args.exclude)
    if not files:
        print("no matching files", file=sys.stderr)
        return 2

    all_issues: list[Issue] = []
    fixed_files = 0
    for f in files:
        issues, edits = audit_file(f, allow, args.level)
        if args.fix:
            passes = 0
            while edits and passes < 3:
                apply_edits(f, edits)
                passes += 1
                issues, edits = audit_file(f, allow, args.level)
            if passes:
                fixed_files += 1
            all_issues.extend(issues)  # leftovers that need a human
        else:
            all_issues.extend(issues)

    if args.json:
        print(json.dumps({"files": len(files), "issues": [asdict(i) for i in all_issues],
                          "fixed_files": fixed_files}, ensure_ascii=False, indent=2))
    else:
        current = None
        for i in all_issues:
            if i.path != current:
                current = i.path
                print(f"\n{i.path}")
            print(f"  {i.line}:{i.col}  {i.rule:<11} {i.message}   …{i.context}…")
        counts: dict[str, int] = {}
        for i in all_issues:
            counts[i.rule] = counts.get(i.rule, 0) + 1
        summary = ", ".join(f"{k} {v}" for k, v in sorted(counts.items(), key=lambda x: -x[1])) or "clean"
        verb = f"fixed {fixed_files} file(s); " if args.fix else ""
        print(f"\n{verb}{len(files)} file(s), {len(all_issues)} issue(s): {summary}")

    if all_issues and not args.no_fail and not args.fix:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
