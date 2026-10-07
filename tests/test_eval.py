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
