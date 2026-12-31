// Volume 3: Systems, ML, Protocol & Hardware Schematics
// 12 genuinely distinct publication-grade visualizations styled strictly from tokens.json.

#import "../../resources/tokens.typ": colors, fonts, strokes, series-colors, raw-tokens
#import "@preview/cetz:0.5.3"
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge
#import "@preview/chronos:0.3.0"
#import "@preview/bytefield:0.0.9" as bf

#let lbl-pt = raw-tokens.typography.figure_label_pt * 1pt
#let tick-pt = raw-tokens.typography.figure_tick_pt * 1pt
#let teal = series-colors.at(2)
#let teal-soft = rgb("#eaf5f2")
#let violet = series-colors.at(3)
#let violet-soft = rgb("#f2eef8")
#let rust = series-colors.at(1)

// Common typography guard for all vector figures.
#let fig-env(body) = {
  set text(font: fonts.serif-whitepaper, size: lbl-pt, fill: colors.ink, hyphenate: false, number-width: "tabular")
  set par(justify: false, first-line-indent: 0pt, leading: 0.45em)
  body
}

// ============================================================================
// Figure 1: Transformer / Residual Block Neural Architecture (CeTZ 0.5.3)
// ============================================================================
#let fig-transformer-block() = fig-env({
  align(center, cetz.canvas(length: 0.95cm, {
    import cetz.draw: *

    // Sub-layer dashed enclosing regions (clean, non-overlapping)
    rect((1.65, 0.28), (7.65, 2.52), radius: 0.12, fill: colors.surface.transparentize(35%), stroke: (paint: colors.rule, thickness: 0.6pt, dash: "dashed"))
    rect((8.35, 0.28), (14.35, 2.52), radius: 0.12, fill: colors.surface.transparentize(35%), stroke: (paint: colors.rule, thickness: 0.6pt, dash: "dashed"))

    // Sub-layer titles inside bottom margin of frames
    content((4.65, 0.52), text(size: 6.9pt, fill: colors.muted, style: "italic")[Attention Sub-Layer (KV cache: `[B,H,S,d_k]`)])
    content((11.35, 0.52), text(size: 6.9pt, fill: colors.muted, style: "italic")[Feed-Forward Sub-Layer (hidden: `[B,S,4d]`)])

    let cy = 1.48

    let op-box(x0, x1, title, sub, focus: false, soft: false) = {
      let f = if focus { colors.accent-soft } else if soft { colors.paper } else { colors.paper }
      let s = if focus { colors.accent } else { colors.muted }
      rect((x0, cy - 0.44), (x1, cy + 0.44), radius: 0.09, fill: f, stroke: (if focus { 1.05pt } else { 0.8pt }) + s)
      content(((x0 + x1) / 2, cy + 0.14), text(size: 7.5pt, weight: "semibold", fill: if focus { colors.accent } else { colors.ink }, title))
      content(((x0 + x1) / 2, cy - 0.17), text(size: 6.5pt, fill: colors.muted, sub))
    }

    let add-circ(cx) = {
      circle((cx, cy), radius: 0.24, fill: colors.paper, stroke: 1.0pt + colors.ink)
      content((cx, cy), text(size: 9.5pt, weight: "bold", fill: colors.ink)[$+$])
    }

    // Input & Output endpoints
    content((0.55, cy + 0.16), text(size: 7.6pt, weight: "semibold")[Input $x_ell$])
    content((0.55, cy - 0.17), text(font: fonts.mono, size: 6.4pt, fill: colors.muted, "[B,S,d]"))

    content((15.35, cy + 0.16), text(size: 7.6pt, weight: "semibold")[Output $x_(ell+1)$])
    content((15.35, cy - 0.17), text(font: fonts.mono, size: 6.4pt, fill: colors.muted, "[B,S,d]"))

    // Sub-layer 1: RMSNorm -> Masked MHA -> (+)
    op-box(1.90, 3.45, [RMSNorm], [pre-norm], soft: true)
    op-box(4.25, 6.45, [Masked MHA], [$H$ heads, $d_k = d/H$], focus: true)
    add-circ(7.20)

    // Sub-layer 2: RMSNorm -> SwiGLU FFN -> (+)
    op-box(8.60, 10.15, [RMSNorm], [pre-norm], soft: true)
    op-box(10.85, 13.15, [SwiGLU FFN], [$d -> 4d -> d$], focus: true)
    add-circ(13.90)

    // Primary forward wires
    line((1.12, cy), (1.88, cy), stroke: strokes.diagram + colors.ink, mark: (end: "stealth", fill: colors.ink, scale: 0.55))
    line((3.45, cy), (4.23, cy), stroke: strokes.diagram + colors.ink, mark: (end: "stealth", fill: colors.ink, scale: 0.55))
    content((3.84, cy - 0.24), text(font: fonts.mono, size: 6.2pt, fill: colors.muted, "Q,K,V"))
    line((6.45, cy), (6.94, cy), stroke: strokes.diagram + colors.ink, mark: (end: "stealth", fill: colors.ink, scale: 0.55))

    line((7.44, cy), (8.58, cy), stroke: strokes.diagram + colors.ink, mark: (end: "stealth", fill: colors.ink, scale: 0.55))
    content((8.00, cy - 0.25), box(fill: colors.paper, inset: 1pt, text(font: fonts.mono, size: 6.2pt, fill: colors.muted, "[B,S,d]")))

    line((10.15, cy), (10.83, cy), stroke: strokes.diagram + colors.ink, mark: (end: "stealth", fill: colors.ink, scale: 0.55))
    line((13.15, cy), (13.64, cy), stroke: strokes.diagram + colors.ink, mark: (end: "stealth", fill: colors.ink, scale: 0.55))
    line((14.14, cy), (14.72, cy), stroke: strokes.diagram + colors.ink, mark: (end: "stealth", fill: colors.ink, scale: 0.55))

    // Tap dots & smooth arched residual skip connections
    let tap1 = 1.40
    let tap2 = 8.00
    circle((tap1, cy), radius: 0.055, fill: colors.accent, stroke: none)
    bezier((tap1, cy), (7.20, cy + 0.26), (tap1, 3.05), (7.20, 3.05), stroke: 1.1pt + colors.accent, mark: (end: "stealth", fill: colors.accent, scale: 0.6))
    content((4.30, 2.86), box(fill: colors.paper, inset: (x: 3pt, y: 1pt), text(size: 7.0pt, weight: "semibold", fill: colors.accent)[Residual skip $+ x_ell$]))

    circle((tap2, cy), radius: 0.055, fill: colors.accent, stroke: none)
    bezier((tap2, cy), (13.90, cy + 0.26), (tap2, 3.05), (13.90, 3.05), stroke: 1.1pt + colors.accent, mark: (end: "stealth", fill: colors.accent, scale: 0.6))
    content((10.95, 2.86), box(fill: colors.paper, inset: (x: 3pt, y: 1pt), text(size: 7.0pt, weight: "semibold", fill: colors.accent)[Residual skip $+ h_ell$]))
  }))
})


