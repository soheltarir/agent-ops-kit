import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


VALIDATOR = Path(__file__).resolve().parents[1] / "validate.py"


class PackValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.pack = Path(self.temp.name)
        self.skill = self.pack / "skills" / "example"
        self.skill.mkdir(parents=True)

    def run_validator(self, content: str) -> subprocess.CompletedProcess[str]:
        (self.skill / "SKILL.md").write_text(content)
        return subprocess.run([sys.executable, str(VALIDATOR), str(self.pack)],
                              text=True, capture_output=True, check=False)

    def test_valid_skill_passes_and_missing_local_resource_fails(self) -> None:
        content = "---\nname: example\ndescription: Handle examples when requested.\n---\n# Example\n"
        result = self.run_validator(content)
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.run_validator(content + "Read [contract](references/contract.md).\n")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("references/contract.md", result.stderr)

    def test_invalid_frontmatter_name_and_oversized_instructions_fail(self) -> None:
        cases = {
            "invalid YAML": '---\nname: [example\ndescription: Broken\n---\n',
            "name mismatch": '---\nname: another\ndescription: Handle examples.\n---\n',
            "too long": '---\nname: example\ndescription: Handle examples.\n---\n' + 'instruction\n' * 496,
        }
        for case, content in cases.items():
            with self.subTest(case=case):
                self.assertNotEqual(self.run_validator(content).returncode, 0)

    def test_resources_must_be_directly_linked_and_stay_inside_skill(self) -> None:
        references = self.skill / "references"
        references.mkdir()
        (references / "contract.md").write_text("# Contract\n")
        content = '---\nname: example\ndescription: Handle examples.\n---\n'
        result = self.run_validator(content)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("direct", result.stderr)
        result = self.run_validator(content + '[contract](references/contract.md)\n')
        self.assertEqual(result.returncode, 0, result.stderr)
        (self.pack / "outside.md").write_text("# Outside the installed skill\n")
        result = self.run_validator(content + '[contract](references/contract.md)\n[external](../../outside.md)\n')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("non-local", result.stderr)

    def test_bundled_scripts_require_passing_fixture_tests(self) -> None:
        scripts = self.skill / "scripts"
        scripts.mkdir()
        (scripts / "helper.py").write_text("print(3)\n")
        content = '---\nname: example\ndescription: Handle examples.\n---\n[helper](scripts/helper.py)\n'
        result = self.run_validator(content)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("fixture tests", result.stderr)
        tests = self.skill / "tests"
        tests.mkdir()
        (tests / "test_helper.py").write_text('''import unittest
class Fixture(unittest.TestCase):
    def test_deliberately_failing_fixture(self):
        self.fail("fixture failure must reach CI")
''')
        result = self.run_validator(content)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("fixture failure must reach CI", result.stderr)


if __name__ == "__main__":
    unittest.main()
