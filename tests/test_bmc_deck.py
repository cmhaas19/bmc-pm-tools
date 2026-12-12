"""Tests for the bmc-deck skill.

The consistency tests need only the standard library. The build tests need
python-pptx and lxml, and are skipped without them. The svg_art() tests also
need cairosvg:

    pip3 install python-pptx Pillow cairosvg

bmc.py opens the template when it is imported, so every build runs in its own
Python process.
"""
import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "plugins", "bmc-deck", "skills", "bmc-deck")
SCRIPTS = os.path.join(SKILL, "scripts")
BMC = os.path.join(SCRIPTS, "bmc.py")
EXAMPLE = os.path.join(SKILL, "assets", "examples", "eng_leaders_v2_build.py")

try:
    import pptx  # noqa: F401
    HAVE_PPTX = True
except ImportError:
    HAVE_PPTX = False
HAVE_SVG = HAVE_PPTX and importlib.util.find_spec("cairosvg") is not None

SVG_SLIDE = '''s = dark('ART', 'A slide with SVG art')
art = svg_art(s, \'\'\'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300">
<defs><radialGradient id="t-glow"><stop offset="0" stop-color="#4040D9" stop-opacity=".6"/>
<stop offset="1" stop-color="#4040D9" stop-opacity="0"/></radialGradient></defs>
<circle cx="200" cy="150" r="140" fill="url(#t-glow)"/>
<circle cx="200" cy="150" r="90" fill="none" stroke="#758CE5" opacity=".45"/></svg>\'\'\', 4.67, 2.4, 4, 3)
label(dot(s, 6.67, 3.9, 1.2, fill=MIDNIGHT, line=ORANGE), 'Hub')
'''


def read(*parts):
    with open(os.path.join(SKILL, *parts), encoding="utf-8") as f:
        return f.read()


def patterns_in_bmc():
    """PATTERNS keys and whether each one trims, read from the source."""
    src = read("scripts", "bmc.py")
    block = src[src.index("PATTERNS = {"):]
    block = block[:block.index("\n}")]
    return {m.group(1): '"cols"' in m.group(2)
            for m in re.finditer(r'^ "([a-z0-9-]+)":\s*(\{.*)$', block, re.M)}


def run_build(code, cwd):
    script = os.path.join(cwd, "build.py")
    with open(script, "w") as f:
        f.write("import sys\nsys.path.insert(0, %r)\nfrom bmc import *\n" % SCRIPTS + code)
    return subprocess.run([sys.executable, script], cwd=cwd, capture_output=True, text=True)


class Consistency(unittest.TestCase):
    """SKILL.md, bmc.py and references/patterns.md agree."""

    def test_bundled_files_exist(self):
        for rel in ["assets/BMC_Template_Shell.pptx", "assets/BMC_Layout_Probe.pptx",
                    "assets/logos/BMC Logo_reversed.png", "assets/examples/eng_leaders_v2.png",
                    "assets/examples/eng_leaders_v2_build.py", "references/patterns.md",
                    "scripts/bmc.py", "scripts/render.sh"]:
            self.assertTrue(os.path.isfile(os.path.join(SKILL, rel)), rel)

    def test_skill_paths_exist(self):
        for rel in set(re.findall(r"`<skill>/([^`]+)`", read("SKILL.md"))):
            if not rel.endswith("/"):
                self.assertTrue(os.path.exists(os.path.join(SKILL, rel)), rel)

    def test_pattern_names_match(self):
        names = set(patterns_in_bmc())
        self.assertEqual(len(names), 27)
        skill = read("SKILL.md")
        listed = skill[skill.index("Pattern names:"):].split("\n")[0]
        self.assertEqual(set(re.findall(r"`([a-z0-9-]+)`", listed)), names)
        table = set(re.findall(r"^\| `([a-z0-9-]+)` \|", read("references", "patterns.md"), re.M))
        self.assertEqual(table, names)

    def test_trim_table_matches(self):
        trims = {n for n, t in patterns_in_bmc().items() if t}
        doc = read("references", "patterns.md")
        doc = doc[doc.index("## Trimming a pattern"):]
        self.assertEqual(set(re.findall(r"^\| `([a-z0-9-]+)` \|", doc, re.M)), trims)