// ============================================================================
// Figure 2: GPU Memory Hierarchy & FlashAttention Tiling Schematic (CeTZ 0.5.3)
// ============================================================================
#let fig-gpu-flashattention() = fig-env({
  align(center, cetz.canvas(length: 0.96cm, {
    import cetz.draw: *

    // --- Left Container: HBM3e ---
    rect((0, 0), (5.2, 5.2), radius: 0.14, fill: colors.surface, stroke: strokes.diagram + colors.muted)
    content((2.6, 4.82), text(size: 8.6pt, weight: "bold", fill: colors.ink)[HBM3e Off-Chip Memory])
    content((2.6, 4.44), text(size: 7.1pt, fill: colors.muted)[80 GB capacity · 3.35 TB/s · high latency])

    // Matrices Q, K, V, O tiled inside HBM
    let draw-tiled-mat(x0, y0, w, h, rows, cols, hi-r, hi-c, label-txt, fill-hi, stroke-hi) = {
      let cw = w / cols
      let ch = h / rows
      for r in range(rows) {
        for c in range(cols) {
          let is-hi = (r == hi-r and (hi-c == none or c == hi-c))
          rect(
            (x0 + c * cw, y0 + h - (r + 1) * ch),
            (x0 + (c + 1) * cw, y0 + h - r * ch),
            fill: if is-hi { fill-hi } else { colors.paper },
            stroke: 0.45pt + if is-hi { stroke-hi } else { colors.rule },
          )
        }
      }
      rect((x0, y0), (x0 + w, y0 + h), fill: none, stroke: 0.8pt + colors.ink)
      content((x0 + w / 2, y0 + h + 0.25), text(size: 7.5pt, weight: "semibold", label-txt))
    }

    draw-tiled-mat(0.35, 1.35, 0.95, 2.3, 4, 1, 1, none, [$Q$], colors.accent-soft, colors.accent)
    draw-tiled-mat(1.52, 1.35, 0.95, 2.3, 4, 1, 2, none, [$K$], teal-soft, teal)
    draw-tiled-mat(2.69, 1.35, 0.95, 2.3, 4, 1, 2, none, [$V$], teal-soft, teal)
    draw-tiled-mat(3.86, 1.35, 0.95, 2.3, 4, 1, 1, none, [$O$], colors.warn-soft, colors.warn)

    // Tile labels inside highlighted slices
    content((0.825, 2.79), text(size: 7pt, weight: "bold", fill: colors.accent)[$Q_i$])
    content((1.995, 2.21), text(size: 7pt, weight: "bold", fill: teal)[$K_j$])
    content((3.165, 2.21), text(size: 7pt, weight: "bold", fill: teal)[$V_j$])
    content((4.335, 2.79), text(size: 7pt, weight: "bold", fill: colors.warn)[$O_i$])

    // Dimensions footer inside HBM
    content((2.6, 0.88), text(size: 6.7pt, fill: colors.muted)[Tensors $in RR^(N times d)$ · tiles $B_r, B_c$])
    rect((0.28, 0.22), (4.92, 0.62), radius: 0.08, fill: colors.paper, stroke: (paint: colors.rule, thickness: 0.5pt, dash: "dashed"))
    content((2.6, 0.42), text(size: 6.4pt, fill: colors.muted)[No $N times N$ matrix $S, P$ materialized in HBM])

    // --- Center Transfer Bus ---
    // Top arrow: Load Q_i, K_j, V_j
    line((5.32, 3.45), (8.08, 3.45), stroke: 1.3pt + colors.accent, mark: (end: "stealth", fill: colors.accent, scale: 0.7))
    content((6.70, 3.92), text(size: 7.2pt, weight: "semibold", fill: colors.accent)[Load tiles $Q_i, K_j, V_j$])
    content((6.70, 3.63), text(size: 6.4pt, fill: colors.muted)[$(B_r + 2 B_c) d$ bytes])

    // Bandwidth ratio badge
    rect((5.48, 2.24), (7.92, 2.86), radius: 0.1, fill: colors.accent-soft, stroke: 0.8pt + colors.accent)
    content((6.70, 2.55), text(size: 7.0pt, weight: "bold", fill: colors.accent)[5.7× SRAM / HBM])

    // Bottom arrow: Write back O_i once
    line((8.08, 1.45), (5.32, 1.45), stroke: (paint: colors.warn, thickness: 1.15pt, dash: "densely-dashed"), mark: (end: "stealth", fill: colors.warn, scale: 0.7))
    content((6.70, 1.72), text(size: 7.1pt, weight: "semibold", fill: colors.warn)[Write final $O_i$ once])
    content((6.70, 1.14), text(size: 6.4pt, fill: colors.muted)[$O(N^2 d^2 M^(-1))$ IO])

    // --- Right Container: On-Chip SRAM + Tensor Cores ---
    rect((8.22, 0), (15.55, 5.2), radius: 0.14, fill: colors.accent-soft.lighten(35%), stroke: 1.1pt + colors.accent)
    content((11.88, 4.82), text(size: 8.6pt, weight: "bold", fill: colors.accent)[On-Chip SRAM & Tensor Cores])
    content((11.88, 4.44), text(size: 7.0pt, fill: colors.muted)[20 MB shared · 19 TB/s · fused single-pass kernel])

    // Stage 1: Q_i K_j^T -> S_ij
    rect((8.48, 2.75), (10.56, 4.02), radius: 0.1, fill: colors.paper, stroke: strokes.diagram + colors.ink)
    content((9.52, 3.68), text(size: 7.1pt, weight: "bold")[1. Tiled GEMM])
    content((9.52, 3.31), text(size: 6.8pt)[$S_(i j) = Q_i K_j^T / sqrt(d)$])
    content((9.52, 2.94), text(size: 6.2pt, fill: colors.muted)[tile $B_r times B_c$])

    // Arrow 1 -> 2
    line((10.56, 3.38), (10.94, 3.38), stroke: strokes.diagram + colors.ink, mark: (end: "stealth", fill: colors.ink, scale: 0.55))

    // Stage 2: Online Softmax
    rect((10.94, 2.75), (13.38, 4.02), radius: 0.1, fill: colors.accent-soft, stroke: strokes.diagram + colors.accent)
    content((12.16, 3.68), text(size: 7.1pt, weight: "bold", fill: colors.accent)[2. Online Softmax])
    content((12.16, 3.31), text(size: 6.8pt)[$m_i, ell_i <-$ rescale])
    content((12.16, 2.94), text(size: 6.3pt, fill: colors.muted)[$tilde(P)_(i j) = exp(S_(i j) - m_i)$])

    // Arrow 2 -> 3
    line((13.38, 3.38), (13.72, 3.38), stroke: strokes.diagram + colors.ink, mark: (end: "stealth", fill: colors.ink, scale: 0.55))

    // Stage 3: Accumulate O_i
    rect((13.72, 2.75), (15.32, 4.02), radius: 0.1, fill: colors.warn-soft, stroke: strokes.diagram + colors.warn)
    content((14.52, 3.68), text(size: 7.1pt, weight: "bold", fill: colors.warn)[3. Update])
    content((14.52, 3.31), text(size: 6.6pt)[$O_i += tilde(P)_(i j) V_j$])
    content((14.52, 2.94), text(size: 6.2pt, fill: colors.muted)[tile $B_r times d$])

    // Loop back over j = 1..T_c inside SRAM
    rect((8.48, 1.35), (15.32, 2.30), radius: 0.1, fill: colors.paper, stroke: strokes.diagram + teal)
    content((11.90, 1.98), text(size: 7.3pt, weight: "semibold", fill: teal)[Inner Loop over $K_j, V_j$ Blocks ($j = 1 dots T_c$)])
    content((11.90, 1.62), text(size: 6.7pt, fill: colors.muted)[Running stats $(m_i, ell_i, O_i)$ stay pinned in registers & SRAM])

    // Connect loop feedback arrow
    line((14.52, 2.75), (14.52, 2.30), stroke: 0.8pt + teal, mark: (end: "stealth", fill: teal, scale: 0.55))
    line((9.52, 2.30), (9.52, 2.75), stroke: 0.8pt + teal, mark: (end: "stealth", fill: teal, scale: 0.55))

    // Register file bar at bottom of SRAM
    rect((8.48, 0.25), (15.32, 0.96), radius: 0.08, fill: colors.surface, stroke: 0.6pt + colors.rule)
    content((11.90, 0.72), text(size: 7.1pt, weight: "semibold")[Register File & Warp Schedulers (256 KB / SM)])
    content((11.90, 0.42), text(size: 6.5pt, fill: colors.muted)[Double-buffered MMA warps hide SRAM load latency])
  }))
})


