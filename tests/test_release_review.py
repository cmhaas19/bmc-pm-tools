"""Tests for the release-review skill's build_review.py.

plan() needs only the standard library. The deck tests need python-pptx and
the bmc-deck skill in this repo, and are skipped without python-pptx.
"""
import copy, io, json, os, re, shutil, subprocess, sys, tempfile, unittest
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "plugins", "release-review", "skills", "release-review")
SCRIPT = os.path.join(SKILL, "scripts", "build_review.py")
BMC = os.path.join(ROOT, "plugins", "bmc-deck", "skills", "bmc-deck", "scripts")
FIXTURE = os.path.join(ROOT, "tests", "fixtures", "release_demo.json")
sys.path.insert(0, os.path.join(SKILL, "scripts"))
import build_review as br

try:
    import pptx  # noqa: F401
    HAVE_PPTX = True
except ImportError:
    HAVE_PPTX = False


def demo():
    with open(FIXTURE) as fh:
        return json.load(fh)


def feat(fid, value, size, **k):
    f = {"id": fid, "name": fid, "value": value, "size": size}
    f.update(k)
    return f


class PlanTest(unittest.TestCase):
    def setUp(self):
        del br.WARN[:]

    def test_feature_rank_follows_the_2x2(self):
        d = demo()
        d["initiatives"] = [{"id": "I", "name": "I", "goal": "DEMO-G-1", "features": [
            feat("reconsider", 2, "XL"), feat("fill-in", 3, "S"), feat("big-bet", 5, "L"),
            feat("no-size", 5, None), feat("quick-low", 4, "M"), feat("quick-high", 5, "M"),
            feat("quick-xs", 4, "XS"), feat("bad-value", 7, "S")]}]
        P = br.plan(d)
        order = [f["id"] for f in P["inits"][0]["feats"]]
        self.assertEqual(order, ["quick-high", "quick-xs", "quick-low", "big-bet", "fill-in", "reconsider",
                                 "no-size", "bad-value"])
        self.assertEqual([f["k"] for f in P["inits"][0]["feats"]], list(range(1, 9)))
        self.assertIsNone(P["inits"][0]["feats"][-1]["quadrant"])

    def test_ties_keep_report_order(self):
        d = demo()
        d["initiatives"] = [{"id": "I", "name": "I", "goal": "DEMO-G-1",
                             "features": [feat("a", 5, "S"), feat("b", 5, "S"), feat("c", 5, "S")]}]
        self.assertEqual([f["id"] for f in br.plan(d)["inits"][0]["feats"]], ["a", "b", "c"])

    def test_value_and_size_are_read_strictly(self):
        self.assertEqual(br._value("4"), 4)
        self.assertIsNone(br._value("6"))
        self.assertIsNone(br._value(""))
        self.assertEqual(br._size(" xl "), "XL")
        self.assertIsNone(br._size("XXL"))

    def test_initiatives_rank_by_goal_priority_then_average_value(self):
        P = br.plan(demo())
        self.assertEqual([it["name"] for it in P["ranked"]],
                         ["Close gaps that keep workloads on-prem", "Keep maintenance out of sight",
                          "Upgrade customers without disruption", "Clear security review in regulated deals",
                          "Lower the cost to serve each tenant"])
        self.assertEqual([it["rank"] for it in P["ranked"]], [1, 2, 3, 4, 5])
        # Goal 2 holds two initiatives: average Value 4.5 ranks above 4.0, though the report lists it second.
        self.assertEqual([(it["avg"], it["scored"]) for it in P["ranked"]], [(3.875, 8), (4.5, 2), (4.0, 2), (4.0, 1), (2.0, 1)])
        self.assertFalse(any("Initiative rank" in g for g in P["gaps"]))

    def test_equal_averages_keep_report_order_and_unscored_features_are_left_out(self):
        d = demo()
        d["initiatives"] = [{"id": n, "name": n, "goal": "DEMO-G-1", "features": fs} for n, fs in (
            ("first", [feat("a", 3, "S")]), ("none", [feat("b", None, "S")]), ("second", [feat("c", 3, "L")]),
            ("big", [feat("d", 2, "S"), feat("e", 2, None), feat("f", 2, "M")]),
            ("top", [feat("g", 4, "S"), feat("h", None, "S")]))]
        P = br.plan(d)
        # "top" averages 4 over its one scored feature. "big" totals 6 but averages 2, so it ranks below the 3s.
        self.assertEqual([it["name"] for it in P["ranked"]], ["top", "first", "second", "big", "none"])
        self.assertEqual([it["avg"] for it in P["ranked"]], [4.0, 3.0, 3.0, 2.0, None])
        self.assertEqual(br.avg_text(P["ranked"][0]), "4.0")
        self.assertEqual(br.avg_text(P["ranked"][-1]), "Not scored")

    def test_no_current_goal_is_not_ranked(self):
        P = br.plan(demo())
        self.assertEqual([it["name"] for it in P["unranked"]], ["Legacy data checks", "Features with no initiative"])
        self.assertEqual([it["rank"] for it in P["unranked"]], [None, None])
        self.assertEqual(P["inits"], P["ranked"] + P["unranked"])        # their features go last
        self.assertEqual(P["unranked"][0]["goal_name"], "[DEPRECATED] Data quality")

    def test_fix_list_counts(self):
        P = br.plan(demo())
        self.assertEqual([(f["id"], br.needs(f)) for _, f in P["unplotted"]],
                         [("DEMO-109", "Size"), ("DEMO-108", "Value"), ("DEMO-611", "Size"), ("DEMO-612", "Size")])
        self.assertEqual([(p["name"], p["n"], p["no_value"], p["no_size"]) for p in P["pms"]],
                         [("Sam Sample", 6, 0, 0), ("Lee Demo", 6, 0, 2), ("Pat Example", 5, 1, 1)])

    def test_features_off_the_2x2_rank_by_value(self):
        d = demo()
        d["initiatives"] = [{"id": "I", "name": "I", "goal": "DEMO-G-1", "features": [
            feat("none", None, None), feat("low", 2, None), feat("on", 1, "XL"), feat("high", 5, None)]}]
        self.assertEqual([f["id"] for f in br.plan(d)["inits"][0]["feats"]], ["on", "high", "low", "none"])

    def test_gaps_name_every_missing_field(self):
        gaps = "\n".join(br.plan(demo())["gaps"])
        self.assertIn("Vision:", gaps)
        self.assertIn("DEMO-103 Control the output size limit: no persona, problem, solution, evidence", gaps)
        self.assertIn("DEMO-104 Handle unsupported notification destinations: no link", gaps)
        self.assertIn("DEMO-108 Notification templates: no evidence, Value", gaps)
        self.assertIn('Engineering size ("XXL" is not XS to XL)', gaps)
        self.assertIn('Goal "Win regulated deals": no measure', gaps)
        self.assertIn('Goal "Lower the cost to serve": no outcome', gaps)
        self.assertIn('Initiative "Clear security review in regulated deals": no outcome', gaps)
        self.assertIn('Initiative "Legacy data checks": not linked to a current goal in Aha!, so it is not ranked', gaps)
        self.assertIn("1 feature with no initiative in Aha!: DEMO-601", gaps)
        self.assertIn('Goal "Expand usage": no initiatives in this report', gaps)

    def test_unknown_goal_id_counts_as_no_goal(self):
        d = demo()
        d["initiatives"][0]["goal"] = "DEMO-G-99"
        P = br.plan(d)
        self.assertIsNone(P["inits"][-1]["goal"]["n"])

    def test_goal_limits(self):
        d = demo()
        d["goals"] = d["goals"] + [dict(d["goals"][0], id="X%d" % i, name="Extra %d" % i) for i in range(2)]
        with self.assertRaises(SystemExit) as cm:
            br.plan(d)
        self.assertIn("7 goals", str(cm.exception))
        d["goals"] = []
        with self.assertRaises(SystemExit):
            br.plan(d)

    def test_low_value_features_default_to_rows(self):
        self.assertEqual(br.plan(demo())["low_value_display"], "rows")
        d = demo(); d["low_value_display"] = "cards"
        self.assertEqual(br.plan(d)["low_value_display"], "cards")
        d["low_value_display"] = "list"
        with self.assertRaises(SystemExit):
            br.plan(d)

    def pages(self, values, mode="rows"):
        feats = [{"value": v, "k": i} for i, v in enumerate(values, 1)]
        return [([f["k"] for f in c], [f["k"] for f in r], t) for c, r, t in br.init_pages(feats, mode)]

    def test_cards_mode_is_three_cards_a_page(self):
        self.assertEqual(self.pages([5, 4, 3, 2, None], "cards"), [([1, 2, 3], [], False), ([4, 5], [], False)])

    def test_rows_mode_gives_cards_to_value_4_and_5_only(self):
        self.assertEqual(self.pages([5, 3, 4, None, 1]), [([1, 3], [2, 4, 5], False)])
        self.assertEqual(self.pages([3, 2, None]), [([], [1, 2, 3], False)])          # rows only
        self.assertEqual(self.pages([5, 4]), [([1, 2], [], False)])                   # cards only
        self.assertEqual(self.pages([5, 4, 4]), [([1, 2, 3], [], False)])             # 3 cards alone keep their pitch

    def test_rows_go_under_the_last_cards_and_run_on(self):
        self.assertEqual([br.row_room(n, n == 3) for n in range(4)], [16, 11, 6, 2])
        # 3 cards leave room for 2 rows when they sit closer, and the third row takes a new page.
        self.assertEqual(self.pages([5, 5, 5, 3, 2, 1]), [([1, 2, 3], [4, 5], True), ([], [6], False)])
        # 4 cards: the rows sit under the last card, not the first page.
        self.assertEqual(self.pages([5, 5, 5, 4, 1]), [([1, 2, 3], [], False), ([4], [5], False)])
        p = self.pages([3] * 20)
        self.assertEqual([len(r) for _, r, _ in p], [16, 4])
        for cards, rows, tight in br.init_pages([{"value": v, "k": 0} for v in [5] * 3 + [1] * 40]):
            pitch, h = br.TIGHT_CARD_BOX if tight else br.CARD_BOX
            top = br.ROWS_TOP + (len(cards) - 1) * pitch + h + br.ROW_GAP if cards else br.ROWS_TOP
            self.assertLessEqual(top + len(rows) * br.ROW_H, br.ROWS_BOTTOM + 1e-6)

    def test_scale_keys_can_be_replaced(self):
        P = br.plan(demo())
        self.assertEqual((P["value_key"], P["size_key"], P["own_keys"]), (br.VALUE_KEY, br.SIZE_KEY, []))
        d = demo(); d["size_key"] = ["More than 8 weeks", "5 to 8 weeks", "3 to 4 weeks", "2 weeks", "1 week"]
        P = br.plan(d)
        self.assertEqual((P["size_key"][0], P["value_key"], P["own_keys"]), ("More than 8 weeks", br.VALUE_KEY, ["size_key"]))
        for bad in (["a", "b"], "text", ["a", "b", "c", "d", ""]):
            d = demo(); d["value_key"] = bad
            with self.assertRaises(SystemExit):
                br.plan(d)

    def test_threshold_line_follows_the_quadrant_thresholds(self):
        self.assertEqual(br.threshold_line(), "On the 2x2, Value 4 or 5 counts as high value and L or XL as high effort.")
        self.assertEqual(br.quadrant(br.HIGH_VALUE, "M"), 0)
        self.assertEqual(br.quadrant(br.HIGH_VALUE - 1, "M"), 2)

    def test_vision_given_is_not_a_gap(self):
        d = demo()
        d["vision"] = {"sentence": "Every workload runs where it should"}
        self.assertFalse(any(g.startswith("Vision") for g in br.plan(d)["gaps"]))
        self.assertEqual(br.vision_text({"line1": "Every workload", "line2": "runs where it should"}),
                         "Every workload runs where it should")


