"""Read-only ADR structural validation and ID allocation recommendations."""

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("checks unavailable: install kata-adr/requirements.txt with this Python interpreter")


STATUSES = {"proposed", "rejected", "accepted", "deprecated", "superseded"}
RELATIONSHIPS = {"supersedes", "superseded_by", "related_adrs", "related_business_rules"}
SECTIONS = {"Context and Problem Statement", "Decision Drivers", "Considered Options", "Decision Outcome", "Consequences"}
ADR_DIRS = {"adr", "adrs", "architecture-decisions", "architectural-decisions", "decisions"}
EXCLUDED = {".git", ".hg", ".svn", ".venv", "venv", "node_modules", "vendor",
            ".agents", ".claude", ".codex", "__pycache__", "adr-legacy"}


class UniqueLoader(yaml.SafeLoader):
    def construct_mapping(self, node: yaml.nodes.Node, deep: bool = False) -> dict[object, object]:
        if not isinstance(node, yaml.nodes.MappingNode):
            raise ValueError("Expected YAML mapping")
        keys: set[str] = set()
        for key_node, _ in node.value:
            key: object = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str):
                raise ValueError("YAML mapping keys must be strings")
            if key in keys:
                raise ValueError(f"Duplicate YAML key: {key}")
            keys.add(key)
        result: dict[object, object] = super().construct_mapping(node, deep=deep)
        return result


def mapping(value: object, label: str) -> dict[str, object]:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise ValueError(f"{label} must be a string-keyed mapping")
    return dict(value)


def load_yaml(text: str) -> dict[str, object]:
    return mapping(yaml.load(text, Loader=UniqueLoader), "YAML document")


def strings(value: object, label: str) -> list[str]:
    if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
        raise ValueError(f"{label} must be a list of nonempty strings")
    return list(value)


def plain_path(path: Path, root: Path | None = None) -> None:
    for component in (path, *path.parents):
        if component.is_symlink():
            raise ValueError(f"Symlink paths are not supported: {component}")
        if component == root:
            break


def headings(body: str) -> set[str]:
    result: set[str] = set()
    fence = ""
    for line in body.splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if marker:
            if not fence:
                fence = marker[1]
            elif marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = ""
            continue
        match = re.match(r"^#{2,3} (.+?)\s*$", line)
        if not fence and match:
            if line.startswith("## ") and match[1] == "Lifecycle notes":
                break
            result.add(match[1])
    return result


def read_record(path: Path) -> dict[str, object]:
    plain_path(path)
    text = path.read_text(encoding="utf-8")
    match = re.match(r"\A---\r?\n(.*?)\r?\n---\r?\n", text, re.DOTALL)
    if not match:
        raise ValueError("Missing leading YAML frontmatter delimiters")
    metadata = load_yaml(match[1])
    if metadata.keys() - ({"id", "status", "date", "decision-makers"} | RELATIONSHIPS):
        raise ValueError("Unknown metadata fields")
    record_id = metadata.get("id")
    if not isinstance(record_id, str) or re.fullmatch(r"[0-9]{4,}", record_id) is None:
        raise ValueError("id must be a quoted numeric string padded to at least four digits")
    status = metadata.get("status")
    if not isinstance(status, str) or status not in STATUSES:
        raise ValueError("Invalid or missing status")
    updated = metadata.get("date")
    if not isinstance(updated, str) or re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", updated) is None:
        raise ValueError("date must be a quoted YYYY-MM-DD update date")
    date.fromisoformat(updated)
    nodes = yaml.compose(match[1], Loader=UniqueLoader)
    if not isinstance(nodes, yaml.nodes.MappingNode):
        raise ValueError("Expected metadata mapping")
    for key_node, value_node in nodes.value:
        if key_node.value in {"id", "date"} and (
                not isinstance(value_node, yaml.nodes.ScalarNode) or value_node.style not in {"'", '"'}):
            raise ValueError(f"{key_node.value} must be quoted")
    for key in RELATIONSHIPS | {"decision-makers"}:
        if key not in metadata:
            continue
        values = strings(metadata[key], key)
        if len(values) != len(set(values)):
            raise ValueError(f"Duplicate {key} entries")
        if key in RELATIONSHIPS - {"related_business_rules"} and any(
                re.fullmatch(r"[0-9]{4,}", item) is None for item in values):
            raise ValueError(f"{key} must contain ADR IDs")
        if key == "related_business_rules" and any(
                re.fullmatch(r"BRR-[A-Z][A-Z0-9]*-[0-9]{3,}", item) is None for item in values):
            raise ValueError("related_business_rules must contain BRR IDs")
    if re.fullmatch(re.escape(record_id) + r"-[a-z0-9]+(?:-[a-z0-9]+)*\.md", path.name) is None:
        raise ValueError("Filename must agree with the ID and have a lowercase hyphenated title")
    body = text[match.end():]
    missing = SECTIONS - headings(body)
    if missing:
        raise ValueError("Missing required sections: " + ", ".join(sorted(missing)))
    return metadata


