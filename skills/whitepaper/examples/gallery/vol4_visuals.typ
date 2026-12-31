// ============================================================================
// Volume 4 Domain-Specific Helpers: Annotated Math, Category Theory,
// Convex Geometry, Venn Sets, and Analog Circuits.
// General helpers (harvey-ball, calendar-heatmap, tufte-callout-figure) live
// in ../../resources/tokens.typ, figures-extended.typ, and plots.typ.
// ============================================================================

#import "@preview/cetz:0.5.3" as cetz
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge
#import "@preview/mannot:0.4.0" as mannot
#import "../../resources/tokens.typ": colors, strokes, series-colors
#import "../../resources/figures.typ": label-size, tick-size

// ----------------------------------------------------------------------------
// 1. ANNOTATED MULTI-TERM EQUATION (Variational ELBO, mannot:0.4.0)
// ----------------------------------------------------------------------------
#let elbo-annotated-eq() = {
  let body = $
    mannot.markul(cal(L)_"ELBO" (theta, phi; x), #<elbo>, #colors.accent)
    = mannot.markhl(EE_(q_phi (z | x)) [log p_theta (x | z)], #<recon>, #colors.accent-soft, stroke: #(0.55pt + colors.accent.lighten(45%)))
    - mannot.markhl(D_"KL" (q_phi (z | x) || p(z)), #<kl>, #colors.warn-soft, stroke: #(0.55pt + colors.warn.lighten(35%)))
    <= mannot.markul(log p_theta (x), #<evid>, #colors.muted)
    #mannot.annot(<elbo>, pos: bottom, leader-connect: (bottom, top), dy: 1.05em, anchor-inset: 2pt, leader-stroke: 0.65pt + colors.accent, annot-text-props: (size: tick-size, fill: colors.accent, weight: "semibold"))[Variational lower bound]
    #mannot.annot(<recon>, pos: top, leader-connect: (top, bottom), dy: -1.05em, anchor-inset: 2pt, leader-stroke: 0.65pt + colors.accent, annot-text-props: (size: tick-size, fill: colors.accent, weight: "semibold"))[Expected reconstruction likelihood]
    #mannot.annot(<kl>, pos: bottom, leader-connect: (bottom, top), dy: 1.05em, anchor-inset: 2pt, leader-stroke: 0.65pt + colors.warn, annot-text-props: (size: tick-size, fill: colors.warn, weight: "semibold"))[Prior KL regularization]
    #mannot.annot(<evid>, pos: top, leader-connect: (top, bottom), dy: -1.05em, anchor-inset: 2pt, leader-stroke: 0.65pt + colors.muted, annot-text-props: (size: tick-size, fill: colors.muted, weight: "semibold"))[Marginal log-evidence]
  $
  block(
    width: 100%,
    inset: (top: 2.35em, bottom: 2.35em),
    align(center, body),
  )
}

// ----------------------------------------------------------------------------
// 2. COMMUTATIVE DIAGRAM (Pullback / Universal Property, fletcher:0.5.8)
// ----------------------------------------------------------------------------
#let pullback-diagram() = {
  set text(size: label-size + 0.8pt)
  align(center, diagram(
    spacing: (3.2em, 2.7em),
    node-stroke: none,
    edge-stroke: 0.8pt + colors.ink,
    mark-scale: 85%,

    node((0, 0), text(fill: colors.accent, weight: "bold", $Q$)),
    node((1.1, 0.9), box(fill: colors.accent-soft, stroke: 0.6pt + colors.accent.lighten(40%), radius: 3pt, inset: (x: 5pt, y: 3pt), text(fill: colors.accent, $A times_C B$))),
    node((2.4, 0.9), $A$),
    node((1.1, 2.0), $B$),
    node((2.4, 2.0), $C$),

    edge((1.1, 0.9), (2.4, 0.9), "->", label: $pi_1$, label-side: left, label-sep: 3pt),
    edge((1.1, 0.9), (1.1, 2.0), "->", label: $pi_2$, label-side: right, label-sep: 4pt),
    edge((2.4, 0.9), (2.4, 2.0), "->", label: $f$, label-side: left, label-sep: 4pt),
    edge((1.1, 2.0), (2.4, 2.0), "->", label: $g$, label-side: right, label-sep: 3pt),

    edge((0, 0), (2.4, 0.9), "->", bend: 20deg, stroke: 0.75pt + colors.muted, label: text(fill: colors.muted, $u$), label-side: left, label-sep: 3pt),
    edge((0, 0), (1.1, 2.0), "->", bend: -22deg, stroke: 0.75pt + colors.muted, label: text(fill: colors.muted, $v$), label-side: right, label-sep: 4pt),

    edge((0, 0), (1.1, 0.9), "-->", stroke: (paint: colors.accent, thickness: 1.05pt, dash: "dashed"), label: text(fill: colors.accent, weight: "semibold", $exists! h$), label-side: left, label-sep: 2pt),

    edge((1.33, 1.33), (1.53, 1.33), "-", stroke: 0.7pt + colors.ink),
    edge((1.53, 1.33), (1.53, 1.13), "-", stroke: 0.7pt + colors.ink),
  ))
}

// ----------------------------------------------------------------------------
// 3. GEOMETRIC PROOF: CONVEX PROJECTION & SEPARATING HYPERPLANE (CeTZ 0.5.3)
// ----------------------------------------------------------------------------
#let convex-projection() = layout(avail => {
  set text(size: label-size, hyphenate: false)
  let u = avail.width / 11.4
  align(center, cetz.canvas(length: u, {
    import cetz.draw: *

    let a = 2.25
    let b = 1.40
    let alpha = 36deg
    let px = a * calc.cos(alpha)
    let py = b * calc.sin(alpha)

    let nx-raw = calc.cos(alpha) / a
    let ny-raw = calc.sin(alpha) / b
    let n-len = calc.sqrt(nx-raw * nx-raw + ny-raw * ny-raw)
    let nx = nx-raw / n-len
    let ny = ny-raw / n-len
    let tx = -ny
    let ty = nx

    let x-dist = 2.05
    let xx = px + x-dist * nx
    let xy = py + x-dist * ny
    let yx = -0.75
    let yy = -0.35

    circle((0, 0), radius: (a, b), fill: colors.accent-soft, stroke: 1.15pt + colors.accent)
    content((-1.35, 0.55), text(size: label-size + 2pt, fill: colors.accent, weight: "bold", $cal(C)$))

    let h-span = 2.35
    line(
      (px - h-span * tx, py - h-span * ty),
      (px + h-span * tx, py + h-span * ty),
      stroke: (paint: colors.muted, thickness: 0.9pt, dash: "dashed"),
    )
    content(
      (px + (h-span + 0.15) * tx, py + (h-span + 0.15) * ty + 0.12),
      anchor: "east",
      text(size: tick-size, fill: colors.muted, style: "italic")[Supporting hyperplane $H$],
    )

    let sq = 0.24
    line(
      (px + sq * nx, py + sq * ny),
      (px + sq * nx - sq * tx, py + sq * ny - sq * ty),
      (px - sq * tx, py - sq * ty),
      stroke: 0.7pt + colors.muted,
    )

    line(
      (px, py), (xx, xy),
      stroke: 1.3pt + colors.warn,
      mark: (end: "stealth", fill: colors.warn, stroke: colors.warn, scale: 0.6),
    )
    line(
      (px, py), (yx, yy),
      stroke: 1.15pt + colors.accent,
      mark: (end: "stealth", fill: colors.accent, stroke: colors.accent, scale: 0.6),
    )

    let ang-n = calc.atan2(nx, ny)
    let ang-y = calc.atan2(yx - px, yy - py)
    let ang-y-pos = if ang-y < 0deg { ang-y + 360deg } else { ang-y }
    arc(
      (px + 0.56 * calc.cos(ang-n), py + 0.56 * calc.sin(ang-n)),
      start: ang-n,
      stop: ang-y-pos,
      radius: 0.56,
      stroke: 0.85pt + colors.ink,
    )
    let ang-mid = (ang-n + ang-y-pos) / 2 - 18deg
    content(
      (px + 0.96 * calc.cos(ang-mid), py + 0.96 * calc.sin(ang-mid)),
      box(fill: colors.paper.transparentize(8%), inset: (x: 2pt, y: 0.8pt),
        text(size: tick-size, fill: colors.ink, $theta >= 90 degree$)),
    )

    circle((xx, xy), radius: 0.085, fill: colors.warn, stroke: 0.8pt + colors.paper)
    circle((px, py), radius: 0.085, fill: colors.ink, stroke: 0.8pt + colors.paper)
    circle((yx, yy), radius: 0.085, fill: colors.accent, stroke: 0.8pt + colors.paper)

    content((xx + 0.16, xy + 0.14), anchor: "west", text(fill: colors.warn, weight: "bold", $x in.not cal(C)$))
    content((px + 0.28, py - 0.26), anchor: "west", box(fill: colors.paper.transparentize(12%), inset: (x: 2pt, y: 1pt), text(fill: colors.ink, weight: "bold", $Pi_(cal(C))(x)$)))
    content((yx - 0.14, yy - 0.18), anchor: "east", text(fill: colors.accent, weight: "bold", $y in cal(C)$))

    content(
      (3.95, -0.65),
      box(
        fill: colors.surface,
        stroke: (left: 1.6pt + colors.accent),
        inset: (x: 7pt, y: 5pt),
        radius: (right: 2pt),
        align(left, {
          text(size: tick-size, weight: "semibold", fill: colors.accent)[First-Order Optimality]
          linebreak()
          v(2pt, weak: true)
          text(size: tick-size + 0.2pt, fill: colors.ink, $chevron.l x - Pi_(cal(C))(x), thin y - Pi_(cal(C))(x) chevron.r <= 0$)
          linebreak()
          v(2pt, weak: true)
          text(size: tick-size - 0.4pt, fill: colors.muted)[for all $y in cal(C)$]
        }),
      ),
    )
  }))
})