// ============================================================================
// Figure 3: PagedAttention Virtual-to-Physical KV-Cache Map (CeTZ 0.5.3)
// ============================================================================
#let fig-paged-attention() = fig-env({
  align(center, cetz.canvas(length: 0.95cm, {
    import cetz.draw: *

    // Column headers
    content((2.0, 5.45), text(size: 8.4pt, weight: "bold")[Logical KV Blocks])
    content((7.2, 5.45), text(size: 8.4pt, weight: "bold")[Block Tables])
    content((13.0, 5.45), text(size: 8.4pt, weight: "bold")[Physical KV Pool])

    // Helper for logical block
    let log-block(x, y, id, txt, fill-c, stroke-c, txt-c: colors.ink) = {
      rect((x, y), (x + 3.6, y + 0.62), radius: 0.08, fill: fill-c, stroke: strokes.diagram + stroke-c)
      content((x + 0.42, y + 0.31), text(font: fonts.mono, size: 7.0pt, weight: "bold", fill: stroke-c, id))
      line((x + 0.84, y), (x + 0.84, y + 0.62), stroke: 0.45pt + stroke-c)
      content((x + 2.22, y + 0.31), text(size: 7.2pt, fill: txt-c, txt))
    }

    // Request A container
    rect((0.1, 2.58), (4.0, 5.05), radius: 0.12, fill: colors.surface, stroke: 0.65pt + colors.rule)
    content((2.05, 4.82), text(size: 7.6pt, weight: "semibold", fill: colors.ink)[Request A])
    log-block(0.25, 4.00, "L0", [Sys Prompt (16t)], colors.accent-soft, colors.accent, txt-c: colors.accent)
    log-block(0.25, 3.32, "L1", [User A (16t)], colors.paper, colors.muted)
    log-block(0.25, 2.66, "L2", [Decode A (9/16t)], colors.paper, colors.muted)

    // Request B container
    rect((0.1, 0.20), (4.0, 2.15), radius: 0.12, fill: colors.surface, stroke: 0.65pt + colors.rule)
    content((2.05, 1.92), text(size: 7.6pt, weight: "semibold", fill: colors.ink)[Request B])
    log-block(0.25, 1.12, "L0", [Sys Prompt (16t)], colors.accent-soft, colors.accent, txt-c: colors.accent)
    log-block(0.25, 0.40, "L1", [User B (14t)], teal-soft, teal)

    // Center: Block Table A
    let draw-bt-row(x, y, lid, pid, rc, hi: false, tone: "neutral") = {
      let f = if hi { colors.accent-soft } else if tone == "teal" { teal-soft } else { colors.paper }
      let s = if hi { colors.accent } else if tone == "teal" { teal } else { colors.rule }
      rect((x, y), (x + 3.5, y + 0.50), fill: f, stroke: 0.55pt + s)
      content((x + 0.48, y + 0.25), text(font: fonts.mono, size: 7.0pt, weight: "semibold", lid))
      content((x + 1.55, y + 0.25), text(font: fonts.mono, size: 7.0pt, fill: if hi { colors.accent } else { colors.ink }, pid))
      content((x + 2.82, y + 0.25), text(font: fonts.mono, size: 6.8pt, fill: if hi { colors.accent } else { colors.muted }, rc))
    }

    // Table A header
    rect((5.45, 4.46), (8.95, 4.86), fill: colors.ink, stroke: 0.6pt + colors.ink)
    content((5.93, 4.66), text(size: 6.8pt, weight: "semibold", fill: colors.paper)[Log])
    content((7.00, 4.66), text(size: 6.8pt, weight: "semibold", fill: colors.paper)[Phys])
    content((8.27, 4.66), text(size: 6.8pt, weight: "semibold", fill: colors.paper)[Ref])
    draw-bt-row(5.45, 3.96, "A.L0", "-> P2", "ref=2", hi: true)
    draw-bt-row(5.45, 3.46, "A.L1", "-> P0", "ref=1")
    draw-bt-row(5.45, 2.96, "A.L2", "-> P5", "ref=1")

    // Table B header
    rect((5.45, 1.56), (8.95, 1.96), fill: colors.ink, stroke: 0.6pt + colors.ink)
    content((5.93, 1.76), text(size: 6.8pt, weight: "semibold", fill: colors.paper)[Log])
    content((7.00, 1.76), text(size: 6.8pt, weight: "semibold", fill: colors.paper)[Phys])
    content((8.27, 1.76), text(size: 6.8pt, weight: "semibold", fill: colors.paper)[Ref])
    draw-bt-row(5.45, 1.06, "B.L0", "-> P2", "ref=2", hi: true)
    draw-bt-row(5.45, 0.56, "B.L1", "-> P3", "ref=1", tone: "teal")

    // Right: Physical KV Pool (8 pages P0..P7)
    let phys-pages = (
      ("P0", "Req A · L1", colors.paper, colors.muted, colors.ink),
      ("P1", "Free", colors.surface, colors.rule, colors.muted),
      ("P2", "Shared Prefix (ref=2)", colors.accent-soft, colors.accent, colors.accent),
      ("P3", "Req B · L1", teal-soft, teal, teal),
      ("P4", "Free", colors.surface, colors.rule, colors.muted),
      ("P5", "Req A · L2", colors.paper, colors.muted, colors.ink),
      ("P6", "Free", colors.surface, colors.rule, colors.muted),
      ("P7", "Free", colors.surface, colors.rule, colors.muted),
    )

    let py-top = 5.05
    let ph = 0.55
    let pgap = 0.06
    for (i, p) in phys-pages.enumerate() {
      let y1 = py-top - i * (ph + pgap)
      let y0 = y1 - ph
      let is-free = p.at(1) == "Free"
      rect(
        (10.85, y0), (15.25, y1),
        radius: 0.07,
        fill: p.at(2),
        stroke: (paint: p.at(3), thickness: if p.at(0) == "P2" { 1.1pt } else { 0.65pt }, dash: if is-free { "dashed" } else { none }),
      )
      content((11.28, (y0 + y1) / 2), text(font: fonts.mono, size: 7.2pt, weight: "bold", fill: p.at(4), p.at(0)))
      line((11.72, y0), (11.72, y1), stroke: 0.45pt + p.at(3))
      content((13.48, (y0 + y1) / 2), text(size: 7.1pt, weight: if p.at(0) == "P2" { "semibold" } else { "regular" }, fill: p.at(4), p.at(1)))
    }

    // Helper for center Y of physical page i
    let phys-y(i) = py-top - i * (ph + pgap) - ph / 2

    // Connectors: Logical -> Block Table
    line((3.85, 4.31), (5.42, 4.21), stroke: 1.0pt + colors.accent, mark: (end: "stealth", fill: colors.accent, scale: 0.55))
    line((3.85, 3.63), (5.42, 3.71), stroke: 0.75pt + colors.muted, mark: (end: "stealth", fill: colors.muted, scale: 0.55))
    line((3.85, 2.97), (5.42, 3.21), stroke: 0.75pt + colors.muted, mark: (end: "stealth", fill: colors.muted, scale: 0.55))
    line((3.85, 1.43), (5.42, 1.31), stroke: 1.0pt + colors.accent, mark: (end: "stealth", fill: colors.accent, scale: 0.55))
    line((3.85, 0.71), (5.42, 0.81), stroke: 0.85pt + teal, mark: (end: "stealth", fill: teal, scale: 0.55))

    // Connectors: Block Table -> Non-contiguous Physical Pages (smooth Beziers)
    bezier((8.95, 4.21), (10.82, phys-y(2) + 0.08), (9.9, 4.21), (9.9, phys-y(2) + 0.08), stroke: 1.15pt + colors.accent, mark: (end: "stealth", fill: colors.accent, scale: 0.55))
    bezier((8.95, 1.31), (10.82, phys-y(2) - 0.08), (10.05, 1.31), (9.95, phys-y(2) - 0.08), stroke: 1.15pt + colors.accent, mark: (end: "stealth", fill: colors.accent, scale: 0.55))
    bezier((8.95, 3.71), (10.82, phys-y(0)), (9.85, 3.71), (9.95, phys-y(0)), stroke: 0.75pt + colors.muted, mark: (end: "stealth", fill: colors.muted, scale: 0.55))
    bezier((8.95, 3.21), (10.82, phys-y(5)), (9.85, 3.21), (9.85, phys-y(5)), stroke: 0.75pt + colors.muted, mark: (end: "stealth", fill: colors.muted, scale: 0.55))
    bezier((8.95, 0.81), (10.82, phys-y(3)), (10.25, 0.81), (10.05, phys-y(3)), stroke: 0.9pt + teal, mark: (end: "stealth", fill: teal, scale: 0.55))

    // Callout badge for zero-copy sharing (fits comfortably inside width)
    rect((5.30, 2.24), (9.10, 2.66), radius: 0.08, fill: colors.accent-soft, stroke: (paint: colors.accent, thickness: 0.6pt, dash: "dashed"))
    content((7.20, 2.45), text(size: 6.7pt, weight: "semibold", fill: colors.accent)[COW prefix sharing (0% frag.)])
  }))
})


