"""Configure kata pointers without creating or changing durable records."""

import argparse
import json
import os
import re
import sys
from pathlib import Path

import yaml


POINTER = Path("docs/agents/kata.md")
LINK = ("For product or architecture changes, read [kata](docs/agents/kata.md) "
        "after repository instructions, then only relevant records; "
        "missing records are advisory.")
EXCLUDED = {".git", ".hg", ".svn", ".venv", "venv", "node_modules", "vendor",
            ".agents", ".claude", ".codex", "__pycache__", "adr-legacy"}
ADR_DIRS = {"adr", "adrs", "architecture-decisions", "architectural-decisions", "decisions"}


def excluded(name: str) -> bool:
    return name.lower() in EXCLUDED or bool(re.search(r"(^|[-_.])(archive|archives|archived)($|[-_.])", name.lower()))


def kata_format(path: Path, text: str) -> bool:
    match = re.match(r"\A---\s*\n(.*?)\n---\s*\n", text, re.DOTALL)
    if not match:
        return False
    try:
        metadata = yaml.safe_load(match[1])
    except yaml.YAMLError:
        return False
    if not isinstance(metadata, dict):
        return False
    record_id = metadata.get("id")
    status = metadata.get("status")
    headings = {"Context and Problem Statement", "Decision Drivers", "Considered Options",
                "Decision Outcome", "Consequences"}
    return (
        isinstance(record_id, str) and bool(re.fullmatch(r"[0-9]{4,}", record_id))
        and path.name.startswith(record_id + "-")
        and isinstance(status, str)
        and status in {"proposed", "accepted", "rejected", "deprecated", "superseded"}
        and isinstance(metadata.get("date"), str)
        and bool(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", metadata["date"]))
        and headings.issubset(set(re.findall(r"^#{2,3} (.+?)\s*$", text, re.MULTILINE)))
    )


def inventory(root: Path, extra_roots: list[Path]) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {"kata_format": [], "other_markdown": [], "adg_models": [], "adg_records": []}
    for directory, dirs, files in os.walk(root, onerror=raise_walk_error):
        parent = Path(directory)
        dirs[:] = sorted(name for name in dirs if not excluded(name) and not (parent / name).is_symlink())
        model = False
        index = parent / "index.yaml"
        if "index.yaml" in files and not index.is_symlink():
            try:
                data = yaml.safe_load(index.read_text(encoding="utf-8"))
            except (yaml.YAMLError, UnicodeError):
                data = None
            model = isinstance(data, dict) and isinstance(data.get("decisions"), dict)
            if model:
                result["adg_models"].append(index.relative_to(root).as_posix())
        adr_directory = any(part.lower() in ADR_DIRS for part in parent.relative_to(root).parts)
        adr_directory = adr_directory or any(parent == p or p in parent.parents for p in extra_roots)
        for name in sorted(files):
            path = parent / name
            if path.suffix.lower() != ".md" or path.is_symlink():
                continue
            if path.relative_to(root).as_posix() in {"AGENTS.md", "CLAUDE.md", POINTER.as_posix()}:
                continue
            if not model and not adr_directory:
                continue
            text = path.read_text(encoding="utf-8")
            if not model and name.lower() in {"readme.md", "index.md"}:
                continue
            category = "adg_records" if model else "kata_format" if kata_format(path, text) else "other_markdown"
            result[category].append(path.relative_to(root).as_posix())
    return {key: sorted(values) for key, values in result.items()}


def raise_walk_error(error: OSError) -> None:
    raise error


def configure(root: Path, extra_roots: list[Path]) -> dict[str, object]:
    for relative in (POINTER, Path("AGENTS.md"), Path("CLAUDE.md")):
        path = root / relative
        for part in (path, *path.parents):
            if part == root:
                break
            if part.is_symlink():
                raise ValueError(f"Refusing symlink destination: {part.relative_to(root)}")
            if part.exists() and (not part.is_file() if part == path else not part.is_dir()):
                raise ValueError(f"Unexpected destination type: {part.relative_to(root)}")
    records = inventory(root, extra_roots)
    pending = sorted(records["other_markdown"] + records["adg_models"] + records["adg_records"])
    template = (Path(__file__).resolve().parents[1] / "assets/kata.md").read_bytes()
    existing_roots = sorted({str(Path(name).parent) + "/" for name in records["kata_format"]
                             if Path(name).parent != Path("docs/adr")})
    pointer = root / POINTER
    current = pointer.read_bytes() if pointer.exists() else b""
    normalized = re.sub(rb"^Existing kata ADR roots: [^\n]*\n", b"", current, flags=re.MULTILINE)
    if pointer.exists() and normalized != template:
        raise ValueError("Existing docs/agents/kata.md differs; review and merge it manually.")
    if existing_roots:
        template = template.replace(b"Format: kata-owned", ("Existing kata ADR roots: " + ", ".join(existing_roots) + "\nFormat: kata-owned").encode())
    instructions = [root / name for name in ("AGENTS.md", "CLAUDE.md")
                    if (root / name).exists()] or [root / "AGENTS.md"]
    changed: list[str] = []
    contents = {path: path.read_bytes() if path.exists() else b"" for path in instructions}
    pointer.parent.mkdir(parents=True, exist_ok=True)
    if not pointer.exists():
        with pointer.open("xb") as stream:
            stream.write(template)
        changed.append(str(POINTER))
    elif current != template:
        pointer.write_bytes(template)
        changed.append(str(POINTER))
    for path in instructions:
        content = contents[path]
        if b"docs/agents/kata.md" not in content:
            newline = b"\r\n" if b"\r\n" in content else b"\n"
            separator = newline * (1 if content.endswith(b"\n") else 2) if content else b""
            with path.open("ab") as stream:
                stream.write(separator + LINK.encode() + newline)
            changed.append(path.name)
    return {
        "pointer_configuration": {"status": "configured", "changed": changed,
                                  "instructions": [p.name for p in instructions]},
        "adoption": "conversion-pending" if pending else "kata-format-present" if records["kata_format"] else "no-adr-material",
        "inventory": records,
        "inventory_scope": {"additional_roots": [p.relative_to(root).as_posix() for p in extra_roots],
                            "excluded": sorted(EXCLUDED) + ["archive directories", "symlinks"],
                            "coverage": "Conventional ADR directories and ADG index.yaml candidates; review ownership and supply custom ADR roots."},
        "pending_conversion": pending,
        "structural_validation": {"status": "unperformed", "reason": "ADR validator not bundled with setup."},
        "historical_validation": {"status": "unperformed", "reason": "Requires ADR validator and explicit Git baseline."},
        "advisories": ["Missing records do not block direct implementation.",
                       "Format recognition is not structural validation or proof of approval.",
                       "Inventory does not authorize conversion, source replacement, withdrawal, or commits."],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", type=Path)
    parser.add_argument("--inventory-root", action="append", default=[], type=Path,
                        help="Additional project-owned ADR directory, relative to repository; repeatable.")
    args = parser.parse_args()
    try:
        root = args.repository.resolve()
        if not root.is_dir():
            raise ValueError("Repository must be an existing directory.")
        extra_roots: list[Path] = []
        for path in args.inventory_root:
            resolved = (root / path).resolve()
            if not resolved.is_relative_to(root) or not resolved.is_dir():
                raise ValueError("Inventory roots must be existing directories inside the repository.")
            extra_roots.append(resolved)
        print(json.dumps(configure(root, extra_roots), indent=2))
    except (OSError, ValueError, UnicodeError) as exc:
        print(f"kata-setup: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
