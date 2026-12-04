# Checking a statechart

Choose variables and bounds that preserve the behavior at issue. A scratch
directory is convenient for exploratory models. Keep outputs separate from
existing work.

- State predicates can be checked as TLC `INVARIANT`s. A rule about progress
  over time may need a temporal property. Extra state can make relevant
  history visible. Smaller constants can make exhaustive exploration feasible.
- Defining `Next` as a disjunction of named actions makes traces easier to follow.
  To keep deadlock checking enabled for a model with legitimate terminal states,
  add a terminal-only action that leaves the variables unchanged, for example
  `Done == phase \in {"paid", "failed"} /\ UNCHANGED vars`.
- A `--view` module can label states and steps in the reader's terms. See
  [view options and projection rules](view.md) for grouping,
  parallel regions and suppressing arrows.

```sh
sh "<skill dir>/scripts/statechart" SPEC.tla [--config FILE] [--view FILE] [--out DIR]
```

The launcher works without an executable bit. On native Windows use
`node --disable-warning=ExperimentalWarning "<skill dir>/scripts/statechart.ts"`.
The config defaults to `SPEC.cfg`. Use a new or empty output directory.

The checker is [everystate](https://github.com/mattzcarey/everystate), a
TLC-compatible model checker with no Java. Set `EVERYSTATE` to an existing
0.4.2 binary to bypass mise. To use TLC instead, set `STATECHART_CHECKER=tlc`,
or set `TLA2TOOLS` to an existing jar and optionally `JAVA` to its Java binary
(Java 11+). If mise must install a checker, get a go-ahead unless the user
explicitly asked for a model check. TLC is useful when a result must come from the
reference checker or the spec needs what everystate lacks: Java module
overrides, labels and subexpression selectors, or more than a few million
states in memory. everystate reports only the first spec error, sometimes
without its line, so use TLC to locate errors in a spec that does not parse.

## Interpret and deliver

Read `report.md` for the outcome of each rule. Reports say "TLC" for either
checker. Exploration can continue after a violation to build the chart. When the initial verdict stops at a failure, follow-up
runs check remaining rules, with a 100,000-state cap on bounded reruns. Treat
`Rules not checked` as unresolved. With `CONSTRAINT`, `ACTION_CONSTRAINT`,
`VIEW`, or `SYMMETRY`, the [TLC reporting notes](tlc.md) explain limits on
coverage and how to interpret edges.

Above 500 states, the chart contains only counterexample paths. If there are
none, the run produces the report without a chart.

When available, `chart.mmd` can be shared directly or rendered. The
[Pele guide](render.md) explains how to preserve annotations in an image.
A short trace may explain a failure better than the whole chart.

The report's numbered paths and a rerunnable command with a fresh `--out`
can help someone check a surprising result. Explain assumptions, bounds,
and any omissions that affect interpretation. If a conclusion depends on
real code following a path, verify that link or flag it as unresolved.