// ============================================================================
// Figure 4: Finite State Machine — Raft Consensus Lifecycle (Fletcher 0.5.8)
// ============================================================================
#let fig-raft-fsm() = fig-env({
  let state-node(pos, title, sub, focus: false, warn: false) = node(
    pos,
    block(width: 68pt, {
      set align(center)
      text(size: 8.8pt, weight: "bold", fill: if focus { colors.accent } else if warn { colors.warn } else { colors.ink }, title)
      linebreak()
      text(size: 6.9pt, fill: colors.muted, sub)
    }),
    shape: fletcher.shapes.pill,
    fill: if focus { colors.accent-soft } else if warn { colors.warn-soft } else { colors.surface },
    stroke: (if focus { 1.3pt } else { 0.9pt }) + if focus { colors.accent } else if warn { colors.warn } else { colors.ink },
    inset: 8pt,
  )

  let lbl(t, fill: colors.ink) = box(
    fill: colors.paper,
    inset: (x: 3pt, y: 1.2pt),
    text(size: 7.0pt, fill: fill, t),
  )

  align(center, diagram(
    spacing: (62pt, 36pt),
    node-outset: 2pt,
    mark-scale: 85%,

    // Initial state dot
    node((-0.65, 0), [], shape: fletcher.shapes.circle, fill: colors.ink, stroke: none, inset: 3pt),
    edge((-0.65, 0), (0, 0), "-|>", stroke: 0.9pt + colors.ink, label: lbl([boot], fill: colors.muted), label-side: left, label-sep: 3pt),

    state-node((0, 0), [Follower], [passive · votes]),
    state-node((1, 0), [Candidate], [requests votes], warn: true),
    state-node((2, 0), [Leader], [replicates log], focus: true),

    // Follower -> Candidate (upper arc)
    edge(
      (0, 0), (1, 0), "-|>",
      bend: 28deg,
      stroke: 0.95pt + colors.warn,
      label: lbl([election timeout / \ `term++`, vote self], fill: colors.warn),
      label-side: left,
      label-sep: 3pt,
    ),

    // Candidate -> Follower (lower arc, tight bend + label above arc)
    edge(
      (1, 0), (0, 0), "-|>",
      bend: 22deg,
      stroke: (paint: colors.muted, thickness: 0.85pt, dash: "dashed"),
      label: lbl([discovers leader / \ higher term], fill: colors.muted),
      label-side: right,
      label-sep: 1pt,
    ),

    // Candidate -> Leader (primary highlighted path)
    edge(
      (1, 0), (2, 0), "-|>",
      bend: 18deg,
      stroke: 1.35pt + colors.accent,
      label: lbl([receives majority \ of quorum votes], fill: colors.accent),
      label-side: left,
      label-sep: 4pt,
    ),

    // Leader -> Follower (wide bottom step-down arc, clear of upper arc)
    edge(
      (2, 0), (0, 0), "-|>",
      bend: 48deg,
      stroke: (paint: colors.ink, thickness: 0.9pt, dash: "densely-dashed"),
      label: lbl([discovers server with higher term / step down], fill: colors.ink),
      label-side: left,
      label-sep: 3pt,
    ),

    // Candidate self-loop (split vote)
    edge(
      (1, 0), (1, 0), "-|>",
      bend: 125deg,
      loop-angle: 90deg,
      stroke: 0.85pt + colors.warn,
      label: lbl([split vote timeout / \ start new election], fill: colors.warn),
      label-side: center,
      label-anchor: "south",
      label-sep: 6pt,
    ),

    // Leader self-loop (heartbeats)
    edge(
      (2, 0), (2, 0), "-|>",
      bend: 125deg,
      loop-angle: 90deg,
      stroke: 1.0pt + colors.accent,
      label: lbl([heartbeat interval / \ `AppendEntries`], fill: colors.accent),
      label-side: center,
      label-anchor: "south",
      label-sep: 6pt,
    ),
  ))
})


// ============================================================================
// Figure 5: DAG Execution Dataflow & Critical Path (Fletcher 0.5.8)
// ============================================================================
#let fig-dag-critical-path() = fig-env({
  let op-node(pos, title, ms, crit: false) = node(
    pos,
    block(width: 56pt, {
      set align(center)
      text(size: 7.5pt, weight: if crit { "bold" } else { "semibold" }, fill: if crit { colors.accent } else { colors.ink }, title)
      linebreak()
      box(
        inset: (x: 4pt, y: 1.2pt),
        radius: 2pt,
        fill: if crit { colors.accent } else { colors.surface },
        stroke: if crit { none } else { 0.45pt + colors.rule },
        text(font: fonts.mono, size: 6.4pt, weight: "semibold", fill: if crit { colors.paper } else { colors.muted }, ms),
      )
    }),
    fill: if crit { colors.accent-soft } else { colors.paper },
    stroke: (if crit { 1.15pt } else { 0.75pt }) + if crit { colors.accent } else { colors.rule },
    corner-radius: 2.5pt,
    inset: 4pt,
  )

  let crit-edge(a, b, ..args) = edge(a, b, "-|>", stroke: 1.4pt + colors.accent, ..args)
  let slack-edge(a, b, ..args) = edge(a, b, "-|>", stroke: (paint: colors.muted, thickness: 0.75pt, dash: "dashed"), ..args)

  align(center, stack(spacing: 6pt,
    align(right, stack(dir: ltr, spacing: 14pt,
      box(baseline: 12%, stack(dir: ltr, spacing: 4pt,
        line(length: 14pt, stroke: 1.4pt + colors.accent),
        text(size: 7.2pt, weight: "semibold", fill: colors.accent)[Critical path (54 ms total)],
      )),
      box(baseline: 12%, stack(dir: ltr, spacing: 4pt,
        line(length: 14pt, stroke: (paint: colors.muted, thickness: 0.8pt, dash: "dashed")),
        text(size: 7.2pt, fill: colors.muted)[Parallel slack path],
      )),
    )),
    diagram(
      spacing: (16pt, 16pt),
      node-outset: 1.5pt,
      mark-scale: 80%,

      // Critical path: 2 + 6 + 11 + 28 + 5 + 2 = 54 ms
      op-node((0, 1), [Ingest RPC], [2 ms], crit: true),
      op-node((1, 0), [Tokenize], [6 ms], crit: true),
      op-node((2, 0), [Embed + RoPE], [11 ms], crit: true),
      op-node((3, 0), [Prefill Attn], [28 ms], crit: true),
      op-node((4, 0), [Logit Sample], [5 ms], crit: true),
      op-node((5, 1), [Stream Out], [2 ms], crit: true),

      // Parallel Branch 1: 7 + 8 = 15 ms vs 6 + 11 = 17 ms -> 2 ms slack
      op-node((1, 1), [KV Lookup], [7 ms]),
      op-node((2, 1), [Prefix Fetch], [8 ms]),

      // Parallel Branch 2: 9 + 4 = 13 ms vs 6+11+28+5 = 50 ms -> 37 ms slack
      op-node((1.5, 2), [Safety Guard], [9 ms]),
      op-node((3.5, 2), [Policy Filter], [4 ms]),

      // Critical path edges
      crit-edge((0, 1), (1, 0), bend: 14deg),
      crit-edge((1, 0), (2, 0)),
      crit-edge((2, 0), (3, 0)),
      crit-edge((3, 0), (4, 0)),
      crit-edge((4, 0), (5, 1), bend: 14deg),

      // Branch 1 edges
      slack-edge((0, 1), (1, 1)),
      slack-edge((1, 1), (2, 1)),
      slack-edge((2, 1), (3, 0), bend: -10deg, label: box(fill: colors.paper, inset: 1.5pt, text(size: 6.4pt, fill: colors.muted)[2 ms slack]), label-side: right, label-sep: 3pt),

      // Branch 2 edges
      slack-edge((0, 1), (1.5, 2), bend: -12deg),
      slack-edge((1.5, 2), (3.5, 2), label: box(fill: colors.paper, inset: 1.5pt, text(size: 6.4pt, fill: colors.muted)[37 ms slack]), label-side: right, label-sep: 3pt),
      slack-edge((3.5, 2), (5, 1), bend: -12deg),
    ),
  ))
})