def read_records(root: Path, legacy_sources: set[Path]) -> tuple[dict[str, dict[str, object]], list[str]]:
    plain_path(root)
    records: dict[str, dict[str, object]] = {}
    numbers: set[int] = set()
    legacy: list[str] = []
    for path in sorted(root.glob("*.md")):
        if path.name.lower() in {"readme.md", "index.md", "adr-migration.md"}:
            continue
        plain_path(path)
        if path.absolute() in legacy_sources:
            legacy.append(f"advisory: explicitly scoped legacy source {path} unverified; conversion pending")
            continue
        text = path.read_text(encoding="utf-8")
        match = re.match(r"\A---\r?\n(.*?)\r?\n---\r?\n", text, re.DOTALL)
        if not match and text.startswith("---"):
            raise ValueError(f"Missing frontmatter delimiters: {path}")
        if not match:
            legacy.append(f"advisory: legacy source {path} unverified; conversion pending")
            continue
        metadata = read_record(path)
        record_id = str(metadata["id"])
        if int(record_id) in numbers:
            raise ValueError(f"Duplicate ADR ID: {record_id}")
        numbers.add(int(record_id))
        records[record_id] = metadata
    return records, legacy


def check_brr(root: Path, record_id: str, rules: dict[str, object]) -> None:
    relative = rules.get(record_id)
    if not isinstance(relative, str):
        raise ValueError(f"Missing BRR target: {record_id}")
    path = Path(relative)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Escaping BRR path: {relative}")
    target = root / path
    plain_path(target, root)
    text = target.read_text(encoding="utf-8")
    match = re.match(r"\A---\r?\n(.*?)\r?\n---\r?\n", text, re.DOTALL)
    if not match or load_yaml(match[1]).get("id") != record_id:
        raise ValueError(f"BRR ID disagrees with registry target: {record_id}")


def validate(target: Path, brr_root: Path | None = None,
             source_roots: list[Path] | None = None,
             legacy_sources: list[Path] | None = None) -> list[str]:
    plain_path(target)
    if not target.exists():
        return ["advisory: no ADR records; canonical directory remains lazy"]
    excluded_sources = {path.absolute() for path in legacy_sources or []}
    for path in excluded_sources:
        plain_path(path)
        if not path.is_file() or path.suffix != ".md":
            raise ValueError(f"Selected legacy source unavailable: {path}")
    if target.is_file() and target.absolute() in excluded_sources:
        raise ValueError("A direct validation target cannot also be an excluded legacy source")
    records, messages = read_records(target.parent if target.is_file() else target, excluded_sources)
    selected = [read_record(target)] if target.is_file() else list(records.values())
    for root in source_roots or []:
        if not root.is_dir():
            raise ValueError(f"Supporting ADR root unavailable: {root}")
        supporting, advisories = read_records(root, excluded_sources)
        if {int(key) for key in records} & {int(key) for key in supporting}:
            raise ValueError("Duplicate ADR ID across canonical roots")
        records.update(supporting)
        messages.extend(advisories)
    rules: dict[str, object] | None = None
    if brr_root is not None:
        plain_path(brr_root)
        if (brr_root / "registry.yaml").exists():
            plain_path(brr_root / "registry.yaml")
            registry = load_yaml((brr_root / "registry.yaml").read_text(encoding="utf-8"))
            rules = mapping(registry.get("rules"), "BRR registry rules")
    for metadata in selected:
        for field in RELATIONSHIPS - {"related_business_rules"}:
            for related in strings(metadata.get(field, []), field):
                if related not in records:
                    raise ValueError(f"Missing ADR target in {field}: {related}")
        for related in strings(metadata.get("related_business_rules", []), "related_business_rules"):
            if rules is None or brr_root is None:
                messages.append(f"advisory: BRR {related} unverified; supporting registry unavailable")
            else:
                check_brr(brr_root, related, rules)
                messages.append(f"BRR targets: verified {related}; rule validity/activation unperformed")
    if not selected:
        messages.append("advisory: no ADR records")
    return messages


