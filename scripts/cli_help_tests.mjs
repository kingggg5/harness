#!/usr/bin/env node
// Every launcher command documents itself: `--help` exits 0, prints a description, and lists help for each
// subcommand. Command semantics live in the CLI, next to the code that enforces them, instead of in reference prose.

import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const launcher = join(root, "bin", "harness.js");
const source = readFileSync(launcher, "utf8");
const projectCommands = [...source.matchAll(/^\t"?([a-z-]+)"?: \{ script:/gm)].map((match) => match[1]);
const memoryBlock = source.match(/const MEMORY_COMMANDS = new Set\(\[([\s\S]*?)\]\)/);
const memoryCommands = memoryBlock ? [...memoryBlock[1].matchAll(/"([a-z-]+)"/g)].map((match) => match[1]) : [];
const commands = [...projectCommands, ...memoryCommands];

const problems = [];
if (projectCommands.length < 20 || memoryCommands.length < 8) problems.push("could not read the launcher's command table");
for (const command of commands) {
	const result = spawnSync(process.execPath, [launcher, command, "--help"], {
		cwd: root,
		encoding: "utf8",
		env: { ...process.env, PYTHONIOENCODING: "utf-8" },
		timeout: 30000,
		windowsHide: true,
	});
	if (result.status !== 0) {
		problems.push(`${command}: --help exited ${result.status}`);
		continue;
	}
	const text = result.stdout.replace(/\r\n/g, "\n");
	const afterUsage = text.split(/\n\n/).slice(1).find((block) => block.trim());
	if (!afterUsage || /^(options|positional arguments):/.test(afterUsage.trim())) {
		problems.push(`${command}: --help has no description paragraph`);
	}
	const subcommands = text.match(/\{([a-z0-9,-]+)\} \.\.\./);
	if (subcommands) {
		for (const name of subcommands[1].split(",")) {
			if (!new RegExp(`^ {4}${name.replace(/-/g, "\\-")}(?: {2,}|\\n {20,})\\S`, "m").test(text)) {
				problems.push(`${command}: subcommand ${name} has no help text`);
			}
		}
	}
}

// Every command shown in examples/README.md runs against its fixture, so the index cannot drift from the code.
const examples = readFileSync(join(root, "examples", "README.md"), "utf8");
const exampleCommands = [...examples.matchAll(/`harness ([^`]+)`/g)].map((match) => match[1]);
if (exampleCommands.length < 5) problems.push("examples/README.md lists fewer than five runnable commands");
for (const command of exampleCommands) {
	const args = command.replace("\"<question>\"", "pricing").split(/\s+/);
	const result = spawnSync(process.execPath, [launcher, ...args], {
		cwd: root,
		encoding: "utf8",
		env: { ...process.env, PYTHONIOENCODING: "utf-8" },
		timeout: 60000,
		windowsHide: true,
	});
	if (result.status !== 0) problems.push(`examples/README.md command failed (${result.status}): harness ${command}`);
}

if (problems.length) {
	console.error(`CLI help tests failed:\n- ${problems.join("\n- ")}`);
	process.exit(1);
}
console.log(`CLI help tests passed: ${commands.length} commands print a description and help for every subcommand.`);