@unittest.skipUnless(HAVE_PPTX, "python-pptx not installed")
class Build(unittest.TestCase):

    def test_reference_deck_builds(self):
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([sys.executable, EXAMPLE], cwd=d, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("slides: 21 geometry problems: none", r.stdout)
            from pptx import Presentation
            self.assertEqual(len(Presentation(os.path.join(d, "deck.pptx")).slides), 21)

    def test_shell_holds_every_pattern(self):
        from pptx import Presentation
        shell = Presentation(os.path.join(SKILL, "assets", "BMC_Template_Shell.pptx"))
        self.assertEqual(len(shell.slides), len(patterns_in_bmc()))

    def test_every_pattern_claims_and_trims(self):
        """The test deck from Updating the patterns: claim all, trim all that trim."""
        pats = patterns_in_bmc()
        code = "".join(
            "s = use(%r)\n" % n + ("trim(s, %r, len(PATTERNS[%r]['cols']) - 1)\n" % (n, n) if t else "")
            for n, t in pats.items())
        code += "s = dark('EYEBROW', 'A dark slide')\ns = light('A light slide', sub='One line')\n"
        code += SVG_SLIDE if HAVE_SVG else ""
        code += "c = add(5); c.shapes.add_picture(LOGO, I(0), I(0), width=I(2.6))\nsave('deck.pptx')\n"
        with tempfile.TemporaryDirectory() as d:
            r = run_build(code, d)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("geometry problems: none", r.stdout)
            from pptx import Presentation
            self.assertEqual(len(Presentation(os.path.join(d, "deck.pptx")).slides), len(pats) + 3 + HAVE_SVG)

    @unittest.skipUnless(HAVE_SVG, "cairosvg not installed")
    def test_svg_art_carries_svg_and_png(self):
        """The picture is a PNG at twice its placed size with the SVG in its blip."""
        import zipfile
        from pptx import Presentation
        with tempfile.TemporaryDirectory() as d:
            r = run_build(SVG_SLIDE + "build(s, [art])\nsave('deck.pptx')\n", d)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("geometry problems: none", r.stdout)
            path = os.path.join(d, "deck.pptx")
            slide = Presentation(path).slides[0]
            pic = [sh for sh in slide.shapes if sh.name == "SVG art"][0]
            self.assertEqual(pic.image.content_type, "image/png")
            self.assertEqual(pic.image.size, (768, 576))
            ext = pic._element.find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}ext"
                                    "[@uri='{96DAC541-7B7A-43D3-8B79-37D633B846F1}']")
            blip = ext[0]
            self.assertEqual(blip.tag, "{http://schemas.microsoft.com/office/drawing/2016/SVG/main}svgBlip")
            part = slide.part.related_part(blip.get(
                "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"))
            self.assertEqual(part.content_type, "image/svg+xml")
            self.assertTrue(part.partname.endswith(".svg"))
            self.assertIn(b"t-glow", part.blob)
            with zipfile.ZipFile(path) as z:
                self.assertIn('PartName="%s" ContentType="image/svg+xml"' % part.partname,
                              z.read("[Content_Types].xml").decode())


MOTION_DECK = """
cover = use("cover")
s = dark("PROCESS", "Three steps")
build(s, [dot(s, 2 + i * 4, 4.3, 1.5, fill=MIDNIGHT) for i in range(3)])
a = light("Plan", bg=CLOUD)
pair(R(a, 1, 3.5, 4, 0.8, fill=MEDBLUE), "bar")
b = light("Forecast", bg=CLOUD)
pair(R(b, 1, 3.5, 9, 0.8, fill=ORANGE), "bar")
morph(b)
p = use("timeline-4")
save("deck.pptx"%s)
"""


def slide_xml(path):
    from pptx import Presentation
    prs = Presentation(path)
    return [s._element for s in prs.slides]