// ============================================================================
// Figure 6: UML Sequence Diagram with alt/else & loop (chronos 0.3.0)
// ============================================================================
#let fig-uml-sequence() = fig-env({
  set text(size: 7.5pt)
  align(center, chronos.diagram(width: 96%, {
    import chronos: *
    _par("C", display-name: [*Client*], color: colors.surface, line-stroke: (dash: "dashed", paint: colors.rule, thickness: 0.6pt))
    _par("E", display-name: [*Edge Proxy*], color: colors.accent-soft, line-stroke: (dash: "dashed", paint: colors.accent.lighten(30%), thickness: 0.6pt))
    _par("K", display-name: [*Auth / KMS*], color: colors.surface, line-stroke: (dash: "dashed", paint: colors.rule, thickness: 0.6pt))
    _par("R", display-name: [*Raft Leader*], color: colors.surface, line-stroke: (dash: "dashed", paint: colors.rule, thickness: 0.6pt))

    _seq("C", "E", comment: [`ClientHello` + `key_share` + ticket], color: colors.ink, enable-dst: true, lifeline-style: (fill: colors.accent-soft, stroke: 0.6pt + colors.accent))

    _alt("0-RTT session ticket valid", {
      _seq("E", "C", comment: [`ServerHello` + `EarlyDataAck`], color: colors.accent, dashed: true)
    }, "cold handshake (ticket expired)", {
      _seq("E", "K", comment: [`VerifyCertChain` + ECDHE], color: colors.warn, enable-dst: true, lifeline-style: (fill: colors.warn-soft, stroke: 0.6pt + colors.warn))
      _seq("K", "E", comment: [`SessionKey` + `SignedToken`], color: colors.warn, dashed: true, disable-src: true)
      _seq("E", "C", comment: [`ServerHello` + `CertVerify`], color: colors.ink, dashed: true)
    })

    _loop("retry <= 3x on term redirect", {
      _seq("E", "R", comment: [`AppendLease(term, session_id)`], color: colors.accent, enable-dst: true, lifeline-style: (fill: colors.surface, stroke: 0.6pt + colors.ink))
      _seq("R", "E", comment: [`CommitAck(index)` or `Redirect(leader)`], color: colors.accent, dashed: true, disable-src: true)
    })

    _seq("E", "C", comment: [`Finished` + 1-RTT `AppData`], color: colors.ink, disable-src: true)
  }))
})


