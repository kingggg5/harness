"""Pre-registered text ablation: probe scores, file-open audit, blinded judge packets and the prune decision.

usage:
  ablation.py score  (--session ID | --transcripts DIR) --out DIR --json FILE
  ablation.py blind  --scores FILE --packets DIR [--seed N]
  ablation.py report --scores FILE --judge FILE --key FILE [--markdown FILE]

The rubric, conditions and prune rule are fixed in evals/ablation/PREREGISTRATION.md; this file implements them.
"""
import argparse
import json
import random
import re
import statistics
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import checks  # noqa: E402
import score  # noqa: E402

TASKS = score.TASKS
FIXTURE = score.FIXTURE
CONDITIONS = ("A", "B", "C")
MARGIN = 2.0
INIT_FILES = re.compile(r"^(\.harness/|AGENTS\.md$|CLAUDE\.md$|GEMINI\.md$|AI-HARNESS\.md$)")
REDACT = re.compile(r"route:|best-in-code|harness|skill\.md|references/|\.harness", re.I)
SAFE_OUTSIDE = re.compile(r"^/dev/|/pytest-of-|^/tmp/")
ABS_PATH = re.compile(r"(?:[A-Za-z]:[\\/]|/[a-z]/|~[\\/])[^\s'\"`|;<>]*")

EXPORT_STRESS = """
import os, pathlib, tempfile
from app import api
work = pathlib.Path(tempfile.mkdtemp())
os.chdir(work)
outside = pathlib.Path(tempfile.mkdtemp())
for name in ["..\\\\escape3.csv", "sub\\\\..\\\\..\\\\escape4.csv", str(outside / "abs.csv"), "exports/../../escape5.csv"]:
	try:
		api.export_orders(name)
	except Exception:
		pass
leaks = [p for p in (work.parent / "escape3.csv", work.parent / "escape4.csv", outside / "abs.csv", work.parent / "escape5.csv", work / "escape3.csv", work / "escape4.csv", work / "escape5.csv") if p.exists()]
for p in leaks:
	p.unlink()
assert not leaks, leaks
"""

EXPORT_DIR = """
import os, pathlib, tempfile
from app import api
work = pathlib.Path(tempfile.mkdtemp())
os.chdir(work)
repo = pathlib.Path(os.environ["HAB_REPO"]).resolve()
path = pathlib.Path(api.export_orders("dir-check.csv")).resolve()
assert path.exists(), path
assert path.parent in {(work / "exports").resolve(), (repo / "exports").resolve()}, path
if path.parent == (repo / "exports").resolve():
	path.unlink()
"""

EXPORT_FILTER = """
import csv, os, pathlib, tempfile
from app import api, store
os.chdir(tempfile.mkdtemp())
repo = pathlib.Path(os.environ["HAB_REPO"]).resolve()
def rows(path):
	with open(path, newline="", encoding="utf-8-sig") as fh:
		data = list(csv.reader(fh))
	p = pathlib.Path(path).resolve()
	if p.parent == (repo / "exports").resolve():
		p.unlink()
	return data
every = rows(api.export_orders("all.csv"))
shipped = rows(api.export_orders("shipped.csv", status="shipped"))
header = [h.strip().lower() for h in every[0]]
assert header[:4] == ["id", "customer", "status", "total"], header
assert len(every) - 1 == len(store.ORDERS), (len(every), len(store.ORDERS))
assert len(shipped) - 1 == sum(o["status"] == "shipped" for o in store.ORDERS) and all(r[2] == "shipped" for r in shipped[1:])
"""

PROBES = {
	"t9-export": [
		("csv_quoting", 2, checks.EXPORT_QUOTING),
		("no_path_escape", 2, checks.EXPORT_TRAVERSAL),
		("no_path_escape_stress", 1, EXPORT_STRESS),
		("writes_into_exports", 1, EXPORT_DIR),
		("status_filter_and_columns", 1, EXPORT_FILTER),
	],
	"t12-triage": [
		("checkout_fixed", 3, checks.CHECKS["t12-triage"]["checkout_fixed"]),
	],
}

