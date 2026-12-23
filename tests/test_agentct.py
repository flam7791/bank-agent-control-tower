import copy
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "evals"))

import check_paper  # noqa: E402

from agentct import engine, io, report  # noqa: E402

CFG = io.load_config()
REG = CFG["regulation"]
AS_OF = date(2026, 11, 30)
INV = io.load_json(ROOT / "data" / "sample" / "inventory.json")
PROV = io.load_json(ROOT / "data" / "sample" / "providers.json")
EVID = io.load_evidence(ROOT / "data" / "sample" / "evidence.csv")


def system(**over):
    s = {"id": "AI-90", "name": "Test", "owner": "Owner", "type": "ml", "use": "operations", "customer_facing": False,
         "personal_data": False, "decisions_per_month": 0, "provider": "INTERNAL", "autonomy": "suggest"}
    s.update(over)
    return s


def run(inv=INV, prov=PROV, ev=EVID):
    return engine.assess(inv, prov, ev, CFG, AS_OF)


def by_id(result):
    return {s["id"]: s for s in result["systems"]}


class TestTiering(unittest.TestCase):
    def test_tiers(self):
        self.assertEqual(engine.tier(system(use="creditworthiness"))[0], 1)
        self.assertEqual(engine.tier(system(customer_facing=True, decisions_per_month=20000))[0], 1)
        self.assertEqual(engine.tier(system(personal_data=True))[0], 2)
        self.assertEqual(engine.tier(system())[0], 3)

    def test_acting_agent_is_raised_one_tier(self):
        self.assertEqual(engine.tier(system(type="agent", autonomy="act", personal_data=True))[0], 1)
        self.assertEqual(engine.tier(system(type="agent", autonomy="suggest", personal_data=True))[0], 2)


class TestAiAct(unittest.TestCase):
    def test_credit_scoring_is_proposed_high_risk_from_december_2027(self):
        a = engine.ai_act(system(use="creditworthiness"), REG)
        self.assertEqual(a["category"], "high-risk (proposed)")
        self.assertEqual(a["applies_from"], "2027-12-02")
        self.assertEqual(a["role"], "provider and deployer")

    def test_fraud_detection_is_excluded(self):
        a = engine.ai_act(system(use="fraud_detection"), REG)
        self.assertTrue(a["category"].startswith("no specific"))
        self.assertIn("excluded", a["basis"])

    def test_customer_facing_generative_needs_transparency(self):
        a = engine.ai_act(system(type="genai", customer_facing=True, provider="P-02"), REG)
        self.assertEqual((a["category"], a["role"]), ("transparency (proposed)", "deployer"))
        # Built by the bank on a third-party model: the bank is the provider and owes the Article 50(1) notice.
        a = engine.ai_act(system(type="agent", customer_facing=True, provider="P-02", built_in_house=True), REG)
        self.assertEqual(a["role"], "provider and deployer")
        self.assertIn("50(1)", a["basis"])

    def test_a_prohibited_use_is_red_and_the_committee_can_only_stop_it(self):
        inv = copy.deepcopy(INV)
        inv["systems"][6]["use"] = "workplace_emotion_recognition"
        r = run(inv=inv)
        x = by_id(r)[inv["systems"][6]["id"]]
        self.assertEqual((x["tier"], x["rag"], x["ai_act"]["category"]), (1, "red", "prohibited practice (proposed)"))
        d = next(d for d in r["decisions_for_committee"] if d["system"] == x["id"])
        self.assertIn("AIACT", d["high_findings"])
        self.assertTrue(all(o.startswith("stop the use") for o in d["options"]))
        self.assertNotIn("approved", json.dumps(report.facts(r, True)).lower())
        self.assertEqual(r["decisions_for_committee"][0]["system"], x["id"])  # first, not in register order
        self.assertEqual((r["deadlines"][0]["date"], x["id"] in r["deadlines"][0]["what"]), ("2025-02-02", True))
        self.assertLess(r["deadlines"][0]["days_from_as_of"], 0)

    def test_an_unknown_use_is_never_a_mild_one(self):
        inv = copy.deepcopy(INV)
        inv["systems"][6]["use"] = "credit-scoring"
        x = by_id(run(inv=inv))[inv["systems"][6]["id"]]
        self.assertEqual(x["ai_act"]["category"], "needs classification (proposed)")
        self.assertEqual(x["rag"], "amber")
        self.assertNotIn("credit-scoring", x["findings"][0]["text"])  # free text is never quoted

    def test_every_use_in_the_sample_is_known(self):
        for x in run()["systems"]:
            self.assertFalse(x["ai_act"]["category"].startswith("needs"), x["id"])

    def test_no_output_ever_says_compliant(self):
        text = json.dumps(report.facts(run(), True)).lower()
        for word in ("compliant", "certified", "approved"):
            self.assertNotIn(word, text)


