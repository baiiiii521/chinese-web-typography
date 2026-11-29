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
        issues, _, _ = A.audit_file(p, ALLOW, level)
        return issues


def fix(text: str, name: str = "t.md", level: str = "relaxed") -> str:
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / name
        p.write_text(text, encoding="utf-8")
        for _ in range(3):
            issues, edits, _ = A.audit_file(p, ALLOW, level)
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

    def test_fix_preserves_crlf_and_bom(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "t.html"
            p.write_bytes("\ufeff中文English混排\r\n第二行Test\r\n".encode("utf-8"))
            for _ in range(3):
                _, edits, _ = A.audit_file(p, ALLOW, "relaxed")
                if not edits:
                    break
                A.apply_edits(p, edits)
            raw = p.read_bytes()
            self.assertTrue(raw.startswith(b"\xef\xbb\xbf"), "BOM dropped")
            self.assertIn(b"\r\n", raw, "CRLF rewritten")
            self.assertNotIn(b"\n", raw.replace(b"\r\n", b""), "mixed line endings")

    def test_non_utf8_file_is_skipped_not_rewritten(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "gbk.txt"
            original = "中文English".encode("gbk")
            p.write_bytes(original)
            issues, edits, readable = A.audit_file(p, ALLOW, "relaxed")
            self.assertFalse(readable)
            self.assertEqual(edits, [])
            self.assertEqual(p.read_bytes(), original, "non-UTF-8 file was rewritten")

    def test_indented_fence_is_masked(self):
        md = "1. 步骤\n   ```bash\n   echo 中文abc\n   ```\n"
        self.assertEqual(run(md), [])

    def test_bracket_pair_converted_both_sides(self):
        self.assertEqual(fix("中文(English)混排"), "中文（English）混排")
        self.assertEqual(fix("(English)中文"), "（English）中文")

    def test_punct_run_collapses_in_one_pass(self):
        self.assertEqual(fix("测试!!!!"), "测试！")

    def test_allowlist_does_not_swallow_neighbour(self):
        issues = run("买了PDF阅读器和iPad")
        self.assertTrue(any(i.col == 10 for i in issues), "和|iPad boundary was skipped")

    def test_url_does_not_make_line_english(self):
        self.assertEqual(fix("请访问 https://example.com/a/b 了解详情,谢谢"),
                         "请访问 https://example.com/a/b 了解详情，谢谢")

    def test_markdown_html_tag_is_masked(self):
        self.assertEqual(run('<span title="中文,说明">内容</span>'), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