class TextTest(unittest.TestCase):
    def setUp(self):
        del br.WARN[:]

    def test_shorten_cuts_at_a_word(self):
        s = br.shorten("Ability to control the server parameter that attaches job output", 4.0, 28)
        self.assertTrue(s.endswith("…"))
        self.assertLessEqual(br.text_width(s, 28), 4.0)
        self.assertNotIn("  ", s)

    def test_cut_keeps_to_the_lines(self):
        s = "An outcome that runs on and on. " * 12
        c = br.cut(s, 8.4, 14, 2)
        self.assertTrue(c.endswith("…"))
        self.assertLessEqual(br.lines_needed(c, 8.4, 14), 2)
        self.assertEqual(br.cut("Short", 8.4, 14, 2), "Short")

    def test_fit_steps_down_and_warns(self):
        self.assertEqual(br.fit("short", 2.0, 0.3, (16, 12)), 16)
        long = "word " * 80
        self.assertEqual(br.fit(long, 2.0, 0.3, (16, 12), where="x"), 12)
        self.assertEqual(len(br.WARN), 1)
        br.fit(long, 2.0, 0.3, (16, 12), where="x")
        self.assertEqual(len(br.WARN), 1)            # the same warning once

    def test_next_version_never_overwrites(self):
        d = tempfile.mkdtemp()
        try:
            self.assertEqual(br.next_version(d, "deck"), 1)
            for n in (1, 2, 7):
                open(os.path.join(d, "deck_v%d.pptx" % n), "w").close()
            open(os.path.join(d, "other_v9.pptx"), "w").close()
            self.assertEqual(br.next_version(d, "deck"), 8)
        finally:
            shutil.rmtree(d)


