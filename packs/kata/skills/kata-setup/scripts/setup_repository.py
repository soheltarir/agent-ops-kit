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


def inventory(root: Path, extra_roots: list[Path], brr_roots: list[Path]) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {"kata_format": [], "other_markdown": [], "adg_models": [], "adg_records": []}
    for directory, dirs, files in os.walk(root, onerror=raise_walk_error):
        parent = Path(directory)
        dirs[:] = sorted(name for name in dirs if not excluded(name)
                         and not (parent / name).is_symlink() and parent / name not in brr_roots)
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


def render_pointer(adr_root: Path, brr_root: Path) -> bytes:
    template = (Path(__file__).resolve().parents[1] / "assets/kata.md").read_bytes()
    return re.sub(rb"docs/(adr|brrs)/", lambda match: (
        adr_root if match[1] == b"adr" else brr_root
    ).as_posix().encode() + b"/", template)


def record_root(root: Path, relative: Path) -> Path:
    if (relative.is_absolute() or relative == Path(".") or ".." in relative.parts
            or any(char in relative.as_posix() for char in "\r\n\t\\:")
            or any(excluded(part) for part in relative.parts)):
        raise ValueError("Record roots must be repository-relative directories outside archives and client/dependency folders.")
    path = root / relative
    for part in (path, *path.parents):
        if part == root:
            break
        if part.is_symlink() or (part.exists() and not part.is_dir()):
            raise ValueError(f"Record root has a symlink or non-directory component: {relative}")
    return relative


def configure(root: Path, extra_roots: list[Path], adr_root: Path | None,
              brr_root: Path | None) -> dict[str, object]:
    for relative in (POINTER, Path("AGENTS.md"), Path("CLAUDE.md")):
        path = root / relative
        for part in (path, *path.parents):
            if part == root:
                break
            if part.is_symlink():
                raise ValueError(f"Refusing symlink destination: {part.relative_to(root)}")
            if part.exists() and (not part.is_file() if part == path else not part.is_dir()):
                raise ValueError(f"Unexpected destination type: {part.relative_to(root)}")
    pointer = root / POINTER
    current = pointer.read_bytes() if pointer.exists() else b""
    previous_adr, previous_brr = Path("docs/adr"), Path("docs/brrs")
    unmoved: dict[str, list[Path]] = {"adrs": [], "brrs": []}
    if pointer.exists():
        roots = re.findall(r"^Root: ([^\r\n]+)$", current.decode(), flags=re.MULTILINE)
        if len(roots) != 2:
            raise ValueError("Existing docs/agents/kata.md differs; review and merge it manually.")
        previous_adr = record_root(root, Path(roots[0].removesuffix(" (created with the first ADR)")))
        previous_brr = record_root(root, Path(roots[1]))
        retained = re.findall(rb"^Unmoved record roots: ([^\n]*)$", current, flags=re.MULTILINE)
        if retained:
            data: object = json.loads(retained[0])
            if len(retained) != 1 or not isinstance(data, dict) or set(data) != {"adrs", "brrs"}:
                raise ValueError("Existing pointer has invalid unmoved record roots; review it manually.")
            for kind in unmoved:
                values = data[kind]
                if not isinstance(values, list) or not all(isinstance(value, str) for value in values):
                    raise ValueError("Existing pointer has invalid unmoved record roots; review it manually.")
                unmoved[kind] = [record_root(root, Path(value)) for value in values]
        normalized = re.sub(rb"^(?:Existing kata ADR roots: |Unmoved record roots: )[^\n]*\n",
                            b"", current, flags=re.MULTILINE)
        if normalized != render_pointer(previous_adr, previous_brr):
            raise ValueError("Existing docs/agents/kata.md differs; review and merge it manually.")
    adr_root = record_root(root, adr_root if adr_root is not None else previous_adr)
    brr_root = record_root(root, brr_root if brr_root is not None else previous_brr)
    for kind, previous, selected in (("adrs", previous_adr, adr_root), ("brrs", previous_brr, brr_root)):
        if previous != selected and (root / previous).is_dir():
            unmoved[kind].append(previous)
        unmoved[kind] = sorted({path for path in unmoved[kind] if path != selected and (root / path).is_dir()})
    if any(adr == brr or adr in brr.parents or brr in adr.parents
           for adr in [adr_root, *unmoved["adrs"]] for brr in [brr_root, *unmoved["brrs"]]):
        raise ValueError("ADR and BRR roots, including unmoved sources, must be non-overlapping; handle source relocation separately.")
    excluded_brrs = [root / path for path in [brr_root, *unmoved["brrs"]]]
    records = inventory(root, extra_roots + [root / path for path in [adr_root, *unmoved["adrs"]]], excluded_brrs)
    pending = sorted(records["other_markdown"] + records["adg_models"] + records["adg_records"])
    template = render_pointer(adr_root, brr_root)
    existing_roots = sorted({str(Path(name).parent) + "/" for name in records["kata_format"]
                             if Path(name).parent != adr_root})
    if existing_roots:
        template = template.replace(b"Format: kata-owned", ("Existing kata ADR roots: " + ", ".join(existing_roots) + "\nFormat: kata-owned").encode())
    if any(unmoved.values()):
        template += ("Unmoved record roots: " + json.dumps({
            kind: [path.as_posix() for path in paths] for kind, paths in unmoved.items()
        }) + "\n").encode()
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
        "record_locations": {"adrs": adr_root.as_posix() + "/", "brrs": brr_root.as_posix() + "/",
                             "brr_registry": (brr_root / "registry.yaml").as_posix()},
        "adoption": "conversion-pending" if pending else "kata-format-present" if records["kata_format"] else "no-adr-material",
        "inventory": records,
        "inventory_scope": {"additional_roots": [p.relative_to(root).as_posix() for p in extra_roots],
                            "excluded": sorted(EXCLUDED) + ["archive directories", "symlinks"]
                            + [path.relative_to(root).as_posix() for path in excluded_brrs],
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
    parser.add_argument("--adr-root", type=Path,
                        help="ADR storage directory relative to repository; reuse configured root or default to docs/adr.")
    parser.add_argument("--brr-root", type=Path,
                        help="BRR storage directory relative to repository; reuse configured root or default to docs/brrs.")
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
        print(json.dumps(configure(root, extra_roots, args.adr_root, args.brr_root), indent=2))
    except (OSError, ValueError, UnicodeError) as exc:
        print(f"kata-setup: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