// ----------------------------------------------------------------------------
// 4. 3-SET INCIDENT ROOT-CAUSE VENN DIAGRAM (CeTZ 0.5.3)
// ----------------------------------------------------------------------------
#let incident-venn() = layout(avail => {
  set text(size: label-size, number-width: "tabular", hyphenate: false)
  let u = avail.width / 10.6
  let teal = rgb("#1f7a68")
  align(center, cetz.canvas(length: u, {
    import cetz.draw: *

    let r = 1.62
    let cA = (-0.88, 0.52)
    let cB = (0.88, 0.52)
    let cC = (0.0, -0.92)

    circle(cA, radius: r, fill: colors.accent.transparentize(85%), stroke: (paint: colors.accent, thickness: 1.2pt))
    circle(cB, radius: r, fill: colors.warn.transparentize(86%), stroke: (paint: colors.warn, thickness: 1.15pt, dash: "dashed"))
    circle(cC, radius: r, fill: teal.transparentize(85%), stroke: (paint: teal, thickness: 1.2pt, dash: "densely-dotted"))

    let reg(pt, val, hi: false) = content(
      pt,
      box(
        fill: if hi { colors.paper.transparentize(10%) } else { none },
        radius: 3pt,
        inset: (x: 2.5pt, y: 1pt),
        text(
          size: if hi { label-size + 1.2pt } else { label-size + 0.4pt },
          weight: if hi { "bold" } else { "semibold" },
          fill: if hi { colors.ink } else { colors.ink.lighten(10%) },
          str(val),
        ),
      ),
    )

    reg((-1.42, 0.92), 42)
    reg((1.42, 0.92), 31)
    reg((0.0, -1.62), 24)
    reg((0.0, 0.92), 16)
    reg((-0.78, -0.36), 11)
    reg((0.78, -0.36), 9)
    reg((0.0, 0.06), 7, hi: true)

    line((-2.30, 1.30), (-2.75, 1.55), stroke: 0.6pt + colors.accent)
    content((-2.85, 1.58), anchor: "east", align(right, {
      text(weight: "bold", fill: colors.accent)[Network Jitter]
      linebreak()
      text(size: tick-size, fill: colors.muted)[$n = 76$ (54%)]
    }))

    line((2.30, 1.30), (2.75, 1.55), stroke: 0.6pt + colors.warn)
    content((2.85, 1.58), anchor: "west", align(left, {
      text(weight: "bold", fill: colors.warn)[GC / Storage Stall]
      linebreak()
      text(size: tick-size, fill: colors.muted)[$n = 63$ (45%)]
    }))

    line((1.35, -1.85), (2.15, -2.05), stroke: 0.6pt + teal)
    content((2.25, -2.08), anchor: "west", align(left, {
      text(weight: "bold", fill: teal)[Quorum / Config Skew]
      linebreak()
      text(size: tick-size, fill: colors.muted)[$n = 51$ (36%)]
    }))

    content((-1.75, -2.08), anchor: "east", box(
      fill: colors.surface,
      stroke: 0.5pt + colors.rule,
      radius: 2pt,
      inset: (x: 6pt, y: 4pt),
      text(size: tick-size, fill: colors.muted)[Total corpus: *#text(fill: colors.ink)[140]* tail incidents\ Triple-factor overlap: *#text(fill: colors.ink)[7]* (5.0%)],
    ))
  }))
})

