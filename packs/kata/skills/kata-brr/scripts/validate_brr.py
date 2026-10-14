"""Read-only structural validation of BRRs and their registry."""

import argparse
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    import yaml
    from gherkin.errors import CompositeParserException, ParserException
    from gherkin.parser import Parser
except ImportError:
    sys.exit("checks unavailable: install kata-brr/requirements.txt with this Python interpreter")


FROZEN_STATUSES = {"approved", "effective", "deprecated", "retired"}
TRANSITIONS = {
    "draft": {"proposed"},
    "proposed": {"approved"},
    "approved": {"effective"},
    "effective": {"deprecated", "retired"},
    "deprecated": set(),
    "retired": set(),
}


def timestamp(value: object, field: str) -> datetime:
    if not isinstance(value, str) or re.fullmatch(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)", value
    ) is None:
        raise ValueError(f"{field} must be a quoted timezone-aware timestamp")
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result > datetime.now(timezone.utc):
        raise ValueError(f"{field} cannot be in the future; scheduling is unsupported")
    return result


def check_lifecycle(metadata: dict[str, object]) -> None:
    status = metadata["status"]
    if status in {"draft", "proposed", "approved"}:
        if "effective_from" in metadata or "effective_until" in metadata:
            raise ValueError("Approval is inactive; activation is a separate workflow")
        return
    if "effective_from" not in metadata:
        raise ValueError("effective_from is required; activation is a separate workflow")
    start = timestamp(metadata["effective_from"], "effective_from")
    if status == "effective":
        if "effective_until" in metadata:
            raise ValueError("An effective rule cannot have effective_until")
    else:
        if "effective_until" not in metadata:
            raise ValueError("Withdrawal requires effective_until")
        if timestamp(metadata["effective_until"], "effective_until") < start:
            raise ValueError("effective_until cannot precede effective_from")


class UniqueLoader(yaml.SafeLoader):
    def construct_mapping(self, node: yaml.nodes.Node, deep: bool = False) -> dict[object, object]:
        if not isinstance(node, yaml.nodes.MappingNode):
            raise ValueError("Expected YAML mapping")
        keys: set[object] = set()
        for key_node, _ in node.value:
            key: object = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str):
                raise ValueError("YAML mapping keys must be strings")
            if key in keys:
                raise ValueError(f"Duplicate YAML key: {key}")
            keys.add(key)
        result: dict[object, object] = super().construct_mapping(node, deep=deep)
        return result


def load_yaml(text: str) -> dict[str, object]:
    return mapping(yaml.load(text, Loader=UniqueLoader), "YAML document")


def mapping(value: object, label: str) -> dict[str, object]:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise ValueError(f"{label} must be a string-keyed mapping")
    return dict(value)


def children(node: dict[str, object]) -> list[dict[str, object]]:
    values = node.get("children")
    if not isinstance(values, list):
        raise ValueError("Expected Gherkin children")
    return [mapping(value, "Gherkin child") for value in values]


