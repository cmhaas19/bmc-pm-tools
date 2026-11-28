"""Tests for the bmc-deck skill.

The consistency tests need only the standard library. The build tests need
python-pptx and lxml, and are skipped without them:

    pip3 install python-pptx Pillow

bmc.py opens the template when it is imported, so every build runs in its own
Python process.
"""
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
        code += "c = add(5); c.shapes.add_picture(LOGO, I(0), I(0), width=I(2.6))\nsave('deck.pptx')\n"
        with tempfile.TemporaryDirectory() as d:
            r = run_build(code, d)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("geometry problems: none", r.stdout)
            from pptx import Presentation
            self.assertEqual(len(Presentation(os.path.join(d, "deck.pptx")).slides), len(pats) + 3)


if __name__ == "__main__":
    unittest.main()
