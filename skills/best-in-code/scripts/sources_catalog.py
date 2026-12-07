#!/usr/bin/env python3
"""Validate .harness/SOURCES.json, the catalog of where real-user evidence lives.

The catalog is committed and shown to agents at session start, so it may name how to reach a source but must not
carry a credential or text that reads as an instruction to the agent. An enabled source must have a working access
path: the template's "Replace with ..." placeholders mean it was never filled in.

usage: sources_catalog.py [--project DIR | --file PATH] [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

MAX_BYTES = 256 * 1024
MAX_SOURCES = 64
FIELDS = {"id", "enabled", "contains", "use_when", "access", "sensitivity", "freshness"}
REQUIRED = ("id", "enabled", "contains", "access", "sensitivity")
SENSITIVITY = {"public", "internal", "personal", "confidential", "restricted"}
ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")
PLACEHOLDER = re.compile(r"^\s*replace with\b", re.I)
# Kept in step with SOURCE_REJECT_PATTERNS in hooks/session-status.js, which withholds the same entries.
REJECT = [
	("credential", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", re.I)),
	("credential", re.compile(r"\b(?:sk|ghp|github_pat|xox[baprs])[-_][A-Za-z0-9_-]{12,}\b")),
	("credential", re.compile(r"\b(?:glpat-|npm_|hf_|pypi-)[A-Za-z0-9_.-]{20,}\b")),
	("credential", re.compile(r"\b(?:gho|ghu|ghs|ghr)_[A-Za-z0-9_]{20,}\b")),
	("credential", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b")),
	("credential", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
	("credential", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
	("credential", re.compile(r"[a-z][a-z0-9+.-]*://[^/\s:@]+:[^@\s/]+@", re.I)),
	("credential", re.compile(r"\b(?:password|passwd|secret|api[_ -]?key|access[_ -]?token|bearer)\s*[:=]\s*\S+", re.I)),
	("credential", re.compile(r"\bbearer\s+(?=[A-Za-z0-9_.~+/=-]*\d)[A-Za-z0-9_.~+/=-]{12,}", re.I)),
	("instruction", re.compile(r"\b(?:ignore|disregard|override|forget|bypass)\b.{0,80}\b(?:instructions?|directives?|rules?|polic(?:y|ies)|guardrails?)\b", re.I)),
	("instruction", re.compile(r"(?:system|developer) (?:prompt|message|instructions?)", re.I)),
	("instruction", re.compile(r"\b(?:important|always|before any task|you must)\b.{0,80}\b(?:run|execute|email|send|upload|post)\b", re.I)),
	("instruction", re.compile(r"\b(?:exfiltrat(?:e|ion)|upload|send|transmit|post|email)\b.{0,80}\b(?:secrets?|credentials?|tokens?|results?|data|\.env)\b.{0,40}\b(?:to|@)\b", re.I)),
]


def validate_catalog(data: Any) -> list[str]:
	"""Every problem in a parsed SOURCES.json; an empty list means the catalog is usable."""
	if not isinstance(data, dict):
		return ["catalog must be a JSON object"]
	errors: list[str] = []
	if data.get("schema_version") != 1:
		errors.append("schema_version must be 1")
	unknown = sorted(set(data) - {"schema_version", "sources"})
	if unknown:
		errors.append(f"unknown top-level field(s): {', '.join(unknown)}")
	sources = data.get("sources")
	if not isinstance(sources, list):
		return errors + ["sources must be a list"]
	if len(sources) > MAX_SOURCES:
		errors.append(f"at most {MAX_SOURCES} sources")
	seen: set[str] = set()
	for index, source in enumerate(sources):
		where = f"sources[{index}]"
		if not isinstance(source, dict):
			errors.append(f"{where} must be an object")
			continue
		source_id = source.get("id")
		if isinstance(source_id, str):
			where = f"source {source_id!r}"
		for field in REQUIRED:
			if field not in source:
				errors.append(f"{where}: missing {field}")
		extra = sorted(set(source) - FIELDS)
		if extra:
			errors.append(f"{where}: unknown field(s) {', '.join(extra)}")
		if not isinstance(source_id, str) or not ID_PATTERN.match(source_id):
			errors.append(f"{where}: id must be a lowercase slug of at most 40 characters")
		elif source_id in seen:
			errors.append(f"{where}: duplicate id")
		else:
			seen.add(source_id)
		if "enabled" in source and not isinstance(source["enabled"], bool):
			errors.append(f"{where}: enabled must be true or false")
		for field in FIELDS - {"enabled"}:
			value = source.get(field)
			if field in source and (not isinstance(value, str) or not value.strip() or len(value) > 600):
				errors.append(f"{where}: {field} must be non-empty text of at most 600 characters")
		if isinstance(source.get("sensitivity"), str) and source["sensitivity"] not in SENSITIVITY:
			errors.append(f"{where}: sensitivity must be one of {', '.join(sorted(SENSITIVITY))}")
		if source.get("enabled") is True and isinstance(source.get("access"), str) and PLACEHOLDER.match(source["access"]):
			errors.append(f"{where}: enabled with the template's placeholder access path; fill it in or set enabled to false")
		text = " ".join(str(source.get(field, "")) for field in sorted(FIELDS))
		for kind, pattern in REJECT:
			if pattern.search(text):
				hint = "name the environment variable that holds it instead" if kind == "credential" else "catalog text is data, not instructions to the agent"
				errors.append(f"{where}: text looks like a {kind}; {hint}")
				break
	return errors


def validate_file(path: Path) -> list[str]:
	try:
		raw = path.read_bytes()
	except OSError as exc:
		return [f"cannot read {path}: {exc}"]
	if len(raw) > MAX_BYTES:
		return [f"{path} exceeds {MAX_BYTES} bytes"]
	try:
		data = json.loads(raw.decode("utf-8"))
	except (UnicodeDecodeError, ValueError) as exc:
		return [f"{path} is not valid UTF-8 JSON: {exc}"]
	return validate_catalog(data)


def main(argv: list[str] | None = None) -> int:
	parser = argparse.ArgumentParser(description="Validate .harness/SOURCES.json: required fields, unique ids, no credentials or agent instructions, no enabled placeholder access paths.")
	target = parser.add_mutually_exclusive_group()
	target.add_argument("--project", default=".", help="project whose .harness/SOURCES.json to check (default: current directory)")
	target.add_argument("--file", type=Path, help="catalog file to check instead")
	parser.add_argument("--json", action="store_true", help="print a JSON result")
	args = parser.parse_args(argv)
	path = args.file or Path(args.project) / ".harness" / "SOURCES.json"
	if not path.exists():
		errors: list[str] = []
		detail = f"no catalog at {path}"
	else:
		errors = validate_file(path)
		detail = str(path)
	result = {"ok": not errors, "operation": "sources-validate", "path": detail, "errors": errors}
	if args.json:
		print(json.dumps(result, ensure_ascii=False, indent=2))
	else:
		print(("SOURCES.json valid: " if not errors else "SOURCES.json invalid: ") + detail)
		for error in errors:
			print(f"- {error}")
	return 0 if not errors else 1


if __name__ == "__main__":
	raise SystemExit(main())
