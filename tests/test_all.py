"""python -m unittest discover tests"""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pdanim import data, geant4, script  # noqa: E402
from pdanim.canvas import Canvas, missing_glyphs  # noqa: E402
from pdanim.figures import FIGURES  # noqa: E402
from pdanim.scenes import SCENES, VIDEOS  # noqa: E402


class Script(unittest.TestCase):
    def test_all_scripts_match_scenes(self):
        for v in VIDEOS.values():
            self.assertEqual([p.number for p in v.pages()], list(range(1, len(v.pages()) + 1)))

    def test_every_page_has_a_caption(self):
        """字幕がないのは章の扉 (hpd1_ch0 など) だけ"""
        for v in VIDEOS.values():
            for p in v.pages():
                self.assertTrue(p.lines or "_ch" in p.scene, f"{v.key} {p.number} ページに字幕がありません")

    def bad(self, text, scenes=(("a", 100),)):
        with self.assertRaises(script.ScriptError) as e:
            script.check(script.parse(text), list(scenes))
        return str(e.exception)

    def test_errors_are_reported(self):
        self.assertIn("2 行目", self.bad("# t\n## a 5-end x\n字幕"))
        self.assertIn("ありません", self.bad("## b 0-end x\n字幕"))
        self.assertIn("以上", self.bad("## a 0-200 x\n字幕"))
        self.assertIn("2 行まで", self.bad("## a 0-end x\n1\n2\n3"))

    def test_unknown_value(self):
        with self.assertRaises(script.ScriptError):
            script.fill("{nai}", {"aru": "1"})


class Drawing(unittest.TestCase):
    def test_every_page_draws(self):
        for theme in ("dark", "light"):
            c = Canvas(theme=theme)
            for v in VIDEOS.values():
                for p in v.pages():
                    for f in (p.start, (p.start + p.end) // 2, p.end - 1):
                        v.paint(c, p.scene, f)
        self.assertEqual(missing_glyphs(), set())

    def test_captions_fit(self):
        c = Canvas()
        for v in VIDEOS.values():
            for p in v.pages():
                lines = p.text(SCENES[p.scene].values())
                for s in lines:
                    self.assertLess(c.text_width(s, 27 if len(lines) == 1 else 24), 1250, f"{v.key} {p.number}: {s}")

    def test_figures_loop(self):
        """1 周あとは同じ絵に戻る"""
        for key, F in FIGURES.items():
            a, b, c = (Canvas(F.view) for _ in range(3))
            fig = F()
            fig.export(a, 0)
            fig.export(b, fig.length)
            fig.export(c, fig.still)
            self.assertTrue(np.array_equal(a.rgb(), b.rgb()), key)
            self.assertFalse(np.array_equal(a.rgb(), c.rgb()), f"{key} が動いていません")


class Geant4Copy(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.src, self.dst = self.d / "geant4", self.d / "detectors" / "geant4_results"
        for s, _ in geant4.pairs(self.src, self.dst):
            s.parent.mkdir(parents=True, exist_ok=True)
            s.write_text(s.name)

    def tearDown(self):
        shutil.rmtree(self.d)

    def test_copy(self):
        self.assertTrue(geant4.missing(self.dst))
        n, _ = geant4.copy(self.src, self.dst)
        self.assertEqual(n, 38)
        self.assertEqual(geant4.missing(self.dst), [])
        self.assertTrue((self.dst / geant4.LOG).exists())

    def test_nothing_is_copied_if_one_is_missing(self):
        geant4.pairs(self.src, self.dst)[-1][0].unlink()
        with self.assertRaises(geant4.CopyError):
            geant4.copy(self.src, self.dst)
        self.assertFalse(self.dst.exists())


class Data(unittest.TestCase):
    def test_history_sources(self):
        h = data.history()
        self.assertEqual(len(h.lanes), 8)
        for _, _, events in h.lanes:
            self.assertEqual([e.year for e in events], sorted(e.year for e in events))


class Docs(unittest.TestCase):
    """説明資料が、いまのコードとデータに合っているか"""

    def test_code_doc_lists_every_scene_and_figure(self):
        text = (ROOT / "docs" / "コードの説明.md").read_text(encoding="utf-8")
        for name in [*SCENES, *(f"`{k}`" for k in FIGURES), *(f"`{k}`" for k in VIDEOS)]:
            self.assertIn(name, text)
        for path in (ROOT / "pdanim").glob("*.py"):
            if path.name != "__init__.py":
                self.assertIn(path.name, text)

    def test_data_doc_lists_every_file(self):
        text = (ROOT / "docs" / "データの説明.md").read_text(encoding="utf-8")
        for path in (ROOT / "script" / "hpd_data").glob("*.csv"):
            self.assertIn(f"`{path.name}`", text)
        for _, dst, names in geant4.FILES:
            self.assertIn(f"### {dst}/ ({len(names)} 個)", text)

    def test_spec_has_the_current_length(self):
        text = (ROOT / "docs" / "動画作成仕様書.md").read_text(encoding="utf-8")
        for k, v in VIDEOS.items():
            sec = v.total_frames // 30
            self.assertIn(f"| `{k}` | {v.title} | {sec // 60} 分 {sec % 60} 秒 | {len(v.pages())} | {len(v.scenes)} |", text)


if __name__ == "__main__":
    unittest.main()
