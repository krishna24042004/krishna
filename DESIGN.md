---
name: PHISHGUARD AI
description: A reference-led dark cyber palette with teal, lime, and spectrum accents.
colors:
  core-bg: "#07090e"
  core-panel: "#11161f"
  core-teal: "#49ddc8"
  core-cyan: "#65e8f4"
  core-violet: "#9b5cff"
  core-pink: "#e94fca"
  core-green: "#27c87a"
  core-amber: "#ffb13b"
  core-red: "#ff4658"
  core-yellow: "#f0ed4b"
  core-text: "#f4f5f2"
typography:
  display:
    fontFamily: '"Segoe UI Variable", "Segoe UI", system-ui, sans-serif'
    fontSize: "clamp(42px, 5.1vw, 68px)"
    fontWeight: 720
    lineHeight: 1.04
    letterSpacing: "-0.052em"
  headline:
    fontFamily: '"Segoe UI Variable", "Segoe UI", system-ui, sans-serif'
    fontSize: "clamp(26px, 3vw, 36px)"
    fontWeight: 650
    lineHeight: 1.2
  body:
    fontFamily: '"Segoe UI Variable", "Segoe UI", system-ui, sans-serif'
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.75
  label:
    fontFamily: '"Segoe UI Variable", "Segoe UI", system-ui, sans-serif'
    fontSize: "10px"
    fontWeight: 800
    letterSpacing: "0.14em"
rounded:
  sm: "7px"
  md: "9px"
  lg: "11px"
  xl: "13px"
spacing:
  xs: "8px"
  sm: "12px"
  md: "18px"
  lg: "24px"
  xl: "32px"
components:
  button-primary:
    backgroundColor: "linear-gradient(112deg, #f3ef4c, {colors.core-yellow})"
    textColor: "#15160a"
    rounded: "{rounded.md}"
    padding: "0 17px"
    height: "46px"
  panel:
    backgroundColor: "{colors.core-panel}"
    textColor: "{colors.core-text}"
    rounded: "{rounded.lg}"
    padding: "18px"
  url-input:
    backgroundColor: "#0e1218"
    textColor: "#f4f5f2"
    rounded: "{rounded.md}"
    padding: "0 12px"
    height: "44px"
---

# Design System: PHISHGUARD AI

## Overview

**Creative North Star: "The Midnight Threat Spectrum"**

The interface follows the references' near-black graphite dashboards and vivid, role-based accents. Teal and cyan carry PHISHGUARD's analysis signal; a sharp lime-yellow primary action echoes the landing reference; violet and magenta differentiate analytics; and green, amber, and red communicate scan outcomes. Bright color is reserved for actions, data, and status on quiet charcoal surfaces.

Typography pairs a generous, tightly tracked landing headline with compact, readable dashboard labels and evidence. Motion is brief and purposeful: it brings attention to a new scan state without making the interface feel like an emergency or implying certainty.

**Key Characteristics:**
- Teal-led identity against near-black graphite surfaces.
- Lime-yellow primary action; violet and magenta for analytical series.
- Data-dense views with clear labels and visible evidence.
- Green, amber, and red preserve semantic risk meaning.

## Colors

The palette pairs near-black and graphite surfaces with bright accents sampled from the supplied references and assigned by role.

### Primary
- **Signal Teal** (`{colors.core-teal}`): Brand mark, analysis cues, and scan instrumentation.
- **Lime Yellow** (`{colors.core-yellow}`): Primary call to action; dark text maintains strong contrast.

### Secondary
- **Cool Cyan** (`{colors.core-cyan}`): Focus, links, and secondary analysis cues.
- **Signal Violet** (`{colors.core-violet}`) and **Magenta** (`{colors.core-pink}`): Analytics, selected navigation, and secondary highlights.

### Tertiary
- **Signal Green** (`{colors.core-green}`): Safe results and positive status.
- **Review Amber** (`{colors.core-amber}`): Suspicious and intermediate-risk states.
- **Threat Red** (`{colors.core-red}`): Phishing and high-risk states.

### Neutral
- **Graphite Black** (`{colors.core-bg}`): Main application background and atmospheric base.
- **Charcoal Panel** (`{colors.core-panel}`): Dashboard, analysis, and workbench surfaces.
- **Soft White** (`{colors.core-text}`): Main headings and high-priority readable content.

### Named Rules
**The Role-Locked Spectrum Rule.** Teal identifies analysis, lime-yellow marks the primary action, violet/magenta distinguish data, and green/amber/red retain their safe, suspicious, and phishing meanings.