// ----------------------------------------------------------------------------
// 5. ANALOG CIRCUIT SCHEMATIC: 2ND-ORDER SALLEN-KEY LOW-PASS FILTER (CeTZ 0.5.3)
// ----------------------------------------------------------------------------
#let active-rc-circuit() = layout(avail => {
  set text(size: label-size, number-width: "tabular", hyphenate: false)
  let u = avail.width / 11.8
  align(center, cetz.canvas(length: u, {
    import cetz.draw: *

    let wire-s = 0.9pt + colors.ink
    let comp-s = 1.05pt + colors.ink

    let h-resistor(x1, x2, y, lbl, val) = {
      let xm = (x1 + x2) / 2
      let rw = 0.55
      let a = xm - rw
      let b = xm + rw
      let step = (b - a) / 6
      let amp = 0.19
      line((x1, y), (a, y), stroke: wire-s)
      line(
        (a, y),
        (a + 0.5 * step, y + amp),
        (a + 1.5 * step, y - amp),
        (a + 2.5 * step, y + amp),
        (a + 3.5 * step, y - amp),
        (a + 4.5 * step, y + amp),
        (a + 5.5 * step, y - amp),
        (b, y),
        stroke: comp-s,
      )
      line((b, y), (x2, y), stroke: wire-s)
      content((xm, y + 0.42), text(size: tick-size, weight: "bold", fill: colors.ink, lbl))
      content((xm, y - 0.42), text(size: tick-size - 0.4pt, fill: colors.muted, val))
    }

    let h-cap(x1, x2, y, lbl, val) = {
      let xm = (x1 + x2) / 2
      let gap = 0.11
      let ph = 0.30
      line((x1, y), (xm - gap, y), stroke: wire-s)
      line((xm - gap, y - ph), (xm - gap, y + ph), stroke: 1.35pt + colors.accent)
      line((xm + gap, y - ph), (xm + gap, y + ph), stroke: 1.35pt + colors.accent)
      line((xm + gap, y), (x2, y), stroke: wire-s)
      content((xm, y + 0.48), text(size: tick-size, weight: "bold", fill: colors.accent, lbl) + [ ] + text(size: tick-size - 0.4pt, fill: colors.muted, val))
    }

    let v-cap(x, y1, y2, lbl, val) = {
      let ym = (y1 + y2) / 2
      let gap = 0.11
      let pw = 0.30
      line((x, y1), (x, ym + gap), stroke: wire-s)
      line((x - pw, ym + gap), (x + pw, ym + gap), stroke: 1.35pt + colors.accent)
      line((x - pw, ym - gap), (x + pw, ym - gap), stroke: 1.35pt + colors.accent)
      line((x, ym - gap), (x, y2), stroke: wire-s)
      content((x - 0.42, ym), anchor: "east", align(right, {
        text(size: tick-size, weight: "bold", fill: colors.accent, lbl)
        linebreak()
        text(size: tick-size - 0.4pt, fill: colors.muted, val)
      }))
    }

    let gnd(x, y) = {
      line((x - 0.28, y), (x + 0.28, y), stroke: 1.1pt + colors.ink)
      line((x - 0.18, y - 0.12), (x + 0.18, y - 0.12), stroke: 0.95pt + colors.ink)
      line((x - 0.08, y - 0.24), (x + 0.08, y - 0.24), stroke: 0.8pt + colors.ink)
    }

    let y-sig = 0.45
    h-resistor(0.5, 2.7, y-sig, $R_1$, [10 k#sym.Omega])
    h-resistor(2.7, 5.1, y-sig, $R_2$, [10 k#sym.Omega])
    line((5.1, y-sig), (6.1, y-sig), stroke: wire-s)

    circle((0.5, y-sig), radius: 0.09, fill: colors.paper, stroke: 1.0pt + colors.ink)
    content((0.3, y-sig), anchor: "east", text(weight: "bold", $V_"in" (t)$))

    circle((2.7, y-sig), radius: 0.075, fill: colors.ink, stroke: none)
    line((2.7, y-sig), (2.7, 1.85), stroke: wire-s)
    h-cap(2.7, 8.7, 1.85, $C_1$, [(15 nF)])
    line((8.7, 1.85), (8.7, 0.0), stroke: wire-s)

    circle((5.1, y-sig), radius: 0.075, fill: colors.ink, stroke: none)
    v-cap(5.1, y-sig, -1.35, $C_2$, [15 nF])
    gnd(5.1, -1.35)

    line(
      (6.1, 0.95), (6.1, -0.95), (8.05, 0.0), close: true,
      fill: colors.accent-soft,
      stroke: 1.15pt + colors.ink,
    )
    content((6.40, 0.45), text(size: label-size + 0.5pt, weight: "bold", fill: colors.ink)[+])
    content((6.40, -0.45), text(size: label-size + 0.5pt, weight: "bold", fill: colors.ink)[−])
    content((7.05, 0.0), text(size: tick-size - 0.5pt, fill: colors.accent, weight: "semibold")[A#sub[1]])

    line((8.05, 0.0), (9.55, 0.0), stroke: wire-s)
    circle((8.7, 0.0), radius: 0.075, fill: colors.ink, stroke: none)
    line((8.7, 0.0), (8.7, -1.25), (5.75, -1.25), (5.75, -0.45), (6.1, -0.45), stroke: wire-s)

    circle((9.55, 0.0), radius: 0.09, fill: colors.paper, stroke: 1.0pt + colors.ink)
    content((9.75, 0.0), anchor: "west", text(weight: "bold", fill: colors.accent, $V_"out" (t)$))

    content(
      (2.25, -1.15),
      box(
        fill: colors.surface,
        stroke: (left: 1.5pt + colors.accent),
        inset: (x: 6pt, y: 4pt),
        radius: (right: 2pt),
        align(left, {
          text(size: tick-size - 0.2pt, weight: "semibold", fill: colors.accent)[Butterworth Cutoff]
          linebreak()
          text(size: tick-size - 0.2pt, fill: colors.ink, $f_c = 1 / (2 pi sqrt(R_1 R_2 C_1 C_2)) approx 1.06 "kHz"$)
        }),
      ),
    )
  }))
})