@unittest.skipUnless(HAVE_PPTX, "python-pptx not installed")
class Motion(unittest.TestCase):

    def build_deck(self, code, d):
        r = run_build(code, d)
        return r, os.path.join(d, "deck.pptx")

    def test_fade_builds_and_morph(self):
        from lxml import etree
        with tempfile.TemporaryDirectory() as d:
            r, path = self.build_deck(MOTION_DECK % "", d)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("1 build slides, 1 morphs", r.stdout)
            xml = [etree.tostring(e).decode() for e in slide_xml(path)]
            self.assertEqual(len(xml), 5)
            for i, x in enumerate(xml):
                if i == 3:
                    self.assertIn("p159:morph", x)
                else:
                    self.assertIn("<p:fade/>", x)
                self.assertEqual(x.count("<p:transition"), 2)       # Choice and Fallback, nothing else
            self.assertEqual(xml[1].count('nodeType="clickEffect"'), 3)
            self.assertNotIn("<p:timing", xml[4])                   # the pattern's own animation is gone
            self.assertEqual(xml[2].count('name="!!bar"'), 1)
            self.assertEqual(xml[3].count('name="!!bar"'), 1)

    def test_motion_off(self):
        from lxml import etree
        with tempfile.TemporaryDirectory() as d:
            r, path = self.build_deck(MOTION_DECK % ", motion=False", d)
            self.assertEqual(r.returncode, 0, r.stderr)
            for e in slide_xml(path):
                x = etree.tostring(e).decode()
                self.assertNotIn("<p:transition", x)
                self.assertNotIn("<p:timing", x)

    def test_budget(self):
        code = "".join("s = dark('E', 'Slide %d')\nbuild(s, [dot(s, 2, 4, 1)])\n" % i for i in range(4))
        with tempfile.TemporaryDirectory() as d:
            r, _ = self.build_deck(code + "save('deck.pptx')\n", d)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("motion over budget", r.stderr)
            r, _ = self.build_deck(code + "save('deck.pptx', more_motion=True)\n", d)
            self.assertEqual(r.returncode, 0, r.stderr)
        code = "s = dark('E', 'Five clicks')\nbuild(s, [dot(s, 1 + i * 2, 4, 1) for i in range(5)])\nsave('deck.pptx')\n"
        with tempfile.TemporaryDirectory() as d:
            r, _ = self.build_deck(code, d)
            self.assertIn("a build has 5 clicks", r.stderr)

    def test_titles_do_not_build(self):
        code = "s = dark('E', 'Title')\nbuild(s, [s.shapes.title])\nsave('deck.pptx')\n"
        with tempfile.TemporaryDirectory() as d:
            r, _ = self.build_deck(code, d)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("titles do not animate", r.stderr)


@unittest.skipUnless(HAVE_PPTX, "python-pptx not installed")
class TitleFit(unittest.TestCase):
    """save() stops on a title that would wrap on layouts 9 and 19."""

    def run_titles(self, code):
        with tempfile.TemporaryDirectory() as d:
            return run_build(code + "save('deck.pptx')\n", d)

    def test_long_dark_title_stops(self):
        r = self.run_titles("dark('RELEASE 27.04', [[('Migration carries ', None), ('11 of the 30', ORANGE), (' April features', None)]])\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("slide 1 title runs to two lines", r.stderr)

    def test_long_light_title_stops(self):
        r = self.run_titles("light('Migration carries 11 of the 30 April features')\n")
        self.assertIn("runs to two lines", r.stderr)

    def test_smaller_size_or_shorter_title_passes(self):
        r = self.run_titles("dark('E', 'Migration carries 11 of the 30 April features', size=36)\n"
                            "dark('E', 'Migration carries 11 of 30 features')\n")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_top_title_is_not_measured(self):
        r = self.run_titles("s = dark('E', 'A statement long enough to run onto a second line on purpose')\n"
                            "top_title(s, I(0.7), I(2.5), I(8), I(2))\n")
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
