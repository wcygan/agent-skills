# Render a chart

For SVG output, one option is [Pele](https://pele.run/api). With
`pele@1.9.0`, large charts can exceed the default rendering limits.
One set of options for `render` on a large, trusted input is
`{ limit: 1_000_000, outputLimit: 8_000_000, maxEdges: 10_000 }`.
Choose limits that fit the actual graph and resources. If Pele raises a `PeleError`,
the Mermaid source and error can help someone reproduce the problem.

## Colors

Pele ignores Mermaid `theme` and `themeVariables`. Set its `--pele-*` CSS variables on `.pele`. https://pele.run/theming lists them. The command gives each state the color class of its group, such as `class sN teal`. It marks each bad state with `class sN breaks` or `class sN mayBreak`, each state on the shortest path to a bug with `class sN bugPath`, and each state that a PROPERTY counterexample repeats forever with `class sN repeats`. Pele puts these classes on the state's node. Color the classes with CSS.

The `.mmd` file has a `classDef` line for `breaks` and for `mayBreak`, so that any Mermaid viewer shows the bug marks. It has no `classDef` for the group colors, `bugPath`, or `repeats`. Pele writes each `classDef` color as a `style` attribute on the node, and a `style` attribute wins over a normal CSS rule. So the rules for the marks use `!important`. Without it, a dark theme keeps the light mark colors. A bug mark sets the fill and the text, and `bugPath` and `repeats` set the border. Put the mark rules after the group colors, so that a mark shows over the group color.

The optional [stylesheet](theme.css) supports light and dark themes. It can go in a `<style>` element at the start of the SVG. Other treatments can work if readers can still distinguish the marks.