// ============================================================================
// Figure 7: Multi-Row Protocol Packet & Bitfield Anatomy (bytefield 0.0.9)
// ============================================================================
#let fig-packet-bitfield() = fig-env({
  show: bf.bf-config.with(
    row-height: 2.35em,
    header-font-size: 7.2pt,
    field-font-size: 7.5pt,
    note-font-size: 7.1pt,
    stroke: strokes.diagram + colors.ink,
  )
  let mono(s) = text(font: fonts.mono, size: 6.9pt, fill: colors.muted, s)
  let fl(s) = text(font: fonts.mono, size: 6.5pt, weight: "bold", s)

  align(center, bf.bytefield(
    bpr: 32,
    pre: (68pt,),
    post: (34pt,),
    bf.bitheader(
      "bytes",
      0, 3, 4, 7, 8, 15, 16, 23, 24, 31,
      angle: 0deg,
      text-size: 6.8pt,
      marker: true,
    ),

    // Row 0: Flags + Version + Hdr Len + Traffic Class
    bf.group(left, 3, bracket: true)[#text(size: 7.2pt, weight: "semibold")[Fixed Header \ (12 B)]],
    bf.note(right)[#mono("0x00")],
    bf.bit(fill: colors.accent-soft)[#fl("F")],
    bf.bit(fill: colors.accent-soft)[#fl("K")],
    bf.bit(fill: colors.accent-soft)[#fl("S")],
    bf.bit(fill: colors.accent-soft)[#fl("A")],
    bf.bits(4, fill: colors.surface)[#text(size: 6.8pt, fill: colors.muted)[Rsv]],
    bf.byte()[Version],
    bf.byte()[Hdr Len],
    bf.byte()[Traffic Class],

    // Row 1: Destination Connection ID
    bf.note(right)[#mono("0x04")],
    bf.bytes(4, fill: colors.accent-soft)[#text(weight: "semibold", fill: colors.accent)[Destination Connection ID (`DCID`, 32-bit)]],

    // Row 2: Stream ID + Packet Number
    bf.note(right)[#mono("0x08")],
    bf.bytes(2)[Stream ID (varint)],
    bf.bytes(2)[Packet Number],

    // Row 3: Payload Length + AEAD Integrity Tag Prefix
    bf.note(left, bracket: true)[#text(size: 7.2pt, weight: "semibold", fill: colors.warn)[Integrity (4 B)]],
    bf.note(right)[#mono("0x0C")],
    bf.bytes(2)[Payload Length],
    bf.bytes(2, fill: colors.warn-soft)[#text(weight: "semibold", fill: colors.warn)[AEAD Auth Tag Prefix]],

    // Row 4-5: Encrypted RPC Frame Payload (2 rows)
    bf.group(left, 2, bracket: true)[#text(size: 7.2pt, fill: colors.muted)[Encrypted \ Payload]],
    bf.note(right)[#mono("0x10")],
    bf.bytes(8, fill: colors.surface)[
      #text(weight: "semibold")[AEAD-Encrypted Multiplexed RPC Frames]
      #linebreak()
      #text(size: 6.8pt, fill: colors.muted)[Variable length (`0..1200 B`, padded to path MTU)]
    ],
  ))
})


// ============================================================================
// Figure 8: Distributed DualPipe Multi-Lane Execution Waterfall (JSON-driven)
// ============================================================================
#let fig-dualpipe-waterfall(data) = fig-env({
  layout(avail => {
    let steps = data.num_steps
    let lanes = data.lanes
    let label-w = 38pt
    let util-w = 34pt
    let gap-x = 6pt
    let grid-w = avail.width - label-w - util-w - 2 * gap-x
    let cell-w = grid-w / steps
    let row-h = 19pt
    let row-gap = 4pt

    // Diagonal hatch pattern for pipeline bubbles (Typst 0.15 tiling)
    let bubble-hatch = tiling(size: (5pt, 5pt))[
      #place(rect(width: 5pt, height: 5pt, fill: colors.surface, stroke: none))
      #place(line(start: (0pt, 5pt), end: (5pt, 0pt), stroke: 0.55pt + colors.rule))
    ]

    let style-for(kind) = if kind == "F" {
      (fill: colors.accent, stroke: 0.6pt + colors.accent, fg: colors.paper)
    } else if kind == "B" {
      (fill: colors.accent-soft, stroke: 0.7pt + colors.accent, fg: colors.accent)
    } else if kind == "FB" {
      (fill: teal-soft, stroke: 0.7pt + teal, fg: teal)
    } else if kind == "A2A" {
      (fill: colors.warn-soft, stroke: 0.7pt + colors.warn, fg: colors.warn)
    } else {
      (fill: bubble-hatch, stroke: (paint: colors.rule, thickness: 0.5pt, dash: "dotted"), fg: colors.muted)
    }

    let swatch(kind, lbl-txt) = {
      let st = style-for(kind)
      stack(dir: ltr, spacing: 4pt,
        box(width: 10pt, height: 8pt, radius: 1pt, fill: st.fill, stroke: st.stroke, baseline: 14%),
        text(size: 7.2pt, fill: colors.ink, lbl-txt),
      )
    }

    // Compute aggregate bubble stats directly from JSON
    let total-cells = lanes.len() * steps
    let bubble-cells = lanes.map(l => l.cells.filter(c => c.kind == "bubble").len()).sum()
    let bubble-pct = calc.round(100.0 * bubble-cells / total-cells, digits: 1)

    stack(spacing: 7pt,
      // Top legend + aggregate bubble metric
      grid(
        columns: (1fr, auto),
        align: (left + horizon, right + horizon),
        stack(dir: ltr, spacing: 10pt,
          swatch("F", [Forward]),
          swatch("B", [Backward]),
          swatch("FB", [Overlap `F/B`]),
          swatch("A2A", [`A2A`]),
          swatch("bubble", [Bubble]),
        ),
        box(
          fill: colors.surface,
          stroke: 0.5pt + colors.rule,
          radius: 2pt,
          inset: (x: 5pt, y: 2pt),
          text(size: 7.1pt, weight: "semibold", fill: colors.ink)[Bubbles: #bubble-pct%],
        ),
      ),

      // Lanes
      {
        let total-h = lanes.len() * row-h + (lanes.len() - 1) * row-gap
        box(width: avail.width, height: total-h + 18pt, {
          // Header column tag for Util%
          for (i, lane) in lanes.enumerate() {
            let y = i * (row-h + row-gap)
            let active = lane.cells.filter(c => c.kind != "bubble").len()
            let util = calc.round(100.0 * active / steps, digits: 0)

            // Left rank label
            place(dx: 0pt, dy: y, box(width: label-w, height: row-h, align(left + horizon, {
              text(size: 7.5pt, weight: "semibold", lane.rank)
              if lane.role != "" {
                h(3pt)
                text(size: 6.4pt, fill: colors.muted, lane.role)
              }
            })))

            // Cells
            for cell in lane.cells {
              let st = style-for(cell.kind)
              let cx = label-w + gap-x + cell.t * cell-w
              let cw = cell.d * cell-w - 1pt
              place(dx: cx, dy: y, rect(
                width: cw,
                height: row-h,
                radius: 1.2pt,
                fill: st.fill,
                stroke: st.stroke,
                inset: 0pt,
                align(center + horizon, text(font: fonts.mono, size: 5.5pt, weight: "semibold", fill: st.fg, cell.label)),
              ))
            }

            // Right utilization %
            place(
              dx: label-w + gap-x + grid-w + gap-x,
              dy: y,
              box(width: util-w, height: row-h, align(right + horizon, text(font: fonts.mono, size: 7.0pt, fill: colors.muted)[#util%])),
            )
          }

          // Bottom time axis
          let axis-y = total-h + 4pt
          place(dx: label-w + gap-x, dy: axis-y, line(length: grid-w, stroke: strokes.axis + colors.muted))
          for s in (0, 2, 4, 6, 8, 10, 12, 14, 16) {
            let tx = label-w + gap-x + s * cell-w
            place(dx: tx, dy: axis-y, line(angle: 90deg, length: 3pt, stroke: strokes.axis + colors.muted))
            let t-lbl = text(font: fonts.mono, size: 6.6pt, fill: colors.muted)[t#s]
            place(dx: tx - 6pt, dy: axis-y + 5pt, box(width: 12pt, align(center, t-lbl)))
          }
          place(dx: label-w + gap-x + grid-w + gap-x, dy: axis-y + 4pt, box(width: util-w, align(right, text(size: 6.6pt, fill: colors.muted)[Util.])))
        })
      },
    )
  })
})


// ============================================================================
// Figure 9: LSM-Tree Storage Compaction Hierarchy (CeTZ 0.5.3)
// ============================================================================
#let fig-lsm-compaction() = fig-env({
  align(center, cetz.canvas(length: 0.94cm, {
    import cetz.draw: *

    // --- Top Band: Memory & WAL ---
    rect((0, 4.15), (15.4, 5.75), radius: 0.12, fill: colors.surface, stroke: 0.65pt + colors.rule)
    content((0.25, 5.50), anchor: "west", text(size: 7.2pt, weight: "bold", fill: colors.muted)[INGEST & DRAM LAYER])

    // Write Request node
    rect((0.35, 4.38), (2.55, 5.20), radius: 0.09, fill: colors.ink, stroke: none)
    content((1.45, 4.88), text(size: 7.6pt, weight: "bold", fill: colors.paper)[Write / Delete])
    content((1.45, 4.58), text(font: fonts.mono, size: 6.4pt, fill: colors.surface, "put(k, v)"))

    // WAL box
    rect((3.35, 4.38), (6.15, 5.20), radius: 0.09, fill: colors.warn-soft, stroke: strokes.diagram + colors.warn)
    content((4.75, 4.90), text(size: 7.5pt, weight: "semibold", fill: colors.warn)[WAL (Append-Only)])
    content((4.75, 4.58), text(size: 6.7pt, fill: colors.muted)[Sequential NVMe fsync])

    // Active MemTable
    rect((6.95, 4.38), (10.35, 5.20), radius: 0.09, fill: colors.accent-soft, stroke: 1.0pt + colors.accent)
    content((8.65, 4.90), text(size: 7.5pt, weight: "bold", fill: colors.accent)[Active MemTable])
    content((8.65, 4.58), text(size: 6.7pt, fill: colors.muted)[Skip-list · 64 MB budget])

    // Immutable MemTable
    rect((11.15, 4.38), (14.95, 5.20), radius: 0.09, fill: colors.paper, stroke: strokes.diagram + colors.accent)
    content((13.05, 4.90), text(size: 7.5pt, weight: "semibold", fill: colors.ink)[Immutable MemTable])
    content((13.05, 4.58), text(size: 6.7pt, fill: colors.muted)[Frozen · awaiting L0 flush])

    // Arrows in top band
    line((2.55, 4.79), (3.32, 4.79), stroke: strokes.diagram + colors.warn, mark: (end: "stealth", fill: colors.warn, scale: 0.55))
    bezier((2.55, 5.02), (6.92, 5.02), (4.2, 5.45), (5.6, 5.45), stroke: strokes.diagram + colors.accent, mark: (end: "stealth", fill: colors.accent, scale: 0.55))
    line((10.35, 4.79), (11.12, 4.79), stroke: strokes.diagram + colors.accent, mark: (end: "stealth", fill: colors.accent, scale: 0.55))

    // --- Disk Storage Tiers Container ---
    rect((0, 0.0), (15.4, 3.82), radius: 0.12, fill: colors.paper, stroke: 0.75pt + colors.ink)
    content((0.25, 3.56), anchor: "west", text(size: 7.2pt, weight: "bold", fill: colors.muted)[IMMUTABLE SSTABLE DISK TIERS (LEVELED COMPACTION)])

    // Flush arrow from Immutable MemTable to L0
    line((13.05, 4.38), (13.05, 3.22), stroke: 1.05pt + colors.accent, mark: (end: "stealth", fill: colors.accent, scale: 0.6))
    content((14.12, 3.96), text(size: 6.8pt, weight: "semibold", fill: colors.accent)[Flush 64 MB])

    // Level labels (left) and size ratios (right)
    let tier-meta(y, name, sub, ratio) = {
      content((0.25, y + 0.36), anchor: "west", text(size: 7.9pt, weight: "bold", name))
      content((0.25, y + 0.10), anchor: "west", text(size: 6.5pt, fill: colors.muted, sub))
      content((15.15, y + 0.24), anchor: "east", text(font: fonts.mono, size: 7.0pt, weight: "semibold", fill: colors.muted, ratio))
    }

    // L0: Overlapping unsorted SSTable runs
    tier-meta(2.60, "Level 0", "overlapping", "1x (256 MB)")
    let l0-runs = (
      (2.45, 4.55, "[a..p]", true),
      (4.80, 7.00, "[c..w]", true),
      (7.25, 9.35, "[b..n]", false),
      (9.60, 12.60, "[f..z] (new)", false),
    )
    for r in l0-runs {
      rect(
        (r.at(0), 2.62), (r.at(1), 3.18),
        radius: 0.06,
        fill: if r.at(3) { colors.warn-soft } else { colors.surface },
        stroke: strokes.diagram + if r.at(3) { colors.warn } else { colors.muted },
      )
      content(((r.at(0) + r.at(1)) / 2, 2.90), text(font: fonts.mono, size: 6.8pt, fill: if r.at(3) { colors.warn } else { colors.ink }, r.at(2)))
    }

    // L1: Disjoint sorted SSTables
    tier-meta(1.42, "Level 1", "key-sorted", "10x (2.5 GB)")
    let l1-runs = (
      (2.45, 4.75, "[a..f]", true),
      (4.95, 7.35, "[g..m]", true),
      (7.55, 9.95, "[n..s]", false),
      (10.15, 12.60, "[t..z]", false),
    )
    for r in l1-runs {
      rect(
        (r.at(0), 1.44), (r.at(1), 2.00),
        radius: 0.06,
        fill: if r.at(3) { colors.accent-soft } else { colors.paper },
        stroke: strokes.diagram + if r.at(3) { colors.accent } else { colors.ink },
      )
      content(((r.at(0) + r.at(1)) / 2, 1.72), text(font: fonts.mono, size: 6.9pt, weight: if r.at(3) { "semibold" } else { "regular" }, fill: if r.at(3) { colors.accent } else { colors.ink }, r.at(2)))
    }

    // L2: Wider disjoint sorted SSTables
    tier-meta(0.24, "Level 2", "key-sorted", "100x (25 GB)")
    let l2-runs = (
      (2.45, 4.05, "[a..c]"),
      (4.18, 5.78, "[d..g]"),
      (5.91, 7.51, "[h..k]"),
      (7.64, 9.24, "[l..p]"),
      (9.37, 10.97, "[q..u]"),
      (11.10, 12.60, "[v..z]"),
    )
    for (idx, r) in l2-runs.enumerate() {
      let hi = idx == 1 or idx == 2
      rect(
        (r.at(0), 0.26), (r.at(1), 0.82),
        radius: 0.06,
        fill: if hi { teal-soft } else { colors.paper },
        stroke: strokes.diagram + if hi { teal } else { colors.ink },
      )
      content(((r.at(0) + r.at(1)) / 2, 0.54), text(font: fonts.mono, size: 6.7pt, fill: if hi { teal } else { colors.ink }, r.at(2)))
    }

    // Compaction merge arrows: L0 -> L1
    line((3.50, 2.62), (3.60, 2.02), stroke: 1.0pt + colors.warn, mark: (end: "stealth", fill: colors.warn, scale: 0.55))
    line((5.90, 2.62), (6.15, 2.02), stroke: 1.0pt + colors.warn, mark: (end: "stealth", fill: colors.warn, scale: 0.55))
    rect((7.25, 2.13), (12.60, 2.48), radius: 0.06, fill: colors.warn-soft, stroke: 0.5pt + colors.warn)
    content((9.925, 2.305), text(size: 6.4pt, weight: "semibold", fill: colors.warn)[Merge-sort compaction · drops tombstones])

    // Compaction merge arrows: L1 -> L2
    line((6.15, 1.44), (4.98, 0.84), stroke: 0.95pt + teal, mark: (end: "stealth", fill: teal, scale: 0.55))
    line((6.15, 1.44), (6.71, 0.84), stroke: 0.95pt + teal, mark: (end: "stealth", fill: teal, scale: 0.55))
    rect((7.25, 0.96), (12.60, 1.30), radius: 0.06, fill: colors.surface, stroke: 0.5pt + colors.rule)
    content((9.925, 1.13), text(size: 6.4pt, fill: colors.muted)[Each SSTable carries Bloom filter + fence pointers])
  }))
})


// ============================================================================
// Figure 10: Layered System Architecture Stack (Pure Typst)
// ============================================================================
#let fig-layered-stack() = fig-env({
  let tier-row(idx, title, modules, accent-tier: false) = {
    let border = if accent-tier { colors.accent } else { colors.rule }
    let bg = if accent-tier { colors.accent-soft } else { colors.surface }
    let title-c = if accent-tier { colors.accent } else { colors.ink }
    block(
      width: 100%,
      fill: bg,
      stroke: (if accent-tier { 1.05pt } else { 0.7pt }) + border,
      radius: 2.5pt,
      inset: (x: 8pt, y: 6.5pt),
      grid(
        columns: (20pt, 96pt, 1fr),
        column-gutter: 7pt,
        align: (center + horizon, left + horizon, left + horizon),
        box(
          width: 18pt, height: 18pt, radius: 2pt,
          fill: if accent-tier { colors.accent } else { colors.ink },
          align(center + horizon, text(font: fonts.mono, size: 7.0pt, weight: "bold", fill: colors.paper, idx)),
        ),
        text(size: 7.8pt, weight: "bold", fill: title-c, title),
        grid(
          columns: (1fr,) * modules.len(),
          column-gutter: 5pt,
          ..modules.map(m => block(
            width: 100%,
            fill: colors.paper,
            stroke: 0.55pt + if accent-tier { colors.accent.lighten(25%) } else { colors.rule },
            radius: 2pt,
            inset: (x: 5pt, y: 4.5pt),
            align(center, text(size: 7.0pt, fill: colors.ink, m)),
          )),
        ),
      ),
    )
  }

  let sidebar(title, items, fill-c, stroke-c, title-c) = block(
    width: 100%,
    height: 100%,
    fill: fill-c,
    stroke: 0.9pt + stroke-c,
    radius: 2.5pt,
    inset: (x: 5pt, y: 8pt),
    align(center, stack(spacing: 7pt,
      text(size: 7.6pt, weight: "bold", fill: title-c, title),
      line(length: 100%, stroke: 0.5pt + stroke-c),
      ..items.map(it => block(
        width: 100%,
        fill: colors.paper,
        stroke: 0.45pt + stroke-c.lighten(25%),
        radius: 1.5pt,
        inset: (x: 4pt, y: 4pt),
        align(center, text(size: 6.7pt, fill: colors.ink, it)),
      )),
    )),
  )

  let tiers = stack(spacing: 5.5pt,
    tier-row("L5", [API Gateway], ([HTTP/3 · gRPC], [Rate Limiter], [Schema Router])),
    tier-row("L4", [Scheduling], ([Cont. Batcher], [Prefix Router], [Spec. Decode])),
    tier-row("L3", [Inference Runtime], ([Paged KV-Cache], [CUDA Graphs], [FP8 GEMM]), accent-tier: true),
    tier-row("L2", [Fabric & State], ([RDMA / NCCL], [Raft Metadata], [NVMe Cache])),
    tier-row("L1", [Hardware], ([Tensor GPUs], [HBM3e · NVLink], [400G NICs])),
  )

  layout(avail => context {
    let main-w = avail.width - 122pt
    let main-h = measure(block(width: main-w, tiers)).height
    grid(
      columns: (main-w, 56pt, 56pt),
      column-gutter: 5pt,
      tiers,
      box(height: main-h, sidebar(
        [Control \ Plane],
        ([Rollout], [Autoscale], [Canary], [Quotas]),
        colors.accent-soft,
        colors.accent,
        colors.accent,
      )),
      box(height: main-h, sidebar(
        text(size: 7.0pt)[Observability],
        ([OTel Traces], [GPU DCGM], [SLO Alerts], [Audit Logs]),
        colors.surface,
        colors.muted,
        colors.ink,
      )),
    )
  })
})


// ============================================================================
// Figure 11: Sankey / Alluvial Request & Latency Flow (CeTZ 0.5.3, JSON-driven)
// ============================================================================
#let fig-sankey-flow(data) = fig-env({
  let tone-color(t) = if t == "accent" {
    colors.accent
  } else if t == "teal" {
    teal
  } else if t == "violet" {
    violet
  } else if t == "warn" {
    colors.warn
  } else if t == "muted" {
    colors.muted
  } else {
    colors.ink
  }

  align(center, cetz.canvas(length: 0.96cm, {
    import cetz.draw: *

    // Geometry: 3 columns with generous right margin for crisp non-overlapping outcome labels
    let x-cols = (0.3, 5.9, 11.4)
    let bar-w = 0.34
    let scale = 0.039
    let gap = 0.36
    let total-h = 5.15

    // Stage headers
    for (si, st) in data.stages.enumerate() {
      let hx = x-cols.at(si) + bar-w / 2
      content((hx, total-h + 0.42), text(size: 8.1pt, weight: "bold", fill: colors.ink, st.name))
    }

    // Compute exact vertical coordinates (top-down) for each node in each stage
    let node-pos = (:)
    for (si, st) in data.stages.enumerate() {
      let sum-h = st.nodes.map(n => n.value * scale).sum() + (st.nodes.len() - 1) * gap
      let cursor = total-h - (total-h - sum-h) / 2
      for n in st.nodes {
        let h = n.value * scale
        let y-top = cursor
        let y-bot = cursor - h
        node-pos.insert(n.id, (
          x: x-cols.at(si),
          y-top: y-top,
          y-bot: y-bot,
          h: h,
          si: si,
          label: n.label,
          meta: n.meta,
          tone: n.tone,
        ))
        cursor = y-bot - gap
      }
    }

    // Track outgoing and incoming cursor offsets per node (top-down)
    let out-off = (:)
    let in-off = (:)
    for (k, v) in node-pos.pairs() {
      out-off.insert(k, v.y-top)
      in-off.insert(k, v.y-top)
    }

    // Draw smooth filled cubic Bezier ribbons first (behind node bars)
    for f in data.flows {
      let src = node-pos.at(f.from)
      let dst = node-pos.at(f.to)
      let h = f.value * scale
      let y0t = out-off.at(f.from)
      let y0b = y0t - h
      let y1t = in-off.at(f.to)
      let y1b = y1t - h
      out-off.insert(f.from, y0b)
      in-off.insert(f.to, y1b)

      let x0 = src.x + bar-w
      let x1 = dst.x
      let xm = (x0 + x1) / 2
      let col = tone-color(f.tone)

      merge-path(close: true, fill: col.transparentize(72%), stroke: none, {
        bezier((x0, y0t), (x1, y1t), (xm, y0t), (xm, y1t))
        line((x1, y1t), (x1, y1b))
        bezier((x1, y1b), (x0, y0b), (xm, y1b), (xm, y0b))
      })
      bezier((x0, y0t), (x1, y1t), (xm, y0t), (xm, y1t), stroke: 0.45pt + col.transparentize(30%))
      bezier((x0, y0b), (x1, y1b), (xm, y0b), (xm, y1b), stroke: 0.45pt + col.transparentize(30%))
    }

    // Draw node bars & crisp non-overlapping labels
    for (si, st) in data.stages.enumerate() {
      for n in st.nodes {
        let p = node-pos.at(n.id)
        let col = tone-color(p.tone)
        let y-mid = (p.y-top + p.y-bot) / 2
        rect((p.x, p.y-bot), (p.x + bar-w, p.y-top), fill: col, stroke: 0.6pt + colors.ink, radius: 0.04)

        if si == 0 {
          content((p.x + bar-w + 0.16, y-mid + 0.16), anchor: "west", box(fill: colors.paper.transparentize(15%), inset: 1.5pt, text(size: 7.7pt, weight: "bold", fill: colors.ink, p.label)))
          content((p.x + bar-w + 0.16, y-mid - 0.18), anchor: "west", box(fill: colors.paper.transparentize(15%), inset: 1.5pt, text(font: fonts.mono, size: 6.7pt, fill: colors.muted, p.meta)))
        } else if si == 1 {
          let dy = if n.id == "timeout" { -0.05 } else { 0.0 }
          content((p.x + bar-w + 0.16, y-mid + 0.14 + dy), anchor: "west", box(fill: colors.paper.transparentize(10%), inset: (x: 2pt, y: 0.5pt), text(size: 7.2pt, weight: "semibold", fill: col, p.label)))
          content((p.x + bar-w + 0.16, y-mid - 0.14 + dy), anchor: "west", box(fill: colors.paper.transparentize(10%), inset: (x: 2pt, y: 0.5pt), text(font: fonts.mono, size: 6.2pt, fill: colors.muted, p.meta)))
        } else {
          // Right stage labels placed cleanly in the open right column (zero collision with ribbons)
          let dy = if n.id == "degraded" { 0.14 } else if n.id == "err" { -0.14 } else { 0.0 }
          content((p.x + bar-w + 0.18, y-mid + 0.13 + dy), anchor: "west", text(size: 7.3pt, weight: "semibold", fill: col, p.label))
          content((p.x + bar-w + 0.18, y-mid - 0.14 + dy), anchor: "west", text(font: fonts.mono, size: 6.3pt, fill: colors.muted, p.meta))
        }
      }
    }
  }))
})


// ============================================================================
// Figure 12: Binary Decision Tree with Leaf Class Proportion Bars (CeTZ 0.5.3)
// ============================================================================
#let fig-decision-tree() = fig-env({
  let c-ok = colors.accent
  let c-queue = rgb("#c98a5b")
  let c-stall = colors.warn

  let legend-item(col, label-txt) = stack(dir: ltr, spacing: 4pt,
    box(width: 9pt, height: 6.5pt, radius: 1pt, fill: col, stroke: 0.4pt + colors.ink, baseline: 10%),
    text(size: 7.2pt, fill: colors.ink, label-txt),
  )

  align(center, stack(spacing: 6pt,
    // Class legend
    align(right, stack(dir: ltr, spacing: 12pt,
      legend-item(c-ok, [Healthy]),
      legend-item(c-queue, [Queue Contention]),
      legend-item(c-stall, [GC / Thermal Stall]),
    )),
    cetz.canvas(length: 0.94cm, {
      import cetz.draw: *

      let draw-split(cx, cy, pred, n-txt, w: 3.1, h: 0.84) = {
        rect((cx - w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), radius: 0.1, fill: colors.surface, stroke: strokes.diagram + colors.ink)
        content((cx, cy + 0.16), text(font: fonts.mono, size: 7.0pt, weight: "bold", fill: colors.ink, pred))
        content((cx, cy - 0.18), text(size: 6.8pt, fill: colors.muted, n-txt))
      }

      let draw-leaf(cx, cy, title, n-txt, props, dom-txt, hi-color) = {
        let w = 2.90
        let h = 1.18
        rect((cx - w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), radius: 0.1, fill: colors.paper, stroke: 0.95pt + hi-color)
        // Top title + n
        content((cx, cy + 0.34), text(size: 7.3pt, weight: "bold", fill: hi-color, title))
        content((cx, cy + 0.08), text(size: 6.4pt, fill: colors.muted, n-txt))

        // Stacked horizontal proportion micro-bar
        let bw = 2.40
        let bh = 0.22
        let bx = cx - bw / 2
        let by = cy - 0.26
        let cols = (c-ok, c-queue, c-stall)
        let cur = bx
        for (i, p) in props.enumerate() {
          let seg = bw * p
          if seg > 0.01 {
            rect((cur, by), (cur + seg, by + bh), fill: cols.at(i), stroke: none)
          }
          cur += seg
        }
        rect((bx, by), (bx + bw, by + bh), fill: none, stroke: 0.5pt + colors.ink)
        content((cx, cy - 0.44), text(font: fonts.mono, size: 5.8pt, fill: colors.ink, dom-txt))
      }

      let branch(x0, y0, x1, y1, lbl-txt, side: "left") = {
        let ym = (y0 + y1) / 2
        line((x0, y0), (x0, ym), (x1, ym), (x1, y1), stroke: strokes.diagram + colors.muted, mark: (end: "stealth", fill: colors.muted, scale: 0.55))
        let lx = if side == "left" { (x0 + x1) / 2 - 0.18 } else { (x0 + x1) / 2 + 0.18 }
        content((lx, ym + 0.17), box(fill: colors.paper, inset: 1.2pt, text(size: 6.7pt, weight: "semibold", fill: if lbl-txt == "Yes" { colors.accent } else { colors.warn }, lbl-txt)))
      }

      // Level 0: Root
      draw-split(7.6, 5.15, "p99_queue <= 8.5 ms", "n = 12,400 spans", w: 3.45)

      // Level 1: Internal split nodes
      draw-split(3.15, 3.35, "cache_miss <= 18%", "n = 8,920", w: 3.05)
      draw-split(11.35, 3.35, "gc_pause <= 12 ms", "n = 3,480", w: 3.05)

      branch(7.6, 4.73, 3.15, 3.77, "Yes", side: "left")
      branch(7.6, 4.73, 11.35, 3.77, "No", side: "right")

      // Level 2: Leaves on left + internal split on right + Stall leaf on far right
      draw-leaf(1.50, 1.15, "Healthy", "n = 7,640", (0.96, 0.03, 0.01), "96% Healthy", c-ok)
      draw-leaf(4.65, 1.15, "Cache Pressure", "n = 1,280", (0.28, 0.64, 0.08), "64% Queue", c-queue)

      branch(3.15, 2.93, 1.50, 1.74, "Yes", side: "left")
      branch(3.15, 2.93, 4.65, 1.74, "No", side: "right")

      // Right sub-branch: internal split + direct leaf
      draw-split(9.40, 1.95, "in_flight <= 64", "n = 2,190", w: 2.75, h: 0.74)
      draw-leaf(13.85, 1.15, "GC / Thermal Stall", "n = 1,290", (0.03, 0.15, 0.82), "82% Stall", c-stall)

      branch(11.35, 2.93, 9.40, 2.32, "Yes", side: "left")
      branch(11.35, 2.93, 13.85, 1.74, "No", side: "right")

      // Level 3: Two leaves under in_flight <= 64
      draw-leaf(7.75, 0.05, "Burst Queue", "n = 1,540", (0.14, 0.79, 0.07), "79% Queue", c-queue)
      draw-leaf(10.95, 0.05, "Saturated", "n = 650", (0.04, 0.68, 0.28), "68% Queue / 28% Stall", c-queue)

      branch(9.40, 1.58, 7.75, 0.64, "Yes", side: "left")
      branch(9.40, 1.58, 10.95, 0.64, "No", side: "right")
    }),
  ))
})
