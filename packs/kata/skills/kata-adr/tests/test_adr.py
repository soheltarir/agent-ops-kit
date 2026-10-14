import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts/validate_adr.py"
PROPOSAL = '''---
id: "0001"
status: proposed
date: "2026-10-14"
---
# Keep decision records in Git

## Context and Problem Statement
Architecture reasoning must survive delivery.

## Decision Drivers
* Offline access and reviewable history.

## Considered Options
* Markdown in Git
* Hosted decision service

## Decision Outcome
Chosen option: Markdown in Git, because it shares the code review workflow.

### Consequences
* Good: portable reasoning.
* Bad: the team must maintain links.
'''


class ADRTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.adrs = self.root / "docs/adr"

    def run_tool(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(SCRIPT), *args],
                              capture_output=True, text=True, check=False)

    def record(self, content: str = PROPOSAL, name: str = "0001-git.md") -> Path:
        self.adrs.mkdir(parents=True, exist_ok=True)
        path = self.adrs / name
        path.write_text(content, encoding="utf-8")
        return path

    def test_valid_and_incomplete_proposals_pass_without_claiming_acceptance(self) -> None:
        path = self.record()
        before = path.read_bytes()
        result = self.run_tool("validate", str(self.adrs))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("structural: passed", result.stdout)
        self.assertIn("historical: unperformed", result.stdout)
        self.assertIn("human authorization: unverified", result.stdout)
        self.assertEqual(path.read_bytes(), before)
        path.write_text(PROPOSAL.replace(
            "Chosen option: Markdown in Git, because it shares the code review workflow.",
            "Unresolved: the human has not selected an option."))
        result = self.run_tool("validate", str(path))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_malformed_metadata_and_missing_sections_fail(self) -> None:
        cases = {
            "malformed YAML": PROPOSAL.replace("status: proposed", "status: [proposed"),
            "duplicate keys": PROPOSAL.replace("status: proposed", "status: rejected\nstatus: proposed"),
            "nonmapping": "---\n- proposed\n---\n" + PROPOSAL.split("---\n", 2)[2],
            "unsafe YAML": PROPOSAL.replace("status: proposed", "status: !!python/object:builtins.str {}"),
            "missing metadata": PROPOSAL.replace('date: "2026-10-14"\n', ""),
            "numeric ID": PROPOSAL.replace('id: "0001"', "id: 1"),
            "unquoted string ID": PROPOSAL.replace('id: "0001"', "id: 0008"),
            "short ID": PROPOSAL.replace('id: "0001"', 'id: "001"'),
            "timestamp date": PROPOSAL.replace('date: "2026-10-14"', 'date: 2026-10-14'),
            "invalid date": PROPOSAL.replace("2026-10-14", "2026-02-30"),
            "boolean status": PROPOSAL.replace("status: proposed", "status: true"),
            "unknown status": PROPOSAL.replace("status: proposed", "status: approved"),
            "unknown field": PROPOSAL.replace("status: proposed", "status: proposed\nowner: Product"),
            "decision-makers type": PROPOSAL.replace("status: proposed", "status: proposed\ndecision-makers: Product"),
            "relationship type": PROPOSAL.replace("status: proposed", "status: proposed\nrelated_adrs: 2"),
            "relationship ID type": PROPOSAL.replace("status: proposed", "status: proposed\nrelated_adrs: [2]"),
            "missing section": PROPOSAL.replace("### Consequences", "### Discussion"),
            "fenced section": PROPOSAL.replace("### Consequences", "```markdown\n### Consequences\n```"),
        }
        path = self.record()
        for name, content in cases.items():
            with self.subTest(name=name):
                path.write_text(content)
                self.assertNotEqual(self.run_tool("validate", str(path)).returncode, 0)

    def test_duplicate_numeric_id_and_filename_disagreement_fail(self) -> None:
        path = self.record()
        self.record(PROPOSAL.replace('"0001"', '"00001"'), "00001-other.md")
        result = self.run_tool("validate", str(self.adrs))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Duplicate ADR ID", result.stderr)
        path.write_text(PROPOSAL.replace('"0001"', '"0002"'))
        result = self.run_tool("validate", str(path))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Filename", result.stderr)

    def test_related_adrs_and_available_brr_targets_are_checked(self) -> None:
        path = self.record(PROPOSAL.replace("status: proposed", '''status: proposed
related_adrs: ["0002"]
related_business_rules: [BRR-ORD-001]'''))
        result = self.run_tool("validate", str(self.adrs))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Missing ADR", result.stderr)
        self.record(PROPOSAL.replace('"0001"', '"0002"'), "0002-other.md")
        result = self.run_tool("validate", str(path))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("BRR-ORD-001", result.stdout)
        self.assertIn("unverified", result.stdout)
        brrs = self.root / "docs/brrs"
        rules = brrs / "domains/ordering/rules"
        rules.mkdir(parents=True)
        (brrs / "registry.yaml").write_text('''version: 1
domains: {ordering: ORD}
rules:
  BRR-ORD-001: domains/ordering/rules/BRR-ORD-001-example.feature
''')
        supporting = rules / "BRR-ORD-001-example.feature"
        supporting.write_text("---\nid: BRR-ORD-001\n---\nFeature: Example\n")
        before = supporting.read_bytes()
        result = self.run_tool("validate", str(self.adrs), "--brr-root", str(brrs))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("BRR targets: verified", result.stdout)
        self.assertEqual(supporting.read_bytes(), before)
        supporting.write_text("---\nid: BRR-ORD-002\n---\nFeature: Example\n")
        result = self.run_tool("validate", str(self.adrs), "--brr-root", str(brrs))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("BRR ID", result.stderr)
        (brrs / "registry.yaml").write_text("rules: {BRR-ORD-001: ../outside.feature}\n")
        self.assertNotEqual(self.run_tool("validate", str(self.adrs), "--brr-root", str(brrs)).returncode, 0)

    def test_archives_and_migration_reports_are_outside_canonical_validation(self) -> None:
        self.record()
        archive = self.adrs / "archive"
        archive.mkdir()
        (archive / "0001-git.md").write_text("Exact legacy bytes, not kata metadata")
        (self.adrs / "adr-migration.md").write_text("# Pending mapping, not an ADR\n")
        result = self.run_tool("validate", str(self.adrs))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((archive / "0001-git.md").read_text(), "Exact legacy bytes, not kata metadata")

    def test_missing_root_remains_lazy_and_symlink_records_fail(self) -> None:
        result = self.run_tool("validate", str(self.adrs))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("no ADR records", result.stdout)
        self.assertFalse(self.adrs.exists())
        path = self.record()
        path.rename(self.root / "outside.md")
        path.symlink_to(self.root / "outside.md")
        self.assertNotEqual(self.run_tool("validate", str(self.adrs)).returncode, 0)

    def test_allocation_reserves_current_legacy_and_pending_migration_ids_without_setup(self) -> None:
        result = self.run_tool("allocate", str(self.root))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["next_id"], "0001")
        self.assertFalse(self.adrs.exists())
        self.record()
        legacy = self.root / "decisions"
        legacy.mkdir()
        (legacy / "7-hosted-service.md").write_text("# Legacy, conversion pending\n")
        model = self.root / "models"
        model.mkdir()
        (model / "index.yaml").write_text('decisions: {"0010": decision.md}\n')
        mapping = self.root / "docs/agents/adr-migration.md"
        mapping.parent.mkdir()
        mapping.write_text('''# Conversion pending
```yaml
mappings:
  - source: decisions/7-hosted-service.md
    target: docs/adr/0012-hosted-service.md
```
''')
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        result = self.run_tool("allocate", str(self.root))
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["next_id"], "0013")
        self.assertEqual(report["reserved_ids"], ["0001", "0007", "0010", "0012"])
        self.assertEqual(report["conversion"], "pending")
        self.assertIn("unavailable", report["history"])
        self.assertEqual({p: p.read_bytes() for p in before}, before)
        self.assertFalse((self.root / "docs/agents/kata.md").exists())

    def git(self, *args: str) -> str:
        result = subprocess.run(["git", "-C", str(self.root), *args],
                                capture_output=True, text=True, check=True)
        return result.stdout

    def commit(self, message: str) -> None:
        self.git("add", ".")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-m", message)

    def test_allocation_never_reuses_deleted_committed_ids(self) -> None:
        self.git("init")
        path = self.record(PROPOSAL.replace('"0001"', '"0018"'), "0018-retired.md")
        self.commit("Record proposal")
        path.unlink()
        self.commit("Remove record for allocation regression fixture")
        result = self.run_tool("allocate", str(self.root))
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["next_id"], "0019")
        self.assertIn("scanned", report["history"])
        # Recommendations have no side effects and do not create a registry.
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertFalse((self.adrs / "registry.yaml").exists())

    def test_allocation_rejects_duplicate_current_ids_and_bad_migration_reservations(self) -> None:
        self.record()
        duplicate = self.record(PROPOSAL, "0001-other.md")
        self.assertNotEqual(self.run_tool("allocate", str(self.root)).returncode, 0)
        duplicate.unlink()
        mapping = self.root / "mapping.yaml"
        cases = {
            "duplicate reservation": '''mappings:
  - {source: old/a.md, target: docs/adr/0012-a.md}
  - {source: old/b.md, target: docs/adr/00012-b.md}
''',
            "wrong type": "mappings: pending\n",
            "bad target": "mappings: [{source: old/a.md, target: ../0012-escape.md}]\n",
            "collision": "mappings: [{source: old/a.md, target: docs/adr/0001-different.md}]\n",
        }
        for name, content in cases.items():
            with self.subTest(name=name):
                mapping.write_text(content)
                result = self.run_tool("allocate", str(self.root), "--migration-map", "mapping.yaml")
                self.assertNotEqual(result.returncode, 0)

    def test_custom_roots_archives_and_brr_exclusions_are_respected(self) -> None:
        custom = self.root / "architecture"
        custom.mkdir()
        (custom / "0020-custom.md").write_text(PROPOSAL.replace('"0001"', '"0020"'))
        archived = custom / "archive"
        archived.mkdir()
        (archived / "9999-old.md").write_text("Not a current record\n")
        brrs = self.root / "business/decisions"
        brrs.mkdir(parents=True)
        (brrs / "9998-rule.md").write_text("Not architecture\n")
        result = self.run_tool("allocate", str(self.root), "--adr-root", "architecture", "--brr-root", "business")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["next_id"], "0021")

    def test_standalone_interview_creates_proposal_and_records_explicit_rejection(self) -> None:
        installed = self.root / "installed/kata-adr"
        shutil.copytree(SKILL, installed, ignore=shutil.ignore_patterns("__pycache__"))
        project = self.root / "project"
        project.mkdir()
        script = installed / "scripts/validate_adr.py"
        allocation = subprocess.run([sys.executable, str(script), "allocate", str(project)],
                                    capture_output=True, text=True, check=False)
        self.assertEqual(allocation.returncode, 0, allocation.stderr)
        self.assertEqual(json.loads(allocation.stdout)["next_id"], "0001")
        self.assertFalse((project / "docs/adr").exists())
        # Model the agent filling the full local template from the scripted rounds.
        draft = (installed / "assets/adr.md").read_text()
        draft = draft.replace('"NNNN"', '"0001"').replace("YYYY-MM-DD", "2026-10-14")
        draft = re.sub(r"^# .*", "# Keep decision records in Git", draft, flags=re.MULTILINE)
        draft = draft.split("## Pros and Cons of the Options", 1)[0]
        sections = {
            "Context and Problem Statement": "Architecture reasoning must survive delivery and rewrites.",
            "Decision Drivers": "* Offline access and reviewable history.",
            "Considered Options": "* Markdown in Git\n* Hosted decision service",
            "Decision Outcome": "Chosen option: Markdown in Git, because it shares code review and works offline.\n\n### Consequences\n* Good: portable reasoning.\n* Bad: the team maintains links.",
        }
        for heading, content in sections.items():
            draft = re.sub(r"(?ms)^## " + heading + r"\n.*?(?=^## |\Z)",
                           "## " + heading + "\n" + content + "\n\n", draft)
        durable = project / "docs/adr/0001-git.md"
        durable.parent.mkdir(parents=True)
        with durable.open("x") as stream:
            stream.write(draft)
        result = subprocess.run([sys.executable, str(script), "validate", str(durable.parent)],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("status: proposed", durable.read_text())
        transcript = (installed / "tests/fixtures/interview.md").read_text()
        self.assertIn("Reject ADR 0001; maintaining links manually is unacceptable here.", transcript)
        rejected = draft.replace("status: proposed", "status: rejected").replace("2026-10-14", "2026-10-15")
        rejected += "## Lifecycle notes\n\n2026-10-15: Human explicitly rejected ADR 0001; manual link maintenance is unacceptable.\n"
        durable.write_text(rejected)
        result = subprocess.run([sys.executable, str(script), "validate", str(durable.parent)],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("historical: unperformed", result.stdout)
        self.assertIn("human authorization: unverified", result.stdout)
        self.assertIn("status: rejected", durable.read_text())
        self.assertEqual(draft.split("---\n", 2)[2], rejected.split("---\n", 2)[2].split("## Lifecycle notes")[0])
        self.assertFalse((project / "docs/agents/kata.md").exists())
        self.assertFalse((project / "docs/brrs").exists())
        self.assertFalse((project / ".git").exists())

    def test_validation_refuses_symlink_ancestors(self) -> None:
        path = self.record()
        link = self.root / "linked-docs"
        link.symlink_to(self.root / "docs", target_is_directory=True)
        result = self.run_tool("validate", str(link / "adr" / path.name))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Symlink", result.stderr)

    def test_non_adg_yaml_indexes_do_not_block_allocation(self) -> None:
        self.record()
        unrelated = self.root / "unrelated"
        unrelated.mkdir()
        index = unrelated / "index.yaml"
        for document in ("- unrelated\n- content\n", "title: unrelated\n", "", "malformed: [\n"):
            with self.subTest(document=document):
                index.write_text(document)
                result = self.run_tool("allocate", str(self.root))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout)["next_id"], "0002")

    def test_canonical_validation_allows_new_proposals_while_legacy_conversion_is_pending(self) -> None:
        self.record()
        legacy = self.adrs / "0007-legacy.md"
        legacy.write_text("# Original legacy decision\nPreserve these exact bytes.\n")
        before = legacy.read_bytes()
        result = self.run_tool("validate", str(self.adrs))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("legacy", result.stdout)
        self.assertIn("unverified", result.stdout)
        self.assertEqual(legacy.read_bytes(), before)

    def test_related_adrs_in_existing_canonical_roots_are_checked(self) -> None:
        self.record(PROPOSAL.replace("status: proposed", 'status: proposed\nrelated_adrs: ["0002"]'))
        supporting = self.root / "old-decisions"
        supporting.mkdir()
        record = supporting / "0002-existing.md"
        record.write_text(PROPOSAL.replace('"0001"', '"0002"'))
        result = self.run_tool("validate", str(self.adrs), "--source-root", str(supporting))
        self.assertEqual(result.returncode, 0, result.stderr)
        record.rename(supporting / "0001-duplicate.md")
        (supporting / "0001-duplicate.md").write_text(PROPOSAL)
        result = self.run_tool("validate", str(self.adrs), "--source-root", str(supporting))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Duplicate ADR ID", result.stderr)

    def test_reasoning_headings_in_lifecycle_notes_do_not_count(self) -> None:
        metadata, body = PROPOSAL.split("---\n", 2)[1:]
        path = self.record("---\n" + metadata + "---\n# Missing reasoning\n\n## Lifecycle notes\n\n" + body)
        result = self.run_tool("validate", str(path))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Missing required sections", result.stderr)

    def test_missing_yaml_dependency_reports_unavailable_checks(self) -> None:
        result = subprocess.run([sys.executable, "-S", str(SCRIPT), "validate", str(self.adrs)],
                                capture_output=True, text=True, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("checks unavailable", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_directory_validation_requires_ids_unless_source_is_explicitly_legacy(self) -> None:
        path = self.record(PROPOSAL.replace('id: "0001"\n', ""))
        result = self.run_tool("validate", str(self.adrs))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("id", result.stderr)
        # Known metadata-bearing legacy files require explicit scope selection.
        result = self.run_tool("validate", str(self.adrs), "--legacy-source", str(path))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("unverified", result.stdout)
        self.record(PROPOSAL.replace('"0001"', '"0002"'), "0002-new.md")
        result = self.run_tool("validate", str(self.adrs), "--legacy-source", str(path))
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.run_tool("validate", str(path), "--legacy-source", str(path))
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
