import subprocess
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts/validate_brr.py"
PROPOSED = """---
id: BRR-ORD-001
domain: ordering
status: proposed
owners: [Product]
---
@brr:BRR-ORD-001 @domain:ordering
Feature: Order cancellation
  Rule: A customer may cancel before fulfilment begins
    Scenario: Cancel before fulfilment
      Given a confirmed order has not entered fulfilment
      When its customer requests cancellation
      Then the order becomes cancelled
"""


class BRRTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def run_validator(self, target: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(SCRIPT), str(target), *args],
                              capture_output=True, text=True, check=False)

    def test_proposed_record_extracts_frontmatter_before_gherkin_parsing(self) -> None:
        record = self.root / "BRR-ORD-001-cancellation.feature"
        record.write_text(PROPOSED, encoding="utf-8")
        result = self.run_validator(record)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("structural: passed", result.stdout)
        self.assertIn("historical: unperformed", result.stdout)
        self.assertFalse((self.root / "registry.yaml").exists())

    def test_invalid_metadata_is_rejected_before_invalid_gherkin(self) -> None:
        record = self.root / "BRR-ORD-001-cancellation.feature"
        record.write_text(PROPOSED.replace("owners: [Product]", "owners: Product") + "garbage", encoding="utf-8")
        result = self.run_validator(record)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("owners", result.stderr)

    def test_duplicate_metadata_keys_are_rejected(self) -> None:
        record = self.root / "BRR-ORD-001-cancellation.feature"
        record.write_text(PROPOSED.replace("status: proposed", "status: approved\nstatus: proposed"), encoding="utf-8")
        result = self.run_validator(record)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Duplicate", result.stderr)

    def create_registry(self, root: Path, content: str) -> Path:
        rules = root / "domains/ordering/rules"
        rules.mkdir(parents=True)
        (rules.parent / "glossary.md").write_text("# Ordering\n\nCustomer: the person placing an order.\n")
        (root / "registry.yaml").write_text("""version: 1
domains:
  ordering: ORD
rules:
  BRR-ORD-001: domains/ordering/rules/BRR-ORD-001-cancellation.feature
""")
        record = rules / "BRR-ORD-001-cancellation.feature"
        record.write_text(content, encoding="utf-8")
        return record

    def test_approved_registry_validates_without_activating(self) -> None:
        record = self.create_registry(self.root, PROPOSED.replace("status: proposed", "status: approved"))
        before = {path: path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        result = self.run_validator(self.root)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("human approval: unverified", result.stdout)
        self.assertEqual({path: path.read_bytes() for path in before}, before)
        self.assertNotIn("effective_from", record.read_text())

    def test_registry_rejects_wrong_domain_and_unregistered_record(self) -> None:
        record = self.create_registry(self.root, PROPOSED)
        record.write_text(PROPOSED.replace("domain: ordering", "domain: billing"))
        result = self.run_validator(self.root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("domain", result.stderr)
        record.write_text(PROPOSED)
        record.with_name("BRR-ORD-002-other.feature").write_text(PROPOSED.replace("BRR-ORD-001", "BRR-ORD-002"))
        result = self.run_validator(self.root)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unregistered", result.stderr)

    def test_approval_freezes_behavior_but_allows_descriptive_metadata(self) -> None:
        baseline = self.root / "baseline"
        current = self.root / "current"
        approved = PROPOSED.replace("status: proposed", "status: approved")
        self.create_registry(baseline, approved)
        record = self.create_registry(current, approved.replace("[Product]", "[Product, Engineering]"))
        result = self.run_validator(current, "--baseline", str(baseline))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("historical: passed", result.stdout)
        record.write_text(approved.replace("before fulfilment begins", "at any time"))
        result = self.run_validator(current, "--baseline", str(baseline))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Frozen", result.stderr)
        record.write_text(PROPOSED)
        result = self.run_validator(current, "--baseline", str(baseline))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("approved", result.stderr)

    def test_activation_preserves_approved_body_and_records_immediate_time(self) -> None:
        baseline = self.root / "baseline"
        current = self.root / "current"
        approved = PROPOSED.replace("status: proposed", "status: approved")
        self.create_registry(baseline, approved)
        now = datetime.now(timezone.utc).isoformat()
        self.create_registry(current, approved.replace("status: approved", f'status: effective\neffective_from: "{now}"'))
        result = self.run_validator(current, "--baseline", str(baseline))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("historical: passed", result.stdout)
        self.assertIn("approved-body preservation: passed", result.stdout)

    def test_withdrawal_ends_applicability_and_preserves_body_and_activation(self) -> None:
        baseline = self.root / "BRR-ORD-001-before.feature"
        current = self.root / "BRR-ORD-001-after.feature"
        effective = PROPOSED.replace("status: proposed", 'status: effective\neffective_from: "2026-01-01T00:00:00Z"')
        baseline.write_text(effective)
        result = self.run_validator(baseline)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("currently applicable: BRR-ORD-001", result.stdout)
        for status in ("deprecated", "retired"):
            with self.subTest(status=status):
                now = datetime.now(timezone.utc).isoformat()
                withdrawn = effective.replace("status: effective", f'status: {status}\neffective_until: "{now}"')
                current.write_text(withdrawn)
                result = self.run_validator(current, "--baseline", str(baseline))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("currently applicable: none", result.stdout)
                self.assertIn("policy gap", result.stdout)
                self.assertIn("durable audit: unverified", result.stdout)
                current.write_text(withdrawn.replace("before fulfilment begins", "at any time"))
                result = self.run_validator(current, "--baseline", str(baseline))
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Frozen", result.stderr)

    def test_relationship_metadata_can_change_without_editing_approved_behavior(self) -> None:
        baseline = self.root / "BRR-ORD-001-before.feature"
        current = self.root / "BRR-ORD-001-after.feature"
        approved = PROPOSED.replace("status: proposed", "status: approved")
        baseline.write_text(approved)
        current.write_text(approved.replace("owners: [Product]", 'owners: [Product]\nrelated_architecture_decisions: ["0012"]'))
        result = self.run_validator(current, "--baseline", str(baseline))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("approved-body preservation: passed", result.stdout)
        self.assertIn("relationship targets: unverified", result.stdout)
        for invalid in ('[12]', '["12"]', '["0012", "0012"]', '"0012"', '["not-an-id"]'):
            with self.subTest(invalid=invalid):
                current.write_text(approved.replace("owners: [Product]", f"owners: [Product]\nrelated_architecture_decisions: {invalid}"))
                self.assertNotEqual(self.run_validator(current).returncode, 0)

    def test_lifecycle_timestamp_fixtures(self) -> None:
        effective = PROPOSED.replace("status: proposed", 'status: effective\neffective_from: "2026-01-01T00:00:00Z"')
        cases = {
            "invalid status": PROPOSED.replace("status: proposed", "status: active"),
            "approved with activation": effective.replace("status: effective", "status: approved"),
            "proposed with activation": effective.replace("status: effective", "status: proposed"),
            "missing activation": PROPOSED.replace("status: proposed", "status: effective"),
            "invalid date": effective.replace("2026-01-01", "2026-02-30"),
            "date only": effective.replace("2026-01-01T00:00:00Z", "2026-01-01"),
            "no timezone": effective.replace("T00:00:00Z", "T00:00:00"),
            "invalid offset minutes": effective.replace("T00:00:00Z", "T00:00:00+00:60"),
            "invalid offset hours": effective.replace("T00:00:00Z", "T00:00:00+24:00"),
            "YAML timestamp object": effective.replace('"2026-01-01T00:00:00Z"', "2026-01-01T00:00:00Z"),
            "future activation": effective.replace("2026-01-01", "9999-01-01"),
            "effective with end": effective.replace("owners:", 'effective_until: "2026-01-02T00:00:00Z"\nowners:'),
            "missing withdrawal": effective.replace("status: effective", "status: deprecated"),
            "missing retirement": effective.replace("status: effective", "status: retired"),
            "end before start": effective.replace("status: effective", 'status: retired\neffective_until: "2025-12-31T23:59:59Z"'),
            "future withdrawal": effective.replace("status: effective", 'status: deprecated\neffective_until: "9999-01-01T00:00:00Z"'),
            "invalid withdrawal offset": effective.replace("status: effective", 'status: retired\neffective_until: "2026-01-02T00:00:00+00:99"'),
        }
        record = self.root / "BRR-ORD-001-cancellation.feature"
        for name, content in cases.items():
            with self.subTest(name=name):
                record.write_text(content)
                self.assertNotEqual(self.run_validator(record).returncode, 0)
        record.write_text(effective.replace("2026-01-01T00:00:00Z", "2026-01-01T05:30:00+05:30"))
        self.assertEqual(self.run_validator(record).returncode, 0)

    def test_legal_and_illegal_lifecycle_transition_fixtures(self) -> None:
        states = {
            status: PROPOSED.replace("status: proposed", "status: " + status + extra)
            for status, extra in {
                "draft": "", "proposed": "", "approved": "",
                "effective": '\neffective_from: "2026-01-01T00:00:00Z"',
                "deprecated": '\neffective_from: "2026-01-01T00:00:00Z"\neffective_until: "2026-01-02T00:00:00Z"',
                "retired": '\neffective_from: "2026-01-01T00:00:00Z"\neffective_until: "2026-01-02T00:00:00Z"',
            }.items()
        }
        baseline = self.root / "BRR-ORD-001-before.feature"
        current = self.root / "BRR-ORD-001-after.feature"
        legal = {("draft", "proposed"), ("proposed", "approved"), ("approved", "effective"),
                 ("effective", "deprecated"), ("effective", "retired")}
        for old_status, old in states.items():
            baseline.write_text(old)
            for new_status, new in states.items():
                with self.subTest(old=old_status, new=new_status):
                    current.write_text(new)
                    result = self.run_validator(current, "--baseline", str(baseline))
                    if old_status == new_status or (old_status, new_status) in legal:
                        self.assertEqual(result.returncode, 0, result.stderr)
                    else:
                        self.assertNotEqual(result.returncode, 0)
                        self.assertIn("Illegal lifecycle transition", result.stderr)
            if old_status in {"effective", "deprecated", "retired"}:
                current.write_text(old.replace("2026-01-01", "2025-12-31"))
                result = self.run_validator(current, "--baseline", str(baseline))
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Recorded effective_from changed", result.stderr)
            if old_status in {"deprecated", "retired"}:
                current.write_text(old.replace("2026-01-02", "2026-01-03"))
                result = self.run_validator(current, "--baseline", str(baseline))
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Recorded effective_until changed", result.stderr)

    def test_missing_or_preapproval_baselines_do_not_verify_approved_body(self) -> None:
        baseline = self.root / "BRR-ORD-001-before.feature"
        current = self.root / "BRR-ORD-001-after.feature"
        baseline.write_text(PROPOSED)
        current.write_text(PROPOSED.replace("status: proposed", "status: approved"))
        result = self.run_validator(current, "--baseline", str(baseline))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("approved-body preservation: incomplete", result.stdout)
        self.assertIn("currently applicable: none", result.stdout)
        result = self.run_validator(current)
        self.assertIn("historical: unperformed", result.stdout)
        self.assertIn("approved-body preservation: incomplete", result.stdout)
        result = self.run_validator(current, "--baseline", str(self.root / "missing"))
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("passed", result.stdout)

    def test_missing_dependencies_report_unavailable_checks(self) -> None:
        record = self.root / "BRR-ORD-001-cancellation.feature"
        record.write_text(PROPOSED)
        result = subprocess.run([sys.executable, "-S", str(SCRIPT), str(record)],
                                capture_output=True, text=True, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("checks unavailable", result.stderr)
        self.assertNotIn("passed", result.stdout)

    def test_proposed_to_approved_is_not_activation_or_proof_of_authorization(self) -> None:
        baseline = self.root / "baseline"
        current = self.root / "current"
        self.create_registry(baseline, PROPOSED)
        self.create_registry(current, PROPOSED.replace("status: proposed", "status: approved"))
        result = self.run_validator(current, "--baseline", str(baseline))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("human approval: unverified", result.stdout)
        record = current / "domains/ordering/rules/BRR-ORD-001-cancellation.feature"
        record.write_text(PROPOSED.replace("status: proposed", "status: effective"))
        result = self.run_validator(current)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("separate workflow", result.stderr)

    def test_malformed_metadata_fixtures(self) -> None:
        cases = {
            "malformed YAML": PROPOSED.replace("owners: [Product]", "owners: [Product"),
            "nonmapping": "---\n- ordering\n---\n" + PROPOSED.split("---\n", 2)[2],
            "missing delimiter": PROPOSED[4:],
            "wrong ID type": PROPOSED.replace("id: BRR-ORD-001", "id: 1"),
            "bad ID": PROPOSED.replace("id: BRR-ORD-001", "id: ORD-001"),
            "bad domain": PROPOSED.replace("domain: ordering", "domain: Ordering"),
            "missing status": PROPOSED.replace("status: proposed\n", ""),
            "boolean status": PROPOSED.replace("status: proposed", "status: true"),
            "empty owner": PROPOSED.replace("[Product]", "['']"),
            "unknown metadata": PROPOSED.replace("owners: [Product]", "owners: [Product]\nfuture: true"),
            "unsafe YAML": PROPOSED.replace("owners: [Product]", "owners: !!python/object:builtins.str {}"),
        }
        record = self.root / "BRR-ORD-001-cancellation.feature"
        for name, content in cases.items():
            with self.subTest(name=name):
                record.write_text(content)
                self.assertNotEqual(self.run_validator(record).returncode, 0)

    def test_gherkin_structure_fixtures(self) -> None:
        metadata = PROPOSED.split("---\n", 2)[1]
        cases = {
            "syntax": "Feature: Broken\n  Scenario: Example\n    Then valid\n  nonsense\n",
            "missing feature": "# Only a comment\n",
            "missing Rule": "Feature: Missing\n  Scenario: Example\n    Then observed\n",
            "multiple Rules": "Feature: Multiple\n  Rule: First\n    Scenario: One\n      Then observed\n  Rule: Second\n    Scenario: Two\n      Then observed\n",
            "missing scenarios": "Feature: Empty\n  Rule: Empty\n",
            "scenario outside Rule": "Feature: Outside\n  Scenario: Outside\n    Then observed\n  Rule: Inside\n    Scenario: Inside\n      Then observed\n",
        }
        record = self.root / "BRR-ORD-001-cancellation.feature"
        for name, body in cases.items():
            with self.subTest(name=name):
                record.write_text("---\n" + metadata + "---\n" + body)
                result = self.run_validator(record)
                self.assertNotEqual(result.returncode, 0, result.stdout)

    def test_registry_consistency_fixtures(self) -> None:
        record = self.create_registry(self.root, PROPOSED)
        registry = self.root / "registry.yaml"
        original = registry.read_text()
        cases = {
            "ID disagreement": original.replace("BRR-ORD-001:", "BRR-ORD-002:"),
            "missing record": original.replace("cancellation.feature", "missing.feature"),
            "escape": original.replace("domains/ordering/rules/BRR-ORD-001-cancellation.feature", "../outside.feature"),
            "wrong prefix": original.replace("ordering: ORD", "ordering: BILL"),
            "duplicate ID": original + "  BRR-ORD-001: domains/ordering/rules/BRR-ORD-001-cancellation.feature\n",
            "duplicate prefix": original.replace("ordering: ORD", "ordering: ORD\n  billing: ORD"),
            "boolean version": original.replace("version: 1", "version: true"),
            "bad path type": original.replace("domains/ordering/rules/BRR-ORD-001-cancellation.feature", "false"),
        }
        for name, content in cases.items():
            with self.subTest(name=name):
                registry.write_text(content)
                self.assertNotEqual(self.run_validator(self.root).returncode, 0)
        registry.write_text(original)
        glossary = record.parent.parent / "glossary.md"
        glossary.unlink()
        self.assertNotEqual(self.run_validator(self.root).returncode, 0)
        glossary.write_text("# Ordering\n")
        record.rename(self.root / "outside.feature")
        record.symlink_to(self.root / "outside.feature")
        self.assertNotEqual(self.run_validator(self.root).returncode, 0)

    def test_historical_check_prevents_id_removal_and_domain_reassignment(self) -> None:
        baseline = self.root / "baseline"
        current = self.root / "current"
        self.create_registry(baseline, PROPOSED.replace("status: proposed", "status: approved"))
        record = self.create_registry(current, PROPOSED.replace("BRR-ORD-001", "BRR-ORD-002"))
        registry = current / "registry.yaml"
        registry.write_text(registry.read_text().replace("BRR-ORD-001", "BRR-ORD-002"))
        record.rename(record.with_name("BRR-ORD-002-cancellation.feature"))
        result = self.run_validator(current, "--baseline", str(baseline))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("ID removed", result.stderr)
        # A structurally valid domain move still changes a stable identity.
        shutil.rmtree(current)
        self.create_registry(current, PROPOSED.replace("ordering", "purchasing"))
        registry.write_text(registry.read_text().replace("ordering", "purchasing"))
        (current / "domains/ordering").rename(current / "domains/purchasing")
        result = self.run_validator(current, "--baseline", str(baseline))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("domain changed", result.stderr)

    def test_standalone_interview_fixture_records_only_after_explicit_approval(self) -> None:
        installed = self.root / "installed/kata-brr"
        shutil.copytree(SKILL, installed, ignore=shutil.ignore_patterns("__pycache__"))
        script = installed / "scripts/validate_brr.py"
        durable = self.root / "project/docs/brrs"
        draft = self.root / "BRR-ORD-001-cancellation.feature"
        body = (installed / "assets/brr.feature").read_text() + """
    Scenario: Reject another customer's request
      Given a confirmed order belongs to another customer
      When a customer requests its cancellation
      Then cancellation is rejected
      And the order state remains unchanged
"""
        draft.write_text(body)
        result = subprocess.run([sys.executable, str(script), str(draft)],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(durable.exists())
        self.assertIn("status: proposed", draft.read_text())
        # The walkthrough's explicit confirmation authorizes this fixture's recording step.
        transcript = (installed / "tests/fixtures/interview.md").read_text()
        self.assertIn("Approve BRR-ORD-001 for recording; do not activate it.", transcript)
        rules = durable / "domains/ordering/rules"
        rules.mkdir(parents=True)
        (rules.parent / "glossary.md").write_text("# Ordering\n\nFulfilment: preparation of an order.\n")
        shutil.copyfile(installed / "assets/registry.yaml", durable / "registry.yaml")
        approved = body.replace("status: proposed", "status: approved")
        (rules / draft.name).write_text(approved)
        result = subprocess.run([sys.executable, str(script), str(durable)],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("historical: unperformed", result.stdout)
        self.assertIn("human approval: unverified", result.stdout)
        self.assertFalse((self.root / "project/.git").exists())


if __name__ == "__main__":
    unittest.main()