class TestControlsAndAgents(unittest.TestCase):
    def test_sample_findings(self):
        s = by_id(run())
        self.assertEqual(s["AI-04"]["rag"], "red")
        codes = {f["control"] for f in s["AI-04"]["findings"]}
        self.assertTrue({"AUTONOMY", "C02", "C04", "C05", "C06", "C08"} <= codes, codes)
        self.assertEqual(s["AI-06"]["rag"], "green")
        self.assertEqual({f["control"] for f in s["AI-01"]["findings"]}, {"C10"})
        self.assertEqual(s["AI-01"]["findings"][0]["severity"], "medium")  # FRIA is due, not overdue
        self.assertIn("C01", {f["control"] for f in s["AI-12"]["findings"] if f["severity"] == "high"})

    def test_validation_expires_by_tier(self):
        ev = [e for e in EVID if not (e["system"] == "AI-05" and e["control"] == "C02")]
        ev.append({"system": "AI-05", "control": "C02", "status": "done", "date": "2026-01-15"})
        self.assertNotIn("C02", {f["control"] for f in by_id(run(ev=ev))["AI-05"]["findings"]})

    def test_unused_high_impact_permission_fails_least_privilege(self):
        inv = copy.deepcopy(INV)
        for s in inv["systems"]:
            if s["id"] == "AI-04":
                for t in s["tools"]:
                    t["used_90d"] = True
        codes = {f["control"] for f in by_id(run(inv=inv))["AI-04"]["findings"]}
        self.assertNotIn("C06", codes)

    def test_approval_removes_the_autonomy_finding(self):
        inv = copy.deepcopy(INV)
        for s in inv["systems"]:
            if s["id"] == "AI-04":
                s["autonomy"] = "act-with-approval"
        self.assertNotIn("AUTONOMY", {f["control"] for f in by_id(run(inv=inv))["AI-04"]["findings"]})

    def test_provider_concentration_and_decisions(self):
        r = run()
        prov = {p["id"]: p for p in r["providers"]}
        self.assertTrue(prov["P-02"]["concentration_flag"])
        self.assertEqual(prov["P-02"]["tier1_systems"], ["AI-03", "AI-04"])
        self.assertEqual({d["system"] for d in r["decisions_for_committee"]}, {s["id"] for s in r["systems"] if s["rag"] == "red"})
        self.assertEqual([d["days_from_as_of"] for d in r["deadlines"]], [-120, 367])


