import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { readMessages, textOf } from "../frontends/messages.ts";
import { readTrace } from "../frontends/trace.ts";
import { readVerdict } from "../frontends/verdict.ts";
import { findEverystate, PINNED_FLAGS } from "../run.ts";
import { alone, properties } from "./tlc.ts";

// Equivalence between everystate and TLC. The corpus test needs only everystate: its expected
// report.md and chart.mmd were recorded from TLC. The live test runs both checkers on every corpus
// config and on each of its rules alone, and compares exit status, state counts, the broken rule
// and the counterexample. For random specs, run the whole suite with STATECHART_CHECKER=everystate
// and TLA2TOOLS set: the differential and plain-TLC tests then check statechart on everystate
// against plain TLC.

const here = path.dirname(fileURLToPath(import.meta.url));
const corpus = path.join(here, "corpus");
const everystate = await findEverystate(os.tmpdir(), false);
const noEverystate =
  !everystate && "set EVERYSTATE or `mise install github:mattzcarey/everystate` to run everystate";
const read = (file: string) => fs.readFileSync(file, "utf8");

for (const name of fs.readdirSync(corpus)) {
  test(`${name} gives TLC's committed chart and report on everystate`, { skip: noEverystate }, () => {
    const dir = path.join(corpus, name);
    const out = path.join(fs.mkdtempSync(path.join(os.tmpdir(), "statechart-everystate-")), "out");
    const view = path.join(dir, "view.mjs");
    const r = spawnSync(
      process.execPath,
      [
        "--disable-warning=ExperimentalWarning",
        path.join(here, "../statechart.ts"),
        path.join(dir, `${name}.tla`),
        ...(fs.existsSync(view) ? ["--view", view] : []),
        "--out",
        out,
      ],
      {
        encoding: "utf8",
        env: { ...process.env, STATECHART_CHECKER: "everystate", EVERYSTATE: everystate || "" },
      },
    );
    assert.equal(r.stderr, "");
    const first = path.join(dir, "verdict-1.exit");
    const plain = fs.existsSync(first) ? Number(read(first)) : 0;
    assert.equal(r.status, plain === 0 ? 0 : [11, 12, 13].includes(plain) ? 1 : 2);
    assert.equal(read(path.join(out, "report.md")), read(path.join(dir, "report.md")));
    assert.equal(read(path.join(out, "chart.mmd")), read(path.join(dir, "chart.mmd")));
  });
}

function rulesOf(cfg: string) {
  const names: string[] = [];
  let section = "";
  let deadlock = true;
  for (const line of cfg.split("\n")) {
    section = line.match(/^[A-Z_]+/)?.[0] ?? section;
    const words = line.trim().split(/\s+/).filter((w) => w && w !== section);
    if (/^INVARIANTS?$/.test(section)) names.push(...words);
    if (section === "CHECK_DEADLOCK" && words.includes("FALSE")) deadlock = false;
  }
  return [...names, ...properties(cfg), ...(deadlock ? ["NoDeadlock"] : [])];
}

const GENERATED = /(\d+) states generated/;

function answer(r: { status: number | null; stdout: string; stderr: string }) {
  const messages = [...readMessages(r.stdout)];
  let generated = 0;
  for (const m of messages)
    if (typeof m !== "string") generated = Math.max(generated, Number(GENERATED.exec(textOf(m))?.[1] ?? 0));
  return {
    status: r.status,
    ...readVerdict(messages),
    generated,
    trace: readTrace(messages),
  };
}

const skipLive =
  noEverystate || (!process.env.TLA2TOOLS && "set TLA2TOOLS to the path of tla2tools.jar to run TLC");

for (const name of fs.readdirSync(corpus)) {
  test(`${name}: everystate answers every rule as TLC does`, { skip: skipLive }, () => {
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), "statechart-equiv-"));
    try {
      fs.cpSync(path.join(corpus, name), dir, { recursive: true });
      const cfg = read(path.join(dir, `${name}.cfg`));
      const configs = new Map([["as-written", cfg]]);
      for (const rule of rulesOf(cfg)) configs.set(rule, alone(cfg, rule));
      for (const [label, text] of configs) {
        const file = path.join(dir, `equiv-${configs.size}-${label}.cfg`);
        fs.writeFileSync(file, text);
        const run = (checker: "tlc" | "everystate") => {
          const meta = fs.mkdtempSync(path.join(dir, `meta-${checker}-`));
          const args = [
            `-Djava.io.tmpdir=${meta}`,
            "-cp",
            String(process.env.TLA2TOOLS),
            "tlc2.TLC",
            "-tool",
            ...PINNED_FLAGS,
            "-config",
            file,
            "-metadir",
            meta,
            name,
          ];
          return spawnSync(
            checker === "tlc" ? process.env.JAVA || "java" : String(everystate),
            checker === "tlc" ? args : ["java", ...args],
            { cwd: dir, encoding: "utf8", maxBuffer: 1 << 30 },
          );
        };
        const tlc = answer(run("tlc"));
        const es = answer(run("everystate"));
        assert.deepEqual(es, tlc, `${name} with ${label}`);
      }
    } finally {
      fs.rmSync(dir, { recursive: true, force: true });
    }
  });
}

test(
  "above the chart budget, a model with parameterized actions gets the same report and chart on both checkers",
  { skip: skipLive },
  () => {
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), "statechart-equiv-"));
    try {
      fs.cpSync(path.join(corpus, "TwoPhase"), dir, { recursive: true });
      const cfg = path.join(dir, "TwoPhase.cfg");
      fs.writeFileSync(cfg, read(cfg).replace("RM = {r1, r2}", "RM = {r1, r2, r3, r4}"));
      const chart = (checker: string) => {
        const out = path.join(dir, `out-${checker}`);
        const r = spawnSync(
          process.execPath,
          [
            "--disable-warning=ExperimentalWarning",
            path.join(here, "../statechart.ts"),
            path.join(dir, "TwoPhase.tla"),
            "--out",
            out,
          ],
          {
            encoding: "utf8",
            env: { ...process.env, STATECHART_CHECKER: checker, EVERYSTATE: everystate || "" },
          },
        );
        assert.equal(r.stderr, "");
        assert.equal(r.status, 1);
        return { report: read(path.join(out, "report.md")), chart: read(path.join(out, "chart.mmd")) };
      };
      const tlc = chart("tlc");
      assert.match(tlc.report, /more than the chart budget of 500/);
      assert.deepEqual(chart("everystate"), tlc);
    } finally {
      fs.rmSync(dir, { recursive: true, force: true });
    }
  },
);

test("a spec that everystate cannot read names the way to SANY's line and column", { skip: noEverystate }, () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "statechart-everystate-"));
  try {
    const spec = path.join(dir, "Broken.tla");
    fs.writeFileSync(spec, "---- MODULE Broken ----\nVARIABLE x\nInit == x = 0\nNext == x' = y\n====\n");
    fs.writeFileSync(path.join(dir, "Broken.cfg"), "INIT Init\nNEXT Next\n");
    const r = spawnSync(
      process.execPath,
      ["--disable-warning=ExperimentalWarning", path.join(here, "../statechart.ts"), spec, "--out", path.join(dir, "out")],
      { encoding: "utf8", env: { ...process.env, STATECHART_CHECKER: "everystate", EVERYSTATE: everystate || "" } },
    );
    assert.equal(r.status, 2);
    assert.match(r.stderr, /^everystate could not read .*Broken\.tla \(exit 1\):\nUnknown operator: `y'\./);
    assert.match(r.stderr, /rerun with STATECHART_CHECKER=tlc\.\n$/);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});
