#!/usr/bin/env python3
"""Self-test for audit_cjk.py. Run: python3 scripts/test_audit_cjk.py"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import audit_cjk as A  # noqa: E402

ALLOW = A.DEFAULT_ALLOW


def run(text: str, name: str = "t.md", level: str = "relaxed") -> list[A.Issue]:
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / name
        p.write_text(text, encoding="utf-8")
        issues, _ = A.audit_file(p, ALLOW, level)
        return issues


def fix(text: str, name: str = "t.md", level: str = "relaxed") -> str:
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / name
        p.write_text(text, encoding="utf-8")
        for _ in range(3):
            issues, edits = A.audit_file(p, ALLOW, level)
            if not edits:
                break
            A.apply_edits(p, edits)
        return p.read_text(encoding="utf-8")


class TestRules(unittest.TestCase):
    def test_missing_space_is_reported_and_fixed(self):
        self.assertEqual(len(run("在iPhone上")), 2)
        self.assertEqual(fix("在iPhone上"), "在 iPhone 上")

    def test_lexicalised_compounds_are_left_alone(self):
        for s in ("A股", "T恤", "U盘", "X光", "卡拉OK", "维生素C", "3D打印"):
            self.assertEqual(run(f"我买了{s}"), [], s)

    def test_numeral_unit_is_inseparable_in_strict(self):
        self.assertEqual(run("在2026年，售价5000元，等7x24小时", level="strict"), [])
        self.assertEqual(fix("在2026年，售价5000元", level="strict"), "在2026年，售价5000元")

    def test_strict_spaces_bare_numbers(self):
        self.assertIn("版本 18 发布", fix("版本18发布", level="strict"))

    def test_halfwidth_punctuation_becomes_fullwidth(self):
        out = fix("中文(English)混排,真的吗!!")
        self.assertEqual(out, "中文（English）混排，真的吗！")

    def test_decimal_time_and_version_untouched(self):
        out = fix("时间是10:30，版本v1.2.3")
        self.assertEqual(out, "时间是10:30，版本 v1.2.3")

    def test_english_sentence_with_chinese_term(self):
        self.assertEqual(run("The term 中文排版 (Chinese typography) is used, fine."), [])

    def test_fullwidth_alnum_and_ellipsis(self):
        out = fix("全角ＡＢＣ和省略...")
        self.assertEqual(out, "全角 ABC 和省略……")

    def test_code_is_masked(self):
        html = '<p>中文English混排</p><code>中文English混排</code><pre>中文English混排</pre>'
        self.assertEqual(len(run(html, "t.html")), 2)

    def test_markdown_code_fence_is_masked(self):
        md = "正常中文English混排\n\n```\n中文English混排\n```\n"
        self.assertEqual(len(run(md)), 2)

    def test_disable_markers(self):
        md = "<!-- cjk-lint-disable -->\n错误的iPhone手机\n<!-- cjk-lint-enable -->\n错误的iPhone手机"
        self.assertEqual(len(run(md)), 2)

    def test_disable_line(self):
        md = "错误的iPhone手机 <!-- cjk-lint-disable-line -->\n错误的iPhone手机"
        self.assertEqual(len(run(md)), 2)

    def test_fix_is_idempotent(self):
        src = "在LeanCloud上,数据围绕AVObject进行！！售价5000元ＡＢＣ..."
        once = fix(src)
        self.assertEqual(fix(once), once)
        self.assertEqual(run(once), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
