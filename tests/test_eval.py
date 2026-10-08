import json
import shutil
import unittest

from helpers import FIXTURES, fixture, good_spec, make_repo
from dah import judge, report
from dah.score import EvalError, evaluate_path


class GoodAndPoorTests(unittest.TestCase):
    def test_good_fixtures_are_ready(self):
        for kind in ("inputs", "brd", "prd"):
            result = evaluate_path(FIXTURES / "good" / f"{kind}.md")
            self.assertTrue(result.gates_ok, kind)
            self.assertGreaterEqual(result.score, 85, kind)
            self.assertEqual(result.band, "ready")

    def test_poor_fixtures_score_low(self):
        for kind in ("inputs", "brd", "prd"):
            self.assertLessEqual(evaluate_path(FIXTURES / "poor" / f"{kind}.md").score, 60, kind)

    def test_not_evaluated_file(self):
        with self.assertRaises(EvalError):
            evaluate_path(FIXTURES / "good" / "sources" / "interviews.md")


class AdversarialTests(unittest.TestCase):
    def setUp(self):
        self.root = make_repo()

    def tearDown(self):
        shutil.rmtree(self.root)

    def _spec(self, slug, docs, name, target):
        spec = good_spec(self.root, slug, docs)
        (spec / target).write_text(fixture("adversarial/" + name), encoding="utf-8")
        return evaluate_path(spec / target)

    def test_citation_stuffing_lowers_score(self):
        result = self._spec("stuffed", ("inputs",), "stuffed-brd.md", "brd.md")
        self.assertLess(result.score, 85)
        self.assertLess(result.metrics["citation_precision"].score, 0.5)
        self.assertEqual(result.metrics["input_coverage"].score, 0.0)

    def test_number_bypass_fails_gate_and_metric(self):
        result = self._spec("bypass", ("inputs",), "bypass-brd.md", "brd.md")
        self.assertLess(result.metrics["numbers_grounded"].score, 1.0)
        self.assertIn("numbers", [g.name for g in result.gates if not g.passed])
        self.assertEqual(result.band, "blocked")

    def test_omitted_families_score_zero(self):
        result = self._spec("omitted", ("inputs", "brd"), "omitted-prd.md", "prd.md")
        self.assertEqual(result.metrics["smart"].score, 0.0)
        self.assertEqual(result.metrics["nfr_quantified"].score, 0.0)
        self.assertLess(result.score, 85)


BASELINE_ONLY = (
    ("- BO-001 (IN-003, DEC-001): Cut claims rejected for missing or unreadable receipts from 18% to 5% by 2027-03-31.",
     "- BO-001 (IN-003, Q-001): Cut claims rejected for missing or unreadable receipts from 18% to the target and date set by Q-001."),
    ("- BO-002 (IN-002, DEC-001): Cut weekly expense filing time per rep from 45 minutes to 15 minutes by 2027-03-31.",
     "- BO-002 (IN-002, Q-002): Cut weekly expense filing time per rep from 45 minutes to the target and date set by Q-002."),
    ("- Q-001 (IN-007): Does Finance need automatic matching of card transactions to receipts?",
     "- Q-001 (IN-003, BO-001): What target and date should BO-001 set? Owner: Finance operations.\n"
     "- Q-002 (IN-002, BO-002): What target and date should BO-002 set? Owner: Field sales reps.\n"
     "- Q-003 (IN-007): Does Finance need automatic matching of card transactions to receipts?"),
)


class TargetsTests(unittest.TestCase):
    def setUp(self):
        self.root = make_repo()

    def tearDown(self):
        shutil.rmtree(self.root)

    def _rewrite(self, path, pairs):
        text = path.read_text()
        for old, new in pairs:
            self.assertIn(old, text)
            text = text.replace(old, new)
        path.write_text(text, encoding="utf-8")
        return evaluate_path(path)

    def test_objectives_without_target_or_deadline_block(self):
        result = self._rewrite(good_spec(self.root, "targets", ("inputs", "brd")) / "brd.md", BASELINE_ONLY)
        failed = [g for g in result.gates if not g.passed]
        self.assertEqual([g.name for g in failed], ["targets"])
        self.assertIn("BO-001 no target, no deadline", failed[0].detail)
        self.assertIn("BO-002 no target, no deadline", failed[0].detail)
        self.assertEqual(result.band, "blocked")
        self.assertTrue(result.fixes[0].startswith("gate targets"))
        smart = " ".join(result.metrics["smart"].findings)
        self.assertIn("BO-001 not measurable, time-bound", smart)
        self.assertIn("BO-002 not measurable, time-bound", smart)

    def test_success_metric_frequency_is_not_a_deadline(self):
        pairs = [("15 minutes by 2027-03-31, measured by a monthly rep survey.", "15 minutes, measured by a monthly rep survey.")]
        result = self._rewrite(good_spec(self.root, "cadence") / "prd.md", pairs)
        failed = [g for g in result.gates if not g.passed]
        self.assertEqual([g.name for g in failed], ["targets"])
        self.assertEqual(failed[0].detail, "SM-002 no deadline")

    def test_target_and_deadline_rules(self):
        from dah import metrics
        passing = [
            "Cut claims rejected from 18% to 5% by 2027-03-31",
            "Reach 90% adoption by 2027-06-30",
            "Cut resolution time from 5 days to within 2 days by the end of Q2 2027",
            "Grow orders from 1500 to 2000 per month by FY2027",
            "Cut cost per claim from $25 to $15 by 31 March 2027",
            "Raise uptime to 99.9% by March 2027",
            "Process refunds within 3 days by Q3 2027",
        ]
        failing = {
            "Decrease claims rejected from 18% to 5%.": ["deadline"],
            "Cut claims from the current 18% by 2027-03-31": ["target"],
            "Cut claims rejected (currently 18%) by 2027-03-31": ["target"],
            "Cut cost from $25 by 31 March 2027": ["target"],
            "Cut weekly filing time from 45 minutes to 15 minutes": ["deadline"],
            "Onboard customers within 5 days": ["target"],
        }
        for text in passing:
            self.assertEqual(metrics.objective_gaps(text), [], text)
        for text, gaps in failing.items():
            self.assertEqual(metrics.objective_gaps(text), gaps, text)


