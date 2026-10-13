import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "setup_repository.py"


class SetupTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def run_setup(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(self.root), *args],
            capture_output=True, text=True, check=False,
        )

    def test_clean_repository_configures_only_pointers_and_is_repeatable(self) -> None:
        first = self.run_setup()
        self.assertEqual(first.returncode, 0, first.stderr)
        report = json.loads(first.stdout)
        self.assertEqual(report["adoption"], "no-adr-material")
        self.assertEqual(report["structural_validation"]["status"], "unperformed")
        self.assertEqual(report["historical_validation"]["status"], "unperformed")
        files = {str(p.relative_to(self.root)): p.read_bytes()
                 for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(set(files), {"AGENTS.md", "docs/agents/kata.md"})
        self.assertEqual(self.run_setup().returncode, 0)
        self.assertEqual(files, {str(p.relative_to(self.root)): p.read_bytes()
                                 for p in self.root.rglob("*") if p.is_file()})

    def test_existing_instructions_and_an_existing_pointer_link_are_preserved(self) -> None:
        agents = b"# Team rules\r\nUse our formatter.\r\n"
        claude = b"# Claude rules\nRead [our kata guide](docs/agents/kata.md)."
        (self.root / "AGENTS.md").write_bytes(agents)
        (self.root / "CLAUDE.md").write_bytes(claude)
        result = self.run_setup()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.root / "AGENTS.md").read_bytes().startswith(agents))
        self.assertEqual((self.root / "CLAUDE.md").read_bytes(), claude)
        self.assertEqual((self.root / "AGENTS.md").read_bytes().count(b"docs/agents/kata.md"), 1)
        before = (self.root / "AGENTS.md").read_bytes()
        self.assertEqual(self.run_setup().returncode, 0)
        self.assertEqual((self.root / "AGENTS.md").read_bytes(), before)

    def test_inventory_preserves_sources_excludes_archives_and_reports_conversion(self) -> None:
        records = {
            "docs/adr/0001-kata.md": '''---
id: "0001"
status: accepted
date: "2026-10-13"
---
# Choose Markdown
## Context and Problem Statement
Our repository needs records.
## Decision Drivers
Portability.
## Considered Options
Markdown or a database.
## Decision Outcome
Markdown because it is portable.
### Consequences
We maintain files.
''',
            "architecture/decisions/0002-old.md": "# Use a database\nStatus: accepted\n",
            "decisions/model/index.yaml": 'decisions:\n  "0003":\n    adr_id: "0003"\n    title: old\n    status: decided\n',
            "decisions/model/AD0003-old.md": '---\nadr_id: "0003"\nstatus: decided\n---\n## Question\nOld content.\n',
            "docs/adr-legacy/old.md": "# Exact archived source\n",
            "docs/adr/archive/0004-old.md": "# Archived decision\n",
            "node_modules/example/docs/adr/0005-vendor.md": "# Vendored ADR\n",
            "docs/index.yaml": "pages: [introduction]\n",
        }
        for name, content in records.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        before = {name: (self.root / name).read_bytes() for name in records}
        result = self.run_setup()
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["adoption"], "conversion-pending")
        self.assertEqual(report["inventory"]["kata_format"], ["docs/adr/0001-kata.md"])
        self.assertEqual(report["inventory"]["other_markdown"], ["architecture/decisions/0002-old.md"])
        self.assertEqual(report["inventory"]["adg_models"], ["decisions/model/index.yaml"])
        self.assertEqual(set(report["pending_conversion"]), {
            "architecture/decisions/0002-old.md", "decisions/model/index.yaml",
            "decisions/model/AD0003-old.md",
        })
        self.assertEqual(before, {name: (self.root / name).read_bytes() for name in records})
        self.assertFalse((self.root / "specifications").exists())

    def test_unsafe_destinations_fail_before_any_changes(self) -> None:
        for destination in ("AGENTS.md", "docs"):
            with self.subTest(destination=destination), tempfile.TemporaryDirectory() as outside:
                target = Path(outside)
                if destination == "AGENTS.md":
                    target = target / "instructions.md"
                    target.write_text("Keep me exactly.\n")
                link = self.root / destination
                link.symlink_to(target, target_is_directory=destination == "docs")
                result = self.run_setup()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("symlink", result.stderr.lower())
                self.assertFalse((self.root / "docs/agents/kata.md").exists())
                if destination == "AGENTS.md":
                    self.assertEqual(target.read_text(), "Keep me exactly.\n")
                link.unlink()

    def test_malformed_metadata_is_pending_conversion_not_validation_success(self) -> None:
        path = self.root / "docs/adr/0001-bad.md"
        path.parent.mkdir(parents=True)
        path.write_text('---\nid: "0001"\nstatus: [accepted]\ndate: "2026-10-13"\n---\n')
        result = self.run_setup()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["pending_conversion"], ["docs/adr/0001-bad.md"])

    def test_custom_record_locations_and_kata_only_adoption(self) -> None:
        path = self.root / "notes/design/0001-store.md"
        path.parent.mkdir(parents=True)
        path.write_text('''---
id: "0001"
status: proposed
date: "2026-10-13"
---
# Choose a store
## Context and Problem Statement
## Decision Drivers
## Considered Options
## Decision Outcome
### Consequences
''')
        result = self.run_setup("--inventory-root", "notes/design")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["adoption"], "kata-format-present")
        self.assertEqual(report["pending_conversion"], [])
        self.assertIn("notes/design/", (self.root / "docs/agents/kata.md").read_text())
        self.assertEqual(self.run_setup("--inventory-root", "notes/design").returncode, 0)

    def test_conflicting_pointer_is_preserved_without_touching_instructions(self) -> None:
        pointer = self.root / "docs/agents/kata.md"
        pointer.parent.mkdir(parents=True)
        pointer.write_text("# Existing project conventions\n")
        instructions = self.root / "AGENTS.md"
        instructions.write_text("# Existing team rules\n")
        result = self.run_setup()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("merge", result.stderr)
        self.assertEqual(pointer.read_text(), "# Existing project conventions\n")
        self.assertEqual(instructions.read_text(), "# Existing team rules\n")

    def test_archive_policy_is_a_record_and_missing_tools_are_unperformed(self) -> None:
        path = self.root / "docs/adr/0001-archive-policy.md"
        path.parent.mkdir(parents=True)
        path.write_text("# Retain archive data\nStatus: accepted\n")
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.root)],
                                env={**os.environ, "PATH": ""}, capture_output=True,
                                text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["pending_conversion"], ["docs/adr/0001-archive-policy.md"])
        self.assertEqual(report["structural_validation"]["status"], "unperformed")
        self.assertEqual(report["historical_validation"]["status"], "unperformed")

    def test_repeated_broad_inventory_does_not_treat_generated_pointers_as_adrs(self) -> None:
        path = self.root / "docs/0001-old.md"
        path.parent.mkdir()
        path.write_text("# Use Markdown\nStatus: accepted\n")
        for _ in range(2):
            result = self.run_setup("--inventory-root", ".")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["pending_conversion"], ["docs/0001-old.md"])


if __name__ == "__main__":
    unittest.main()