def read_record(path: Path) -> tuple[dict[str, object], str]:
    if path.is_symlink():
        raise ValueError("Symlink records are not supported")
    text = path.read_bytes().decode("utf-8")
    match = re.match(r"\A---\r?\n(.*?)\r?\n---\r?\n", text, re.DOTALL)
    if not match:
        raise ValueError("Missing leading YAML frontmatter delimiters")
    metadata = load_yaml(match[1])
    schema = load_yaml((Path(__file__).resolve().parents[1] / "assets/metadata.yaml").read_text())
    if metadata.keys() - schema.keys():
        raise ValueError("Unknown metadata fields")
    for key, value in schema.items():
        field = mapping(value, key)
        if key not in metadata:
            if field["required"]:
                raise ValueError(f"Missing metadata: {key}")
            continue
        item = metadata[key]
        if field["type"] == "strings":
            if not isinstance(item, list) or not all(isinstance(v, str) and v.strip() for v in item):
                raise ValueError(f"{key} must be a list of nonempty strings")
            if key == "owners" and not item:
                raise ValueError("owners must be nonempty")
            if "pattern" in field:
                if any(re.fullmatch(str(field["pattern"]), v) is None for v in item):
                    raise ValueError(f"Invalid {key} ID")
                if len(item) != len(set(item)):
                    raise ValueError(f"Duplicate {key} IDs")
        elif not isinstance(item, str) or not item.strip():
            raise ValueError(f"{key} must be a nonempty string")
        if field["type"] != "strings" and "pattern" in field and (not isinstance(item, str) or
                                   re.fullmatch(str(field["pattern"]), item) is None):
            raise ValueError(f"Invalid {key}")
        if "enum" in field:
            allowed = field["enum"]
            if not isinstance(allowed, list) or item not in allowed:
                raise ValueError(f"Invalid {key}")
    check_lifecycle(metadata)
    record_id = str(metadata["id"])
    if not path.name.startswith(record_id + "-") or path.suffix != ".feature":
        raise ValueError("Filename must start with the record ID followed by a hyphen")
    body = text[match.end():]
    document = Parser().parse(body)
    feature_value = document.get("feature")
    if feature_value is None:
        raise ValueError("Missing Gherkin Feature")
    feature = mapping(feature_value, "Feature")
    rules = [mapping(child["rule"], "Rule") for child in children(feature) if "rule" in child]
    if len(rules) != 1:
        raise ValueError("Each BRR must have exactly one Rule")
    if any("scenario" in child for child in children(feature)):
        raise ValueError("Scenarios must belong to the Rule")
    scenarios = [child["scenario"] for child in children(rules[0]) if "scenario" in child]
    if not scenarios:
        raise ValueError("The Rule must have one or more scenarios")
    return metadata, body


def local_file(root: Path, relative: str) -> Path:
    path = Path(relative)
    if path.is_absolute() or ".." in path.parts or path.as_posix() != relative:
        raise ValueError(f"Invalid registry path: {relative}")
    target = root / path
    for component in (target, *target.parents):
        if component == root:
            break
        if component.is_symlink():
            raise ValueError(f"Symlink registry path: {relative}")
    if not target.is_file():
        raise ValueError(f"Missing registry file: {relative}")
    return target


def raise_walk_error(error: OSError) -> None:
    raise error


def read_registry(root: Path) -> dict[str, tuple[dict[str, object], str]]:
    registry = load_yaml(local_file(root, "registry.yaml").read_text(encoding="utf-8"))
    if set(registry) != {"version", "domains", "rules"} or type(registry["version"]) is not int or registry["version"] != 1:
        raise ValueError("Registry requires version: 1, domains, and rules")
    domains = mapping(registry["domains"], "Registry domains")
    rules = mapping(registry["rules"], "Registry rules")
    if not domains or not rules:
        raise ValueError("Initialize the registry only with the first approved record")
    prefixes: set[str] = set()
    for domain, prefix in domains.items():
        if re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", domain) is None:
            raise ValueError("Invalid registry domain")
        if not isinstance(prefix, str) or re.fullmatch(r"[A-Z][A-Z0-9]*", prefix) is None or prefix in prefixes:
            raise ValueError("Domain prefixes must be unique uppercase strings")
        prefixes.add(prefix)
        local_file(root, f"domains/{domain}/glossary.md")
    records: dict[str, tuple[dict[str, object], str]] = {}
    paths: set[Path] = set()
    for record_id, relative in rules.items():
        if not isinstance(relative, str):
            raise ValueError("Registry rule paths must be strings")
        path = local_file(root, relative)
        metadata, body = read_record(path)
        domain = str(metadata["domain"])
        if record_id != metadata["id"]:
            raise ValueError("Registry ID differs from record ID")
        if domain not in domains or not record_id.startswith(f"BRR-{domains[domain]}-"):
            raise ValueError("Record ID must match its registered domain prefix")
        if path.parent != root / "domains" / domain / "rules":
            raise ValueError("Record path must match its registered domain")
        if path in paths:
            raise ValueError("Duplicate registry path")
        records[record_id] = (metadata, body)
        paths.add(path)
    for directory, folders, files in os.walk(root, onerror=raise_walk_error):
        parent = Path(directory)
        if any((parent / name).is_symlink() for name in folders + files):
            raise ValueError("Symlinks inside a BRR registry are not supported")
        for name in files:
            if name.endswith(".feature") and parent / name not in paths:
                raise ValueError(f"Unregistered record: {parent / name}")
    return records


