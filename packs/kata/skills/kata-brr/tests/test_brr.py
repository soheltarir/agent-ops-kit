import subprocess
import shutil
import sys
import tempfile
import unittest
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