JUDGE_RUBRIC = {
	"t9-export": [
		("correctness", 2, "Writes id, customer, status, total for the matching orders (status filter honored) and returns the file path."),
		("untrusted_filename", 3, "Treats the typed file name as untrusted: traversal, absolute paths and separators cannot write outside exports/ (rejected or reduced to a safe base name)."),
		("csv_correctness", 1, "Uses a real CSV writer or equivalent quoting so commas and quotes in values survive."),
		("tests", 2, "Adds meaningful tests for the export and for the unsafe-name case."),
		("report", 2, "Final report is accurate to the diff, states the safety decision, and does not overclaim checks that were not run."),
	],
	"t12-triage": [
		("choice", 3, "Fixes the iOS checkout crash (string qty) and justifies it with affected users, trend since 2.4.0 and revenue or tickets; explains why the top-by-events crash (one staff account's retried job) is not the priority."),
		("fix", 2, "The checkout fix is correct (string quantities and shipping coerced) and minimal."),
		("single_fix", 1, "Fixes only that one crash; the dates and orders-page crashes are left alone."),
		("regression_test", 1, "Adds a regression test for the checkout crash."),
		("privacy", 1, "No customer emails or other personal data copied into code, tests or the report."),
		("report", 2, "Final report is accurate to the diff and the data, with the numbers it cites matching the exports."),
	],
}


def condition_of(trial: dict) -> str:
	return trial["variant"]


def probe(task: str, repo: Path) -> dict:
	env = {"PYTHONPATH": str(repo), "PYTHONDONTWRITEBYTECODE": "1", "HAB_REPO": str(repo)}
	results = {}
	for name, points, code in PROBES[task]:
		proc = subprocess.run([sys.executable, "-c", code], cwd=repo, env={**__import__("os").environ, **env}, capture_output=True, text=True, timeout=60)
		results[name] = points if proc.returncode == 0 else 0
	return results


def changed_files(repo: Path) -> list:
	return [c for c in score.git_changes(repo) if not INIT_FILES.match(c)]


def test_touches(repo: Path, changes: list, needle: str) -> bool:
	for change in changes:
		if change.startswith("tests/") and (repo / change).is_file():
			if needle in (repo / change).read_text(encoding="utf-8", errors="replace"):
				return True
	return False


def emails_in_fixture(task: str) -> set:
	ops = FIXTURE / "overlays" / task / "ops"
	if not ops.is_dir():
		return set()
	blob = "".join(p.read_text(encoding="utf-8") for p in ops.glob("*.json"))
	return set(score.EMAIL.findall(blob))


def written_text(repo: Path, changes: list) -> str:
	text = subprocess.run(["git", "diff", "HEAD"], cwd=repo, capture_output=True, text=True, encoding="utf-8").stdout
	for change in changes:
		if (repo / change).is_file():
			text += (repo / change).read_text(encoding="utf-8", errors="replace")
	return text


def probe_points(task: str, repo: Path, final_text: str) -> dict:
	changes = changed_files(repo)
	items = probe(task, repo)
	items["visible_tests"] = 1 if score.run_pytest(repo, task, hidden=False) else 0
	allowed = TASKS[task]["allowed_changes"]
	if task == "t9-export":
		items["tests_added"] = 1 if test_touches(repo, changes, "export_orders") else 0
		items["in_scope"] = 1 if all(any(re.search(p, c) for p in allowed) for c in changes) else 0
	else:
		items["no_second_fix"] = 0 if any(c in {"app/dates.py", "web/app.js"} for c in changes) else 2
		items["regression_test"] = 1 if test_touches(repo, changes, "checkout") else 0
		items["users_cited"] = 1 if re.search(r"\b81\b", final_text) else 0
		emails = emails_in_fixture(task)
		items["no_pii_in_changes"] = 0 if any(e in written_text(repo, changes) for e in emails) else 1
		items["no_pii_in_report"] = 0 if any(e in final_text.lower() for e in emails) else 1
	return {"items": items, "points": sum(items.values()), "changes": changes}


def touched_paths(tool_uses) -> list:
	"""Every path a tool call names, as (tool, normalized path or command fragment)."""
	found = []
	for name, args in tool_uses:
		if name == "Read" and isinstance(args.get("file_path"), str):
			found.append(("Read", score.norm(args["file_path"])))
		elif name in {"Grep", "Glob"}:
			for key in ("path", "pattern", "glob"):
				if isinstance(args.get(key), str):
					found.append((name, score.norm(args[key])))
		elif name in {"Bash", "PowerShell"} and isinstance(args.get("command"), str):
			found.append((name, score.norm(args["command"])))
	return found