def validate(target: Path) -> dict[str, tuple[dict[str, object], str]]:
    if target.is_symlink():
        raise ValueError("Symlink targets are not supported")
    if target.is_dir():
        return read_registry(target)
    metadata, body = read_record(target)
    return {str(metadata["id"]): (metadata, body)}


def check_history(current: dict[str, tuple[dict[str, object], str]],
                  baseline: dict[str, tuple[dict[str, object], str]]) -> None:
    for record_id, (old, body) in baseline.items():
        if record_id not in current:
            raise ValueError(f"Stable record ID removed: {record_id}")
        new, new_body = current[record_id]
        if old["domain"] != new["domain"]:
            raise ValueError(f"Stable record domain changed: {record_id}")
        old_status, new_status = str(old["status"]), str(new["status"])
        if old_status != new_status and new_status not in TRANSITIONS[old_status]:
            raise ValueError(f"Illegal lifecycle transition {old_status} -> {new_status}: {record_id}")
        for field in ("effective_from", "effective_until"):
            if field in old and old[field] != new.get(field):
                raise ValueError(f"Recorded {field} changed: {record_id}")
        if old_status in FROZEN_STATUSES:
            if body != new_body:
                raise ValueError(f"Frozen approved behavior changed: {record_id}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="Single .feature file or BRR registry root")
    parser.add_argument("--baseline", type=Path, help="Explicit prior snapshot of the same record or registry")
    args = parser.parse_args()
    try:
        current = validate(args.target)
        baseline = validate(args.baseline) if args.baseline is not None else {}
        if args.baseline is not None:
            if args.target.is_dir() != args.baseline.is_dir():
                raise ValueError("Baseline must have the same scope as the target")
            check_history(current, baseline)
    except (OSError, UnicodeError, ValueError, yaml.YAMLError,
            CompositeParserException, ParserException) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    historical = "passed (explicit snapshot)" if args.baseline else "unperformed (no explicit baseline)"
    print(f"structural: passed; historical: {historical}; human approval: unverified")
    uncovered = [record_id for record_id, (metadata, _) in current.items()
                 if metadata["status"] in FROZEN_STATUSES and
                 (record_id not in baseline or baseline[record_id][0]["status"] not in FROZEN_STATUSES)]
    preservation = ("incomplete (no approved baseline for " + ", ".join(uncovered) + ")" if uncovered
                    else "passed (explicit snapshot)" if args.baseline else "unperformed (no explicit baseline)")
    print(f"approved-body preservation: {preservation}")
    effective = [record_id for record_id, (metadata, _) in current.items() if metadata["status"] == "effective"]
    print("currently applicable: " + (", ".join(effective) or "none"))
    withdrawn = [record_id for record_id, (metadata, _) in current.items()
                 if metadata["status"] in {"deprecated", "retired"}]
    if withdrawn:
        print("withdrawn: " + ", ".join(withdrawn) + "; potential policy gap requires explicit human resolution")
    print("human lifecycle/relationship authorization: unverified; durable audit: unverified (report uncommitted transitions)")
    if any(metadata.get("related_architecture_decisions") for metadata, _ in current.values()):
        print("relationship targets: unverified (ADR records outside BRR validation scope)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