def excluded(name: str) -> bool:
    return name.lower() in EXCLUDED or bool(re.search(r"(^|[-_.])(archive|archives|archived)($|[-_.])", name.lower()))


def relative_path(repository: Path, relative: Path) -> Path:
    if relative.is_absolute() or ".." in relative.parts or relative == Path("."):
        raise ValueError("Record and mapping paths must be repository-relative")
    if any(excluded(part) for part in relative.parts):
        raise ValueError("Record and mapping paths must be outside archives and dependency/client folders")
    path = repository / relative
    plain_path(path, repository)
    return path


def migration_targets(path: Path) -> dict[int, tuple[str, str]]:
    plain_path(path)
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".md":
        blocks = re.findall(r"(?ms)^```yaml\s*\n(.*?)^```\s*$", text)
        if len(blocks) != 1:
            raise ValueError("Migration report must contain one fenced yaml mapping block")
        text = blocks[0]
    entries = load_yaml(text).get("mappings")
    if not isinstance(entries, list):
        raise ValueError("Migration mapping requires a mappings list")
    targets: dict[int, tuple[str, str]] = {}
    for entry in entries:
        item = mapping(entry, "Migration entry")
        source, target = item.get("source"), item.get("target")
        if not isinstance(source, str) or not source.strip() or not isinstance(target, str):
            raise ValueError("Migration entry requires source and target paths")
        relative = Path(target)
        if relative.is_absolute() or ".." in relative.parts or any(excluded(part) for part in relative.parts):
            raise ValueError("Migration target must be a repository-relative canonical path")
        match = re.fullmatch(r"([0-9]{4,})-[a-z0-9]+(?:-[a-z0-9]+)*\.md", relative.name)
        if not match:
            raise ValueError("Migration target must have a padded ID and canonical filename")
        number = int(match[1])
        if number in targets:
            raise ValueError(f"Duplicate reserved migration ID: {match[1]}")
        targets[number] = (source, target)
    return targets


def raise_walk_error(error: OSError) -> None:
    raise error


def adr_path(path: Path, roots: list[Path]) -> bool:
    return any(part.lower() in ADR_DIRS for part in path.parent.parts) or any(
        path.is_relative_to(root) for root in roots)