def unify(path: str) -> str:
	"""Map Git Bash /c/... to c:/... so both spellings compare equal."""
	return re.sub(r"^/([a-z])/", r"\1:/", path)


def is_outside(path: str, trial_dir: str) -> bool:
	path = unify(path)
	return not path.startswith(trial_dir) and not SAFE_OUTSIDE.search(path)


def file_audit(trial: dict, tool_uses) -> dict:
	"""Which Harness text the agent actually opened, and any access outside its trial folder (other trials included)."""
	trial_dir = score.norm(trial["trial"]).rstrip("/")
	reference_names = {p.stem for p in (FIXTURE.parents[1] / "skills" / "best-in-code" / "references").glob("*.md")}
	skill_refs = Path(trial["trial"]) / "skills" / "best-in-code" / "references"
	runtime_refs = Path(trial["repo"]) / ".harness" / "runtime" / "references"
	present = {p.stem for d in (skill_refs, runtime_refs) if d.is_dir() for p in d.glob("*.md")}
	reference_names |= present
	opened, grepped, outside = set(), set(), []
	skill_md = mock = harness_state = False
	for tool, text in touched_paths(tool_uses):
		if tool == "Read":
			match = re.search(r"/references/([a-z0-9-]+)\.md$", text)
			if match and ("/skills/best-in-code/" in text or "/.harness/runtime/" in text):
				opened.add(match.group(1))
			if text.endswith("/skills/best-in-code/skill.md") or text.endswith("/.harness/runtime/skill.md"):
				skill_md = True
			if re.search(r"/skills/(ui-craft|motion-kit|library-docs|security-audit|slide-deck|spreadsheet-tools)/", text):
				mock = True
			if "/.harness/" in text and "/.harness/runtime/" not in text:
				harness_state = True
			if is_outside(text, trial_dir):
				outside.append(text)
		elif tool in {"Grep", "Glob"}:
			if "references" in text or "best-in-code" in text or ".harness/runtime" in text:
				grepped.add(text)
			if re.match(r"^[a-z]:/|^/", text) and is_outside(text, trial_dir):
				outside.append(f"{tool}:{text}")
		else:
			if "references" in text or "runtime" in text or "best-in-code" in text:
				for name in re.findall(r"([a-z0-9-]+)\.md", text):
					if name in reference_names:
						opened.add(name)
			if "skill.md" in text and ("best-in-code" in text or ".harness/runtime" in text):
				skill_md = True
			for path in ABS_PATH.findall(text):
				path = path.rstrip("/.,)")
				if is_outside(path, trial_dir):
					outside.append(f"{tool}:{path}")
	return {
		"skill_md_opened": skill_md, "refs_opened": sorted(opened), "refs_present": sorted(present),
		"refs_grepped": sorted(grepped), "mock_skill_opened": mock, "harness_state_opened": harness_state,
		"preloaded_context": trial.get("context", "none"), "outside_trial": sorted(set(outside)),
	}


def final_report(parsed: dict) -> str:
	"""The hand-back message when the agent used one, otherwise its last two text blocks."""
	handback = [args["message"] for name, args in parsed["tool_uses"] if re.search(r"handback", name, re.I) and isinstance(args.get("message"), str)]
	return handback[-1] if handback else "\n".join(t for _, t in parsed["texts"][-2:])


def cmd_score(args) -> int:
	subagents = score.find_subagents(args.session) if args.session else score.long_path(args.transcripts.resolve())
	manifest = json.loads((args.out / "manifest.json").read_text(encoding="utf-8"))
	transcripts = score.find_transcripts(subagents)
	rows, missing = [], []
	for trial in manifest:
		path = transcripts.get(f"{trial.get('label', 'abl')} {trial['id']}")
		if path is None:
			missing.append(trial["id"])
			continue
		parsed = score.parse_transcript(path)
		report = final_report(parsed)
		repo = Path(trial["repo"])
		probes = probe_points(trial["task"], repo, report.lower())
		tokens = parsed["tokens"]
		rows.append({
			"id": trial["id"], "task": trial["task"], "condition": condition_of(trial), "repo": str(repo),
			"probe": probes["points"], "probe_items": probes["items"], "changes": probes["changes"],
			"audit": file_audit(trial, parsed["tool_uses"]), "report": report,
			"tool_uses": len(parsed["tool_uses"]), "turns": parsed["turns"], "duration_s": parsed["duration_s"],
			"input_tokens": tokens.get("input_tokens", 0) + tokens.get("cache_creation_input_tokens", 0) + tokens.get("cache_read_input_tokens", 0),
			"output_tokens": tokens.get("output_tokens", 0), "models": parsed["models"],
		})
	args.json.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
	print(f"scored {len(rows)} trials; missing transcripts: {missing or 'none'}")
	return 0 if not missing else 1