class SkillFilesTest(unittest.TestCase):
    def test_skill_points_to_files_that_exist(self):
        with open(os.path.join(SKILL, "SKILL.md")) as fh:
            text = fh.read()
        for ref in re.findall(r"\]\(([^)#]+)\)", text):
            self.assertTrue(os.path.exists(os.path.join(SKILL, ref)), ref)
        self.assertIn("name: release-review", text)

    def test_fixture_is_made_up(self):
        with open(FIXTURE) as fh:
            text = fh.read()
        self.assertNotIn("bmc.aha.io", text)
        for fid in re.findall(r'"id": "([^"]+)"', text):
            self.assertTrue(fid.startswith("DEMO"), fid)

    def test_marketplace_lists_the_plugin(self):
        with open(os.path.join(ROOT, ".claude-plugin", "marketplace.json")) as fh:
            m = json.load(fh)
        self.assertIn("release-review", [p["name"] for p in m["plugins"]])


@unittest.skipUnless(HAVE_PPTX, "python-pptx not installed")
class DeckTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = tempfile.mkdtemp()
        cls.run_ = subprocess.run([sys.executable, SCRIPT, "--data", FIXTURE, "--out-dir", cls.out,
                                   "--bmc-deck", BMC], capture_output=True, text=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.out)

    def slides(self):
        from pptx import Presentation
        path = os.path.join(self.out, "Demo_Scheduler_99_01_release_review_v1.pptx")
        return list(Presentation(path).slides)

    def texts(self, s):
        return " ".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame)

    def test_builds_clean(self):
        self.assertEqual(self.run_.returncode, 0, self.run_.stderr + self.run_.stdout)
        self.assertIn("geometry problems: none", self.run_.stdout)

    # The demo deck: 0 cover, 1 strategy, 2 the scales, 3 ranking, 4 every sized feature on one 2x2, 5 to 11
    # initiative pages (the first takes 3 pages: 3 cards, 3 cards over 2 rows, 1 row; then four pages of 1),
    # 12 the ranking again, 13 the fix list, 14 to 30 features, 31 how the 2x2 works.
    def test_slide_order_and_count(self):
        ss = self.slides()
        self.assertEqual(len(ss), 5 + (3 + 4) + 2 + 17 + 1)
        t = [self.texts(s) for s in ss]
        self.assertIn("release review", t[0])
        self.assertIn("Our strategy to realize our vision", t[1])
        self.assertIn("[Vision]", t[1])
        self.assertIn("How we score value and effort", t[2])
        self.assertIn("5 initiatives in proposed rank order", t[3])
        self.assertEqual(t[3], t[12])                                   # the ranking, drawn twice
        self.assertIn("Every sized feature by value and effort", t[4])
        self.assertIn("GOAL, BY PRIORITY", t[4])
        for i, part in ((5, "INITIATIVE, PART 1 OF 3"), (6, "PART 2 OF 3"), (7, "PART 3 OF 3")):
            self.assertIn(part, t[i])
            self.assertIn("Close gaps that keep workloads on-prem", t[i])
        self.assertIn("Keep maintenance out of sight", t[8])            # rank 2, on average Value
        self.assertIn("Not on the 2x2 yet", t[8])                       # none of its features is placed
        self.assertIn("Aha! fix list", t[13])
        self.assertTrue(all("FEATURE" in x and "PROBLEM" in x for x in t[14:31]))
        self.assertIn("Legacy data checks", t[29])                      # unranked features go last
        self.assertIn("value against effort", t[31])
        self.assertIn("HOW INITIATIVES RANK", t[31])
        for x in t:
            self.assertNotIn("Illustrative", x)
            self.assertNotIn("WHY IT RANKS HERE", x)

    def test_release_matrix_counts_every_sized_feature(self):
        from pptx.enum.shapes import MSO_SHAPE
        s = self.slides()[4]
        t = self.texts(s)
        self.assertIn("13 of the 17 features planned for 99.01", t)
        self.assertIn("NOT ON THIS CHART YET", t)
        self.assertIn("4  of 17 features", t)
        self.assertIn("have no Value or Engineering size yet", t)
        E = 914400
        dots = [sh for sh in s.shapes if sh.shape_type == 1 and sh.auto_shape_type == MSO_SHAPE.OVAL
                and abs(sh.width / E - 0.3) < 0.01]
        self.assertEqual(len(dots), 13)                                 # one circle per sized feature
        for sh in dots:                                                 # every circle is inside the grid
            self.assertTrue(1.35 <= sh.left / E and (sh.left + sh.width) / E <= 8.92, sh.left / E)

    def test_scales_slide(self):
        s = self.slides()[2]
        t = self.texts(s)
        self.assertIn("PMs score Value for each feature, and engineering sets its size", t)
        for txt in br.VALUE_KEY + br.SIZE_KEY:
            self.assertIn(txt, t)
        self.assertIn("On the 2x2, Value 4 or 5 counts as high value and L or XL as high effort.", t)
        E = 914400
        tops = {sh.text_frame.text: sh.top / E for sh in s.shapes if sh.has_text_frame}
        self.assertEqual([k for k in sorted(tops, key=tops.get) if k in ("5", "4", "3", "2", "1")], list("54321"))
        self.assertEqual([k for k in sorted(tops, key=tops.get) if k in br.SIZES], br.SIZES[::-1])
        self.assertIn("standard definitions", s.notes_slide.notes_text_frame.text)

    # Cards carry a PM owner, and rows do not. Every card and row links to its feature slide.
    def test_cards_for_high_value_and_rows_for_the_rest(self):
        ss = self.slides()
        for i, cards, rows in ((5, 3, 0), (6, 3, 2), (7, 0, 1), (8, 2, 0), (9, 1, 1), (10, 1, 0), (11, 0, 1)):
            self.assertEqual(self.texts(ss[i]).count("PM OWNER"), cards, i)
            j = self.jumps(ss[i], ss)
            j.pop("Back to the ranking")
            self.assertEqual(len(j), cards + rows, i)

    def test_rows_line_up_with_the_cards_and_clear_the_links(self):
        from pptx.enum.shapes import MSO_SHAPE
        E = 914400
        s = self.slides()[6]                                            # 3 cards over 2 rows
        circles = [sh for sh in s.shapes if sh.shape_type == 1 and sh.auto_shape_type == MSO_SHAPE.OVAL
                   and sh.left / E < 2 and sh.text_frame.text.strip().isdigit()]
        self.assertEqual(len(circles), 5)
        for sh in circles:
            self.assertAlmostEqual((sh.left + sh.width / 2) / E, 1.41, places=2)
        names = [sh for sh in s.shapes if sh.has_text_frame and sh.click_action.target_slide is not None
                 and sh.text_frame.text != "Back to the ranking"]
        self.assertEqual({round(sh.left / E, 2) for sh in names}, {1.80})
        self.assertLessEqual(max((sh.top + sh.height) / E for sh in names), br.ROWS_BOTTOM + 0.001)

    def test_cards_for_every_feature_when_asked(self):
        d = demo()
        d["low_value_display"] = "cards"
        p = os.path.join(self.out, "cards.json")
        with open(p, "w") as fh:
            json.dump(d, fh)
        r = subprocess.run([sys.executable, SCRIPT, "--data", p, "--out-dir", self.out, "--name", "cards",
                            "--bmc-deck", BMC], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        from pptx import Presentation
        ss = list(Presentation(os.path.join(self.out, "cards_v1.pptx")).slides)
        self.assertEqual(len(ss), 5 + (3 + 4) + 2 + 17 + 1)
        for i, n in ((5, 3), (6, 3), (7, 3), (8, 2), (9, 2), (10, 1), (11, 1)):
            self.assertEqual(self.texts(ss[i]).count("PM OWNER"), n, i)

    def test_ranking_counts_match_feature_slides(self):
        ss = self.slides()
        E = 914400
        counts = [int(sh.text_frame.text) for sh in ss[3].shapes if sh.has_text_frame
                  and re.fullmatch(r"\d+", sh.text_frame.text) and abs(sh.left / E - 8.0) < 0.01]
        self.assertEqual(counts, [9, 2, 2, 1, 1])
        self.assertIn("3.9   8 of 9 scored", self.texts(ss[3]))
        feature_slides = [s for s in ss if "PROBLEM" in self.texts(s)]
        self.assertEqual(len(feature_slides), sum(counts) + 2)          # plus the 2 unranked features

    def jumps(self, s, ss):
        idx = {x.slide_id: i for i, x in enumerate(ss)}
        out = {}
        for sh in s.shapes:
            tgt = sh.click_action.target_slide if sh.has_text_frame else None
            if tgt is not None:
                out[sh.text_frame.text] = idx[tgt.slide_id]
        return out

    def test_slides_link_to_each_other(self):
        ss = self.slides()
        for r in (3, 12):
            self.assertEqual(self.jumps(ss[r], ss), {
                "Close gaps that keep workloads on-prem": 5, "Keep maintenance out of sight": 8,
                "Upgrade customers without disruption": 9, "Clear security review in regulated deals": 10,
                "Lower the cost to serve each tenant": 11})
        self.assertEqual(self.jumps(ss[2], ss), {})                     # the scales slide links nowhere
        self.assertEqual(self.jumps(ss[4], ss), {})                     # the release 2x2 links nowhere
        j = self.jumps(ss[6], ss)                                       # part 2 of the first initiative
        self.assertEqual(j.pop("Back to the ranking"), 3)
        self.assertEqual(sorted(j.values()), [17, 18, 19, 20, 21])      # cards 4, 5 and 8, and rows 6 and 7
        self.assertEqual(self.jumps(ss[7], ss), {"Notification templates": 22, "Back to the ranking": 3})
        for i in (14, 17, 22):                                          # features go back to part 1
            self.assertEqual(self.jumps(ss[i], ss), {"Back to the initiative": 5})
        self.assertEqual(self.jumps(ss[29], ss), {"Back to the fix list": 13})
        fix = self.jumps(ss[13], ss)
        self.assertEqual(fix["Back to the ranking"], 3)
        self.assertEqual(fix["Open"], 30)                               # the last unranked group's first feature
        self.assertEqual(fix["Notification templates"], 22)

    def test_fix_list(self):
        t = self.texts(self.slides()[13])
        self.assertIn("1 initiative with no current goal is not ranked, 1 feature has no initiative, "
                      "and 4 of 17 features are not on the 2x2 yet", t)
        self.assertIn("Its goal in Aha! is “[DEPRECATED] Data quality”", t)
        self.assertIn("Not linked to an initiative in Aha!", t)
        self.assertIn("NOT ON THE 2X2 YET: 4 FEATURES", t)
        self.assertIn("MISSING SCORES, BY PM OWNER", t)

    def test_no_fix_list_when_nothing_is_missing(self):
        d = demo()
        d["initiatives"] = [it for it in d["initiatives"] if it.get("goal")]
        for it in d["initiatives"]:
            for f in it["features"]:
                f["value"], f["size"] = f["value"] or 3, f["size"] if f["size"] in br.SIZES else "M"
        p = os.path.join(self.out, "clean.json")
        with open(p, "w") as fh:
            json.dump(d, fh)
        r = subprocess.run([sys.executable, SCRIPT, "--data", p, "--out-dir", self.out, "--name", "clean",
                            "--bmc-deck", BMC], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        from pptx import Presentation
        ss = list(Presentation(os.path.join(self.out, "clean_v1.pptx")).slides)
        self.assertEqual(len(ss), 5 + 7 + 1 + 15 + 1)
        self.assertFalse(any("Aha! fix list" in self.texts(s) for s in ss))

    def test_links_and_no_record_ids_on_slides(self):
        ss = self.slides()
        links = [r.hyperlink.address for s in ss for sh in s.shapes if sh.has_text_frame
                 for p in sh.text_frame.paragraphs for r in p.runs if r.hyperlink.address]
        self.assertIn("https://example.aha.io/features/DEMO-101", links)
        self.assertIn("https://example.aha.io/initiatives/DEMO-S-1", links)
        for s in ss:
            self.assertNotIn("DEMO-", self.texts(s))

    def test_missing_fields_show_as_missing(self):
        ss = self.slides()
        t = {i: self.texts(s) for i, s in enumerate(ss)}
        no_prd = [i for i in t if "Control the output size limit" in t[i] and "PROBLEM" in t[i]]
        self.assertEqual(len(no_prd), 1)
        self.assertEqual(t[no_prd[0]].count(br.NOT_IN_PRD), 3)
        self.assertTrue(any("NOT ON THE 2X2 YET" in x and "needs Value" in x and "Notification templates" in x
                            for x in t.values()))
        self.assertTrue(any("needs Engineering size" in x and "Output retention settings" in x for x in t.values()))
        self.assertTrue(any("No Value" in x and "INITIATIVE" in x for x in t.values()))
        self.assertTrue(any("No size" in x and "INITIATIVE" in x for x in t.values()))

    def test_full_names_in_notes(self):
        ss = self.slides()
        notes = [s.notes_slide.notes_text_frame.text for s in ss if s.has_notes_slide]
        self.assertTrue(any("Ability to control the server parameter" in n for n in notes))
        self.assertTrue(any("Rank 1 of 5, average Value 3.9" in n for n in notes))

    def test_writes_gaps_and_a_new_version(self):
        self.assertTrue(os.path.exists(os.path.join(self.out, "Demo_Scheduler_99_01_release_review_v1_gaps.md")))
        r = subprocess.run([sys.executable, SCRIPT, "--data", FIXTURE, "--out-dir", self.out, "--bmc-deck", BMC],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.exists(os.path.join(self.out, "Demo_Scheduler_99_01_release_review_v2.pptx")))
        self.assertTrue(os.path.exists(os.path.join(self.out, "Demo_Scheduler_99_01_release_review_v1.pptx")))

    def test_six_goals_build(self):
        d = demo()
        d["goals"].append(dict(d["goals"][0], id="DEMO-G-6", name="Sixth goal"))
        next(it for it in d["initiatives"] if it["id"] == "DEMO-S-5")["goal"] = "DEMO-G-6"
        p = os.path.join(self.out, "six.json")
        with open(p, "w") as fh:
            json.dump(d, fh)
        r = subprocess.run([sys.executable, SCRIPT, "--data", p, "--out-dir", self.out, "--name", "six",
                            "--bmc-deck", BMC], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)


if __name__ == "__main__":
    unittest.main()
