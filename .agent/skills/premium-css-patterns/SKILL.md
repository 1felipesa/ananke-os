---
name: premium-css-patterns
description: Modern CSS architecture (MDN 2026 Baseline), cascade layers, oklch/light-dark theming, container queries, compositor-only motion, progressive enhancement, and optional Material Design 3 (M3) profile.
allowed-tools: Read, Write, Edit, Glob, Grep
version: 2.0
priority: HIGH
---

# Modern CSS Architecture & Premium Patterns (MDN 2026)

> **CORE SKILL** — Build resilient, accessible, high-craft UIs using modern Web Platform Baseline CSS, with Material Design 3 (M3) available as an optional profile.
>
> **Live Source of Truth (`modern-web-guidance`):** Always pair this checklist with the installed official plugin `modern-web-guidance` (`https://github.com/GoogleChrome/modern-web-guidance`) before writing UI/CSS code:
> - `npx -y modern-web-guidance@latest search "<query>"` (2–5 words, framework-agnostic)
> - `npx -y modern-web-guidance@latest retrieve "<id>"`
> - `npx -y modern-web-guidance@latest legacy-scan .` (detect obsolete web patterns)

---

## 1. Cascade, Scope & Selectors

Control specificity structurally instead of fighting it:

- **Cascade Layers (`@layer`)**: Declare layer order upfront so overrides never rely on selector weight or `!important`.
  ```css
  @layer reset, tokens, base, components, utilities, overrides;
  ```
- **Low-Specificity Defaults**: Wrap base/reset rules in `:where(...)` (zero specificity). Use `:is(...)` to group selectors cleanly.
- **Component Encapsulation (`@scope`)**: Isolate component styles without deep BEM naming or high specificity.
- **Native CSS Nesting**: Keep nesting shallow (max 2–3 levels). Never mirror deep DOM trees.
- **Relational Selection (`:has()`)**: Style parent containers based on child state (e.g., `.card:has(input:checked)`, `form:has(:invalid)`) without JavaScript.
- **Logical Properties**: Always prefer `inline-size`, `block-size`, `margin-inline`, `padding-block`, `inset-inline` for native RTL/i18n support.

---

## 2. Color Systems, Tokens & Native Theming

- **Perceptual Color (`oklch()`)**: Define palette tokens in `oklch(L C H)` for predictable contrast and perceptual uniformity across hues.
- **Dynamic Mixing (`color-mix()`)**: Derive hover, active, border, and translucent surfaces from base tokens instead of hardcoded `rgba()` values:
  ```css
  --surface-tint: color-mix(in oklch, var(--color-primary) 12%, transparent);
  ```
- **Native Light/Dark Mode (`light-dark()`)**: Declare `color-scheme: light dark;` on `:root` and pair light/dark values in a single token:
  ```css
  :root {
    color-scheme: light dark;
    --surface: light-dark(oklch(0.98 0.005 250), oklch(0.16 0.01 250));
    --on-surface: light-dark(oklch(0.20 0.01 250), oklch(0.92 0.005 250));
  }
  ```
- **Typed Custom Properties (`@property`)**: Register custom properties with `<color>`, `<angle>`, `<length>`, or `<number>` so gradients and custom tokens can be smoothly animated.

---

## 3. Fluid Layouts & Modern Typography

| Technique | Pattern / Rule |
|-----------|----------------|
| **2D & Nested Grids** | Use CSS Grid for page/macro layouts and `grid-template-columns: subgrid` to align nested card internals. |
| **1D Alignment** | Use Flexbox for linear toolbars, navbars, and intrinsic wrapping. |
| **Container Queries** | Prefer `@container (inline-size >= 32rem)` and `cqi`/`cqb` units for component-level responsiveness. |
| **Dynamic Viewport** | Use `100dvh` / `100svh` instead of `100vh` to avoid mobile browser chrome jumps. |
| **Fluid Scales** | Use `clamp(min, preferred, max)` for typography and spacing tokens. |
| **Text Wrapping & Numbers** | Apply `text-wrap: balance` on headings, `text-wrap: pretty` on body copy, and `font-variant-numeric: tabular-nums` on metrics/tables. |
| **Off-screen Rendering** | Apply `content-visibility: auto; contain-intrinsic-size: auto 400px;` on long lists or below-the-fold sections. |

---

## 4. Motion, Micro-Interactions & Zero-JS Primitives

- **Compositor-Only Rule**: Never use `transition: all`. Animate only `transform`, `opacity`, `clip-path`, `filter`, or `@property`-registered variables.
- **Natural Easing**: Use physical curves (`cubic-bezier(0.2, 0, 0, 1)`) or `linear()` spring/bounce approximations.
- **Entry/Exit for Discrete States**: Use `@starting-style` + `transition-behavior: allow-discrete` for `<dialog>`, `[popover]`, and `display: none` toggles.
- **Intrinsic Size Animation**: Use `interpolate-size: allow-keywords` (with fallback) to animate `height: 0` to `height: auto` on accordions/drawers.
- **Progressive Enhancement (`@supports`)** for MDN 2025/2026 Newly Available features:
  - **Anchor Positioning**: `anchor-name`, `position-anchor`, `position-area`, `@position-try` for tooltips/menus without Floating UI.
  - **Scroll-Driven Animations**: `animation-timeline: scroll()` / `view()` + `animation-range` on the compositor thread.
  - **View Transitions**: `@view-transition { navigation: auto; }`, `view-transition-name`, `::view-transition-old/new`.
- **Mandatory Accessibility**: Always respect `@media (prefers-reduced-motion: reduce)` and provide clear `:focus-visible` rings.

---

## 5. Visual Craft & Glassmorphism

- **Glassmorphism**: Combine `backdrop-filter: blur(12px)`, `color-mix(in oklch, var(--surface) 75%, transparent)`, and a subtle `1px solid color-mix(in oklch, var(--on-surface) 14%, transparent)` border.
- **Multi-Stop & Mesh Gradients**: Layer radial gradients in `oklch` for smooth, banding-free depth.
- **Visual Comfort**: Avoid pure black (`#000000`) and pure white (`#FFFFFF`) on large reading surfaces; use tinted near-blacks and off-whites.

---

## 6. Optional Profile: Material Design 3 (M3)

Apply this profile **only when the project or operator requests Material Design 3**:

- **Tonal Color Roles**: `--md-sys-color-primary`, `--md-sys-color-on-primary`, `--md-sys-color-surface`, `--md-sys-color-surface-container`.
- **Tonal Elevation**: Express depth primarily through surface container color steps rather than heavy drop shadows.
- **Type & Shape Scales**: Use M3 Display/Headline/Title/Body/Label roles and intentional corner tokens (`--md-sys-shape-corner-small`, `extra-large`).

---

## 7. CSS Anti-Patterns (DON'T)

| ❌ Anti-Pattern | ✅ Modern Fix |
|-----------------|---------------|
| `transition: all 0.2s` | Explicit compositor properties: `transition: transform 0.2s ..., opacity 0.2s ...` |
| `!important` for specificity wars | Organize with `@layer` or lower base specificity with `:where()` |
| Deeply nested selectors (`.a .b .c span`) | Flatten with `@scope`, `:has()`, or max 2–3 levels of native nesting |
| Hardcoded `rgba()` / `#000000` / `#FFFFFF` | `oklch()`, `color-mix()`, and `light-dark()` semantic tokens |
| Fixed `width: 500px` / `100vh` | `inline-size: min(100%, 32rem)` and `100dvh` / `100svh` |
| JS `scroll` listeners for reveal/parallax | `@supports (animation-timeline: view())` Scroll-Driven Animations |