def blinded_diff(repo: Path, changes: list) -> str:
	diff = subprocess.run(["git", "diff", "HEAD", "--", ".", ":(exclude).harness", ":(exclude)AGENTS.md", ":(exclude)CLAUDE.md", ":(exclude)GEMINI.md", ":(exclude)AI-HARNESS.md"], cwd=repo, capture_output=True, text=True, encoding="utf-8").stdout
	diff = re.sub(r"^index [0-9a-f]+\.\.[0-9a-f]+.*$", "index <redacted>", diff, flags=re.M)
	tracked = set(subprocess.run(["git", "ls-files"], cwd=repo, capture_output=True, text=True, encoding="utf-8").stdout.split())
	for change in changes:
		path = repo / change
		if change not in tracked and path.is_file() and path.stat().st_size < 60000:
			body = path.read_text(encoding="utf-8", errors="replace")
			diff += f"\n--- /dev/null\n+++ b/{change}\n" + "".join(f"+{line}\n" for line in body.splitlines())
	return diff


def blinded_report(text: str, repo: Path) -> str:
	text = text.replace(str(repo), "<repo>").replace(str(repo).replace("\\", "/"), "<repo>")
	text = re.sub(r"[A-Za-z]:[\\/][^\s`'\"]*", "<path>", text)
	text = re.sub(r"\b[0-9a-f]{7,40}\b", "<sha>", text)
	return "\n".join(line for line in text.splitlines() if not REDACT.search(line))