class GateTests(unittest.TestCase):
    def setUp(self):
        self.root = make_repo()
        self.spec = good_spec(self.root)

    def tearDown(self):
        shutil.rmtree(self.root)

    def gate(self, kind):
        result = evaluate_path(self.spec / f"{kind}.md")
        return {g.name: g.passed for g in result.gates}

    def test_duplicate_across_documents(self):
        prd = self.spec / "prd.md"
        prd.write_text(prd.read_text().replace("- RSK-002", "- RSK-001"), encoding="utf-8")
        self.assertFalse(self.gate("prd")["duplicate_ids"])
        self.assertFalse(self.gate("brd")["duplicate_ids"])

    def test_dangling_reference(self):
        brd = self.spec / "brd.md"
        brd.write_text(brd.read_text().replace("(IN-004, BO-001)", "(IN-099, BO-001)"), encoding="utf-8")
        self.assertFalse(self.gate("brd")["dangling_refs"])

    def test_placeholders_gate_only_at_review(self):
        brd = self.spec / "brd.md"
        brd.write_text(brd.read_text() + "\nOwner: TBD\n", encoding="utf-8")
        self.assertFalse(self.gate("brd")["placeholders"])
        brd.write_text(brd.read_text().replace("status: review", "status: draft"), encoding="utf-8")
        self.assertNotIn("placeholders", self.gate("brd"))

    def test_stale_and_missing_approval(self):
        from dah.tools import approve
        brd = self.spec / "brd.md"
        result = approve(brd, "Dana Lee")
        self.assertTrue(result.gates_ok)
        self.assertIn("approved_sha:", brd.read_text())
        brd.write_text(brd.read_text() + "\nLate edit.\n", encoding="utf-8")
        self.assertFalse(self.gate("brd")["approval"])
        prd = self.spec / "prd.md"
        prd.write_text(prd.read_text().replace("status: review", "status: approved"), encoding="utf-8")
        self.assertFalse(self.gate("prd")["approval"])


class JudgeTests(unittest.TestCase):
    def setUp(self):
        self.root = make_repo()
        self.spec = good_spec(self.root)
        self.base = evaluate_path(self.spec / "brd.md")

    def tearDown(self):
        shutil.rmtree(self.root)

    def write(self, sha):
        scores = {name: 4 for name in judge.RUBRIC}
        path = judge.result_path(self.spec, "brd")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"doc_sha": sha, "rubric": judge.RUBRIC_ID, "scores": scores, "issues": []}))

    def test_fresh_judge_reported_with_zero_weight(self):
        self.write(self.base.doc_sha)
        result = evaluate_path(self.spec / "brd.md")
        self.assertTrue(result.judge["fresh"])
        self.assertEqual(result.judge["mean"], 4.0)
        self.assertEqual(result.score, self.base.score)
        self.assertIn("judge 4.0/5 fresh", report.compact(result))

    def test_stale_judge(self):
        self.write("0" * 64)
        self.assertFalse(evaluate_path(self.spec / "brd.md").judge["fresh"])

    def test_pack_contains_hash_rubric_and_upstream(self):
        from dah.spec import load_spec
        from dah.config import load_config
        config = load_config(self.root)
        pack = judge.build_pack(load_spec(self.spec, self.root, config), "brd")
        self.assertIn(self.base.doc_sha, pack)
        self.assertIn("IN-006", pack)
        self.assertIn("unambiguous", pack)

    def test_validate(self):
        self.assertIn("scores missing", judge.validate({"doc_sha": "x"}))


class ReportTests(unittest.TestCase):
    def test_compact_is_bounded(self):
        result = evaluate_path(FIXTURES / "poor" / "brd.md")
        text = report.compact(result, delta=-3, max_chars=300)
        self.assertLessEqual(len(text), 300)
        self.assertTrue(text.startswith("DAH tests/fixtures/poor/brd.md"))
        self.assertIn("\u0394-3", text)


if __name__ == "__main__":
    unittest.main()