## Typography

**Display Font:** Segoe UI Variable (with Segoe UI and system sans-serif fallbacks)<br>
**Body Font:** Segoe UI Variable (with Segoe UI and system sans-serif fallbacks)<br>
**Label/Mono Font:** No separate mono face; use the body family for labels and tabular data.

**Character:** A familiar, neutral sans-serif keeps evidence approachable. Scale and weight—not novelty or excessive letter spacing—create hierarchy.

### Hierarchy
- **Display** (720, `clamp(42px, 5.1vw, 68px)`, 1.04): Landing headline, with tight tracking.
- **Headline** (650, `clamp(26px, 3vw, 36px)`, 1.2): Major page and section headings.
- **Title** (650, 14–25px): Chart, panel, and scan-result titles.
- **Body** (400, 11–15px, up to 68ch): Supporting copy, explanations, and advisory details.
- **Label** (800, 8–10px, letter-spaced, often uppercase): Compact chart context, metadata, and scan-state labels.

## Layout

The landing surface balances a left-aligned message with a single geometric shield illustration. Dashboard content uses compact metric and chart groups, then gives saved scans a wide table; analysis prioritizes the verdict and score before evidence and recommendations. Content containers stay centered and fluid. The landing hero collapses to one column below 760px; dashboard charts and analysis panels stack at tablet widths. At 620px, navigation, metrics, tables, and feature details use tighter mobile layouts while retaining horizontal access to wide tabular records.

## Elevation & Depth

Depth comes primarily from neighboring graphite tones, fine neutral borders, and generous separation. A soft teal atmosphere supports the landing shield, while restrained violet/magenta accents add depth to analytical views. Shadows stay selective on the lime action and teal brand mark; large data panels remain quiet and nearly flat.

### Named Rules
**The Evidence-First Rule.** A scan result earns emphasis through its classification and evidence, not through glow, motion, or a dramatic shadow.

## Shapes

Use gently rounded corners, with controls and chips tighter than panels. Fine, low-contrast borders define dashboard surfaces. The shield illustration is the distinctive angular silhouette; surrounding interface geometry stays simple and consistently rounded.

## Components

### Buttons
- **Shape:** Compact, gently rounded controls (9px radius).
- **Primary:** Lime-yellow fill with near-black text, 46px high and 17px horizontal padding.
- **Hover / Focus:** A slight upward hover shift; keyboard focus receives a visible teal outline with offset.
- **Secondary / Ghost:** Transparent or subdued dark fill, fine border, and light text.

### Chips
- **Style:** Small, pill-shaped classification tags with restrained semantic text color.
- **State:** Safe uses green, Suspicious uses amber, and Phishing uses red; keep the label visible alongside color.

### Cards / Containers
- **Corner Style:** Rounded panels (11px) and slightly larger verdict surfaces (13px).
- **Background:** Charcoal panels separate from the page background through a subtle tonal step.
- **Shadow Strategy:** Prefer thin borders and tonal layering; reserve shadows for brand or action emphasis.
- **Border:** Fine, low-contrast cool stroke.
- **Internal Padding:** About 18–19px on desktop, reduced on mobile.

### Inputs / Fields
- **Style:** Dark fill, fine cool border, 9px radius, and compact horizontal padding.
- **Focus:** Teal border and a restrained outer focus ring.
- **Error / Disabled:** Preserve explicit error text and a visibly subdued disabled control.

### Navigation
- **Style:** A low-profile horizontal header with branded mark, quiet links, and one clear account action.
- **Mobile:** Hide secondary text links rather than compressing the brand and action into a crowded row.

### Scan Verdict
- **Style:** A wide, calm surface with the advisory title and submitted URL on one side and a legible risk score on the other.
- **State:** The surface tint and label follow Safe, Suspicious, or Phishing semantics. Keep uncertainty language visible.

## Do's and Don'ts

### Do:
- **Do** use the lime action against the graphite base; reserve green, amber, and red for classifications.
- **Do** use teal for analysis and violet/magenta to distinguish analytical series without coloring every surface.
- **Do** keep model evidence, recommendations, and labels readable at mobile widths.
- **Do** preserve visible keyboard focus and respect reduced-motion preferences.

### Don't:
- **Don't** use decorative grid overlays, excessive glow, or motion that implies certainty.
- **Don't** make safe, suspicious, and phishing states depend on color alone.
- **Don't** use elevated card shadows as a substitute for clear layout and hierarchy.
