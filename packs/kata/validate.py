"""Validate implemented kata skills and run their bundled-script fixtures."""

import argparse
import re
import subprocess
import sys
from pathlib import Path

import yaml


def validate(pack: Path) -> list[str]:
    errors: list[str] = []
    skills = sorted(p for p in (pack / "skills").iterdir() if p.is_dir())
    if not skills:
        return ["No implemented skills found."]
    for skill in skills:
        result = subprocess.run([sys.executable, "-m", "skills_ref.cli", "validate", str(skill)],
                                capture_output=True, text=True, check=False)
        if result.returncode:
            errors.append(result.stderr.strip() or result.stdout.strip())
        else:
            print(result.stdout.strip())
        path = skill / "SKILL.md"
        if not path.is_file():
            errors.append(f"{skill.name}: missing SKILL.md")
            continue
        text = path.read_text(encoding="utf-8")
        match = re.match(r"\A---\s*\n(.*?)\n---\s*\n", text, re.DOTALL)
        if not match:
            errors.append(f"{skill.name}: missing YAML frontmatter")
            continue
        try:
            metadata = yaml.safe_load(match[1])
        except yaml.YAMLError as exc:
            errors.append(f"{skill.name}: invalid YAML: {exc}")
            continue
        if not isinstance(metadata, dict) or metadata.get("name") != skill.name:
            errors.append(f"{skill.name}: frontmatter name must agree with directory")
        if len(text.splitlines()) >= 500:
            errors.append(f"{skill.name}: SKILL.md must be below 500 lines")
        links = set(re.findall(r"\[[^\]]*\]\(([^)]+)\)", text))
        resources = set(re.findall(r"\b(?:scripts|references|assets)/[\w./-]+", text))
        for target in sorted(links | resources):
            if target.startswith(("https://", "http://", "#")):
                continue
            local = (skill / target.split("#", 1)[0]).resolve()
            if not local.is_relative_to(skill.resolve()) or not local.exists():
                errors.append(f"{skill.name}: missing or non-local resource: {target}")
        for folder in ("scripts", "references", "assets"):
            for resource in sorted((skill / folder).rglob("*")):
                if resource.is_file() and "__pycache__" not in resource.parts:
                    relative = resource.relative_to(skill).as_posix()
                    if relative not in links:
                        errors.append(f"{skill.name}: resource needs direct SKILL.md link: {relative}")
        if (skill / "scripts").is_dir():
            tests = skill / "tests"
            if not list(tests.glob("test_*.py")):
                errors.append(f"{skill.name}: bundled scripts require fixture tests")
            else:
                result = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(tests)],
                                        capture_output=True, text=True, check=False)
                if result.returncode:
                    errors.append(result.stdout + result.stderr)
                else:
                    print(result.stderr.strip())
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", nargs="?", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    try:
        errors = validate(args.pack.resolve())
    except (OSError, UnicodeError) as exc:
        errors = [str(exc)]
    for error in errors:
        print(error, file=sys.stderr)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