def allocate(repository: Path, adr_root: Path, source_roots: list[Path], brr_root: Path,
             migration_map: Path | None) -> dict[str, object]:
    repository = repository.resolve(strict=True)
    if not repository.is_dir():
        raise ValueError("Repository must be a directory")
    roots = [adr_root, *source_roots]
    for relative in [*roots, brr_root]:
        relative_path(repository, relative)
    if any(adr == brr_root or adr.is_relative_to(brr_root) or brr_root.is_relative_to(adr) for adr in roots):
        raise ValueError("ADR and BRR roots must be separate")
    report = relative_path(repository, migration_map or Path("docs/agents/adr-migration.md"))
    targets = migration_targets(report) if report.exists() else {}
    if migration_map is not None and not report.exists():
        raise ValueError("Selected migration mapping is unavailable")
    reserved = set(targets)
    canonical_ids: set[int] = set()
    current: list[str] = []
    pending: list[str] = []
    unverified_indexes: list[str] = []
    for directory, dirs, files in os.walk(repository, onerror=raise_walk_error):
        parent = Path(directory)
        dirs[:] = sorted(name for name in dirs if not excluded(name)
                         and not (parent / name).is_symlink()
                         and parent / name != repository / brr_root)
        model: dict[str, object] | None = None
        if "index.yaml" in files:
            index = parent / "index.yaml"
            plain_path(index)
            index_text = index.read_text(encoding="utf-8")
            try:
                data: object = yaml.load(index_text, Loader=UniqueLoader)
            except (ValueError, yaml.YAMLError):
                if adr_path(index.relative_to(repository), roots) or re.search(r"(?m)^decisions:", index_text):
                    raise
                data = None
                unverified_indexes.append(index.relative_to(repository).as_posix())
            if isinstance(data, dict) and isinstance(data.get("decisions"), dict):
                model = mapping(data["decisions"], "ADG decisions")
                pending.append(index.relative_to(repository).as_posix())
                reserved.update(int(key) for key in model if re.fullmatch(r"[0-9]+", key))
        for name in sorted(files):
            path = parent / name
            relative = path.relative_to(repository)
            if path.suffix != ".md" or path == report or name.lower() in {"readme.md", "index.md", "adr-migration.md"}:
                continue
            if model is None and not adr_path(relative, roots):
                continue
            plain_path(path)
            current.append(relative.as_posix())
            match = re.match(r"([0-9]+)-", name)
            number = int(match[1]) if match else None
            if number is not None:
                reserved.add(number)
            text = path.read_text(encoding="utf-8")
            frontmatter = re.match(r"\A---\r?\n(.*?)\r?\n---\r?\n", text, re.DOTALL)
            metadata = load_yaml(frontmatter[1]) if frontmatter else {}
            record_id = metadata.get("id")
            if isinstance(record_id, str) and re.fullmatch(r"[0-9]+", record_id):
                reserved.add(int(record_id))
            elif type(record_id) is int:
                reserved.add(record_id)
            canonical = isinstance(record_id, str) and {"status", "date"}.issubset(metadata)
            if canonical and number is not None:
                read_record(path)
                if number in canonical_ids:
                    raise ValueError(f"Duplicate ADR ID: {record_id}")
                canonical_ids.add(number)
            else:
                pending.append(relative.as_posix())
            if number in targets and relative.as_posix() not in targets[number]:
                raise ValueError(f"Reserved migration ID collides with current record: {relative}")
    history = "unavailable; resolve prior allocation evidence with the human before recording"
    if (repository / ".git").exists():
        try:
            result = subprocess.run(["git", "-C", str(repository), "log", "--all", "--format=", "--name-only", "--no-renames"],
                                    capture_output=True, text=True, check=True)
            shallow = subprocess.run(["git", "-C", str(repository), "rev-parse", "--is-shallow-repository"],
                                     capture_output=True, text=True, check=True)
            for name in result.stdout.splitlines():
                path = Path(name)
                match = re.match(r"([0-9]+)-", path.name)
                if match and path.suffix == ".md" and adr_path(path, roots) and not any(excluded(part) for part in path.parts):
                    reserved.add(int(match[1]))
            history = ("incomplete; shallow Git history requires human resolution" if shallow.stdout.strip() == "true"
                       else "scanned reachable Git history for numbered ADR filenames; not lifecycle validation")
        except (OSError, subprocess.CalledProcessError) as exc:
            history = f"unavailable; Git allocation scan failed: {exc}"
    return {"next_id": str(max(reserved, default=0) + 1).zfill(4),
            "reserved_ids": [str(number).zfill(4) for number in sorted(reserved)],
            "inventory": sorted(current), "pending_conversion": sorted(pending),
            "unverified_indexes": sorted(unverified_indexes),
            "conversion": "pending" if pending or targets else "none",
            "history": history,
            "advisory": "Recommendation only; review custom/unmoved roots and mapping completeness, recheck before writing"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("validate", help="Validate canonical records or one correctly named draft")
    check.add_argument("target", type=Path)
    check.add_argument("--brr-root", type=Path, help="Supporting BRR registry root, if available")
    check.add_argument("--source-root", type=Path, action="append", default=[], help="Additional existing canonical ADR root")
    check.add_argument("--legacy-source", type=Path, action="append", default=[], help="Explicitly exclude a known legacy Markdown source; report it unverified")
    next_id = commands.add_parser("allocate", help="Inventory records and recommend an unused ID; writes nothing")
    next_id.add_argument("repository", type=Path)
    next_id.add_argument("--adr-root", type=Path, default=Path("docs/adr"))
    next_id.add_argument("--source-root", type=Path, action="append", default=[])
    next_id.add_argument("--brr-root", type=Path, default=Path("docs/brrs"))
    next_id.add_argument("--migration-map", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "allocate":
            print(json.dumps(allocate(args.repository, args.adr_root, args.source_root, args.brr_root, args.migration_map), indent=2))
            return 0
        for message in validate(args.target, args.brr_root, args.source_root, args.legacy_source):
            print(message)
        print("structural: passed")
        print("historical: unperformed; lifecycle transitions, frozen bodies, deletion and ID reuse need later tooling")
        print("human authorization: unverified; structural checks do not prove acceptance")
        return 0
    except (OSError, UnicodeError, ValueError, yaml.YAMLError) as exc:
        print(f"structural: failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