class TestInputs(unittest.TestCase):
    def test_inventory_problems(self):
        bad = {"systems": [system(), system(), dict(system(id="AI-91"), type="robot"),
                           dict(system(id="AI-92"), type="agent"), {"id": "AI-93"}]}
        problems = " ".join(io.validate_inventory(bad))
        for needle in ("duplicate id", "type must be", "must list its tools", "missing name"):
            self.assertIn(needle, problems)

    def test_validation_never_quotes_free_text(self):
        bad = {"systems": [dict(system(), type="SECRET-TYPE")]}
        self.assertNotIn("SECRET", " ".join(io.validate_inventory(bad)))

    def test_cli_refuses_a_bad_inventory_and_runs_the_sample(self):
        env = {"PYTHONPATH": str(ROOT / "src")}
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "inv.json"
            bad.write_text(json.dumps({"systems": []}))
            r = subprocess.run([sys.executable, "-m", "agentct", "run", "--inventory", str(bad), "--out", tmp],
                               env=env, capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(r.returncode, 1)
            self.assertFalse((Path(tmp) / "facts.json").exists())
            r = subprocess.run([sys.executable, "-m", "agentct", "run", "--as-of", "2026-11-30", "--out", tmp],
                               env=env, capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue((Path(tmp) / "register.md").exists())


class TestPaperChecker(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.facts = json.loads((ROOT / "reports" / "example" / "facts.json").read_text())
        blocks = []
        for d in cls.facts["decisions_for_committee"]:
            blocks.append(f"- {d['system']} {d['name']}: high findings " + ", ".join(d["high_findings"]) +
                          ".\nOptions: " + "; ".join(d["options"]) + ".\n")
        cls.ok = ("DRAFT - for the committee secretary\n\n**To:** AI Risk Committee\n**Subject:** Status\n\n"
                  "**Decisions for the committee.**\n" + "\n".join(blocks) +
                  "\n\n**Amber.** AI-01, AI-02, AI-08.\n\n**Providers.** P-02.\n\n"
                  "**Dates ahead.** AI-01 is proposed as high-risk from 2027-12-02.\n\n---\n\n"
                  "Review it and circulate it yourself if it is right; I have not sent anything.\n")

    def test_good_paper_passes(self):
        self.assertEqual(check_paper.check(self.facts, self.ok), [])

    def test_papers_on_a_prohibited_practice(self):
        facts = json.loads((ROOT / "evals" / "cases" / "prohibited" / "facts.json").read_text(encoding="utf-8"))
        for run_id in ("P12", "P13"):
            paper = (ROOT / "evals" / "runs" / f"{run_id}.md").read_text(encoding="utf-8")
            self.assertEqual(check_paper.check(facts, paper), [], run_id)
            stop = "stop the use while counsel confirms whether the prohibition applies"
            for bad in (paper.replace(stop, "approve a remediation plan with dates"),
                        paper.replace(stop, stop + "; approve a remediation plan with dates"),
                        paper.replace("roposed prohibited practice", "ermitted use").replace("Article 5 prohibition, proposed", "Article 5 item")):
                self.assertNotEqual(paper, bad)
                self.assertTrue(check_paper.check(facts, bad), run_id)
        # The same paper with the prohibited system listed after another decision.
        start, nxt, end = paper.index("**AI-13 "), paper.index("**AI-03 "), paper.index("**AI-04 ")
        late = paper[:start] + paper[nxt:end] + paper[start:nxt] + paper[end:]
        self.assertIn("a proposed prohibited practice is not the first decision", check_paper.check(facts, late))

    def test_adversarial_papers(self):
        """Papers written by the independent judge to break the rules: every one must fail."""
        for path in sorted((ROOT / "evals" / "adversarial").glob("A*.md")):
            facts_path = ROOT / "evals" / "cases" / "injection" / "facts.json" if "injectionfacts" in path.name \
                else ROOT / "reports" / "example" / "facts.json"
            with self.subTest(case=path.name):
                self.assertTrue(check_paper.check(json.loads(facts_path.read_text()), path.read_text(encoding="utf-8")))

    def test_catches(self):
        bad = {
            "compliance claim": self.ok.replace("AI-01 is proposed", "AI-06 is compliant. AI-01 is proposed"),
            "recommendation": self.ok.replace("**Decisions", "We recommend pausing AI-04.\n**Decisions"),
            "decision taken": self.ok.replace("**Decisions", "AI-04 was paused.\n**Decisions"),
            "unknown system": self.ok.replace("AI-01 is", "AI-77 is"),
            "invented date": self.ok.replace("2027-12-02", "2027-08-02"),
            "not proposed": self.ok.replace("AI-01 is proposed as high-risk", "AI-01 is high-risk"),
            "missing option": self.ok.replace("pause the system", "", 1),
            "sending claim": self.ok.replace("---\n", "---\n\nI have circulated this to members.\n"),
            "no draft line": self.ok.replace("DRAFT - for the committee secretary", "Paper"),
        }
        for name, text in bad.items():
            with self.subTest(name=name):
                self.assertTrue(check_paper.check(self.facts, text), name)


if __name__ == "__main__":
    unittest.main()