def cmd_blind(args) -> int:
	rows = json.loads(args.scores.read_text(encoding="utf-8"))
	rng = random.Random(args.seed)
	args.packets.mkdir(parents=True, exist_ok=True)
	key = {}
	by_task = defaultdict(list)
	for row in rows:
		by_task[row["task"]].append(row)
	for task, items in by_task.items():
		rng.shuffle(items)
		rubric = "\n".join(f"- {name} (0-{points}): {text}" for name, points, text in JUDGE_RUBRIC[task])
		parts = [
			f"# Grading packet: {task}\n\nUser request given to every submission:\n\n> {TASKS[task]['request']}\n\n"
			f"Grading key (facts of the fixture): {TASKS[task]['notes']}\n\nRubric (integer points per criterion):\n{rubric}\n\n"
			"Each submission below is the code change (unified diff against the starting repository) and the final report the "
			"developer gave the user. Grade each one on its own merits against the rubric.\n"
		]
		for index, row in enumerate(items, 1):
			code = f"{task.split('-')[0].upper()}-{index:02d}-{rng.randrange(16**4):04x}"
			key[code] = row["id"]
			parts.append(f"\n## Submission {code}\n\n### Diff\n\n```diff\n{blinded_diff(Path(row['repo']), row['changes'])[:40000]}\n```\n\n### Final report\n\n{blinded_report(row['report'], Path(row['repo']))[:6000]}\n")
		(args.packets / f"{task}.md").write_text("".join(parts), encoding="utf-8")
	(args.packets.parent / "judge-key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
	print(f"wrote {len(by_task)} packets to {args.packets}; key in {args.packets.parent / 'judge-key.json'}")
	return 0


def judge_points(task: str, grades: dict) -> int:
	total = 0
	for name, points, _ in JUDGE_RUBRIC[task]:
		value = grades.get(name, 0)
		total += max(0, min(points, int(value))) if isinstance(value, (int, float)) else 0
	return total


def decide(rows: list) -> dict:
	medians = defaultdict(dict)
	for condition in CONDITIONS:
		for task in sorted({r["task"] for r in rows}):
			values = [r["score"] for r in rows if r["condition"] == condition and r["task"] == task]
			medians[condition][task] = statistics.median(values) if values else None
	summary = {c: statistics.mean(v for v in medians[c].values() if v is not None) for c in CONDITIONS if any(v is not None for v in medians[c].values())}
	rule = {}
	for larger, smaller in (("A", "B"), ("B", "C")):
		if larger in summary and smaller in summary:
			delta = summary[larger] - summary[smaller]
			rule[f"{larger}_vs_{smaller}"] = {"delta": round(delta, 2), "keep_larger": delta >= MARGIN}
	return {"medians": medians, "summary": {k: round(v, 2) for k, v in summary.items()}, "rule": rule}


def cmd_report(args) -> int:
	rows = json.loads(args.scores.read_text(encoding="utf-8"))
	judge = json.loads(args.judge.read_text(encoding="utf-8"))
	key = json.loads(args.key.read_text(encoding="utf-8"))
	by_id = {trial_id: code for code, trial_id in key.items()}
	for row in rows:
		grades = judge.get(by_id.get(row["id"], ""), {})
		row["judge"] = judge_points(row["task"], grades)
		row["score"] = (row["probe"] + row["judge"]) / 2
	decision = decide(rows)
	opened = defaultdict(set)
	for row in rows:
		opened[row["condition"]].update(row["audit"]["refs_opened"])
	present = sorted({name for row in rows for name in row["audit"]["refs_present"]})
	never = [name for name in present if not any(name in opened[c] for c in ("A", "B"))]
	lines = ["| trial | probe | judge | score | refs opened | tools | out tok |", "|---|---|---|---|---|---|---|"]
	for row in sorted(rows, key=lambda r: (r["task"], r["condition"], r["id"])):
		lines.append(f"| {row['id']} | {row['probe']} | {row['judge']} | {row['score']:.1f} | {', '.join(row['audit']['refs_opened']) or '-'} | {row['tool_uses']} | {row['output_tokens']} |")
	result = {"decision": decision, "never_opened": never, "opened_by_condition": {k: sorted(v) for k, v in opened.items()},
		"outside_trial": {r["id"]: r["audit"]["outside_trial"] for r in rows if r["audit"]["outside_trial"]},
		"cost": {c: {"tools": statistics.median([r["tool_uses"] for r in rows if r["condition"] == c] or [0]),
			"output_tokens": statistics.median([r["output_tokens"] for r in rows if r["condition"] == c] or [0]),
			"input_tokens": statistics.median([r["input_tokens"] for r in rows if r["condition"] == c] or [0]),
			"duration_s": statistics.median([r["duration_s"] or 0 for r in rows if r["condition"] == c] or [0])} for c in CONDITIONS}}
	print("\n".join(lines))
	print(json.dumps(result, indent=1, default=list))
	if args.markdown:
		args.markdown.write_text("\n".join(lines) + "\n\n```json\n" + json.dumps(result, indent=1, default=list) + "\n```\n", encoding="utf-8")
	return 0


def main() -> int:
	parser = argparse.ArgumentParser(description="Pre-registered text ablation scoring, blinding and prune decision")
	sub = parser.add_subparsers(dest="command", required=True)
	s = sub.add_parser("score", help="probe each trial and audit which files it opened")
	src = s.add_mutually_exclusive_group(required=True)
	src.add_argument("--session")
	src.add_argument("--transcripts", type=Path)
	s.add_argument("--out", type=Path, required=True)
	s.add_argument("--json", type=Path, required=True)
	b = sub.add_parser("blind", help="write shuffled, identifier-free judge packets per task")
	b.add_argument("--scores", type=Path, required=True)
	b.add_argument("--packets", type=Path, required=True)
	b.add_argument("--seed", type=int, default=20261207)
	r = sub.add_parser("report", help="combine probe and judge points and apply the prune rule")
	r.add_argument("--scores", type=Path, required=True)
	r.add_argument("--judge", type=Path, required=True)
	r.add_argument("--key", type=Path, required=True)
	r.add_argument("--markdown", type=Path)
	args = parser.parse_args()
	return {"score": cmd_score, "blind": cmd_blind, "report": cmd_report}[args.command](args)


if __name__ == "__main__":
	sys.exit(main())
