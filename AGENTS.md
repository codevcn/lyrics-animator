# JIZURA Agent Instructions

This repository is JIZURA, a browser-based procedural motion-design and kinetic typography engine.

## Environment

Operating system: Windows 11.

Use Windows-compatible commands.

Python command:
py

Node command:
node

Main development server:
http://localhost:8765/

Vietnamese app:
http://localhost:8765/vi/

English app:
http://localhost:8765/en/

## Architecture

Important files:

- src/08_planner.js — composition and timeline planner
- src/08b_omakase.js — automatic visual direction/randomization
- src/09_render.js — Canvas2D renderer
- src/10_audio.js — audio and beat analysis
- src/11_export.js — MP4, PNG and AE export
- src/05b_registry.js — expression registry
- src/11p\_\*.js — expression packs
- src/12_ui.js — UI
- app/ — browser UI and translations
- ae/ — After Effects engine
- cep/ — After Effects CEP bridge
- dev/ — testing tools

## Build

After changing browser source files, run:

py build.py

Do not manually edit generated index.html files when the change belongs in src/ or app/.

## Development server

Run JIZURA locally using:

py -m http.server 8765

Open:

http://localhost:8765/vi/

## Testing

When modifying an expression pack, use the repository test tools where appropriate.

Build a pack test:

py dev/build*test.py <pack> src/11p*<pack>.js

Full expression smoke test:

py dev/build_test.py all --all-packs
py dev/smoke_all.py t_all

## Development rules

Preserve JIZURA's deterministic seeded rendering.

Do not use Math.random() inside expression rendering when deterministic helpers exist.

Follow the existing registry architecture instead of hardcoding new effects into the planner or renderer unless necessary.

Prefer adding new expressions through src/11p\_\*.js.

Keep browser and After Effects compatibility in mind.

Before declaring a UI or rendering task complete:

1. build the project;
2. start or verify the localhost server;
3. open the relevant page in the browser;
4. check for console errors;
5. visually verify the requested behavior.

Do not modify generated build artifacts as the primary source of a feature.

## Git

Do not push, force-push, reset, rebase, or delete branches unless explicitly requested.

Do not modify unrelated files.

## Icon Guidelines

When adding, replacing, or modifying icons in this codebase:

1. **Primary Source — `/iconify-cli`**:
   - Always prioritize using the `/iconify-cli` skill to search, inspect, and retrieve professional SVG vector icons.
   - Prefer consistent icon families (such as `lucide`, `tabler`, or `ph`) to preserve aesthetic harmony across the UI.
   - Retrieve clean inline SVG markup and use `currentColor` for strokes and fills so icons adapt dynamically to themes and hover states.

2. **Fallback Strategy**:
   - If `/iconify-cli` is unavailable, experiences network/API failure, or fails to find a suitable match:
     - Fallback to custom or alternative SVG icons.
     - **Always prioritize SVG icons over Unicode symbols or emoji**. Do not use emoji characters (e.g., 📁, 💾, ⚙️) or inconsistent Unicode glyphs for interactive UI elements.
     - Ensure fallback SVGs maintain standard vector attributes (`viewBox="0 0 24 24"`, scalable dimensions, stroke/fill styling).

## UI & Design System Guidelines (Authoritative: DESIGN.md)

All UI development, styling changes, component creations, and CSS refactoring in JIZURA must strictly conform to the specifications declared in [DESIGN.md](file:///d:/D-Personal/projects-ver-later/JIZURA/DESIGN.md).

### 1. Aesthetic Philosophy & Color-Blocking
- **Dark-First Precision**: JIZURA uses a sophisticated dark palette rooted in technical craftwork and kinetic typography.
- **Color-Blocking over Diffuse Shadows**: Visual depth is achieved primarily through stepped surface lightness, not blurry drop shadows:
  `Canvas (#0C0C0E) -> Surface (#1B1B20) -> SurfaceRaised (#2D2D32) -> Hairline Border (#2A2A31)`.
- **Interactive Accents**:
  - **Amber (`#F5A50C`)**: Primary accent for interactive states, key buttons, active indicators, and hover borders.
  - **Cyan (`#16F4D4`)**: Reserved for keyboard focus rings (`:focus-visible`) and dual-shadow CTA accents.

### 2. Design Tokens & Semantic Roles
- **Backgrounds**:
  - `canvas`: `#0C0C0E` — Root page background.
  - `surface`: `#1B1B20` — Cards, panels, toolbars, modal containers.
  - `surfaceRaised`: `#2D2D32` (or `var(--raised2)`) — Hovered containers, dropdown items, active pills.
- **Text & Foreground**:
  - `primary / ink`: `#ECE7E1` — Headings, prominent labels, primary button text, high-contrast readable copy.
  - `body / muted`: `#8E8A94` — Secondary labels, descriptions, captions, hints. **Never use for primary interactive copy**.
- **Borders & Dividers**:
  - `hairline`: `#2A2A31` — 1px subtle boundary for cards, sections, inputs.
  - `accent-1`: `#383840` — Secondary container and button borders.
  - Width: Strictly `1px` (`thin`). Never use arbitrary border widths (>1px) on standard controls.
- **Focus Indicator**:
  - `focus-ring`: `#16F4D4` — Mandatory 2px outline on `:focus-visible`.

### 3. Typography Architecture
- **UI & Body Copy**: `"IBM Plex Sans JP", sans-serif`. Standard UI text is `13px`, line-height `1.5–1.7`.
- **Editorial & Display Callouts**: `"Zen Old Mincho", serif` (`24px`, weight `900`, line-height `1`). **Exclusively reserved** for prominent brand marks (e.g. 字面 mark) and hero CTA buttons (e.g. "TẠO NGẪU NHIÊN" / "おまかせ"). Never use for body text, form fields, or standard buttons.
- **Code & Technical Data**: `"IBM Plex Mono", monospace` (`11px–13px`) for timestamps, timecodes, BPM, FPS, HUD metrics, and syntax inputs.
- **Letter-Spacing (Tracking)**: Use high letter-spacing (`1.54px–2.1px`) for uppercase section headings (`heading-xs`, `heading-sm`) to establish hierarchy without ballooning font sizes.

### 4. Spacing Scale & Layout Discipline
- **Base Grid**: `8px` (`spacing.xs`).
- **Strict Spacing Scale**:
  `4px (xxs)` | `8px (xs)` | `12px (sm)` | `16px (md)` | `20px (lg)` | `24px (xl)` | `28px (xxl)` | `32px (xxxl)`.
  **Do not invent intermediate values (e.g., 7px, 13px, 19px).**
- **Standard Padding**:
  - Cards, modals, sections: `16px` (`spacing.md`) to `20px` (`spacing.lg`).
  - Buttons and inputs: `8px` to `12px` horizontal, `4px` to `8px` vertical.
  - Horizontal page gutter: `16px` (`spacing.md`) across all viewports.

### 5. Geometry & Corner Radii
- **Angular Geometric Sharpness**:
  - `4px (rounded.sm)`: Standard for buttons, input fields, cards, modal dialogs, drawers.
  - `2px (rounded.xs)`: Small text badges, inline tags.
  - `0px (rounded.none)`: Dividers, sharp badge variants, full-width containers.
- **No Pill Shapes**: Do not use large rounded corners (`> 4px` or `9999px`) on buttons or cards. Only status indicator dots (e.g. sync dot) may be circular (`50%`).

### 6. Component Specs & Interaction States
- **Primary CTA (Hero)**:
  - Font: `Zen Old Mincho`, `22px`, weight `900`.
  - Fill: `#ECE7E1`, text: `#0C0C0E`, radius: `4px`.
  - Dual Shadow Accent: `-3px -2px 0 #16F4D4, 3px 2px 0 #F5A50C`.
  - Hover: Shadows expand to `-5px -3px 0 #16F4D4, 5px 3px 0 #F5A50C`.
- **Secondary / Standard Button**:
  - Font: `IBM Plex Sans JP`, `13px`, weight `400`–`600`.
  - Fill: `#1B1B20`, border: `1px solid #383840`, text: `#ECE7E1`, radius: `4px`.
  - Hover: Border changes to `#F5A50C`, background shifts to `#2D2D32`.
- **Inputs & Dropdowns**:
  - Fill: `#1B1B20`, border: `1px solid #2A2A31`, text: `#ECE7E1`, radius: `4px`.
  - Focus: `outline: 2px solid #16F4D4; outline-offset: 2px;`.
- **Active State**: `transform: translateY(1px) scale(0.99);`.
- **Disabled State**: `opacity: 0.45;` with shadows removed and neutral borders.

### 7. Elevation & Layering
- **Z-Index Hierarchy**:
  - `base`: `1`
  - `raised`: `2`
  - `dropdown / popover`: `20`
  - `sticky / header`: `200`
  - `modal / backdrop`: `1000`
  - `drawer`: `1001`
- **Shadow Treatments**:
  - Raised elements: `rgba(0, 0, 0, 0.2) 0px 1px 3px 0px`.
  - Modal / Overlays: `rgba(0, 0, 0, 0.55) 0px 20px 60px 0px`.

### 8. Strict Design Invariants (Don'ts)
- **NO Emoji or Unicode icons**: All interactive elements must use clean inline SVGs (via `/iconify-cli`).
- **NO Large Rounded Corners**: Never apply `border-radius > 4px` to buttons, cards, or inputs.
- **NO Missing Focus States**: All interactive elements must have the cyan (`#16F4D4`) `:focus-visible` outline.
- **NO Diffuse Blur Shadow Overload**: Prioritize stepped surface colors (`#0C0C0E` -> `#1B1B20` -> `#2D2D32`) over blurry box shadows.
- **NO Muted Text for Actions**: Do not use `#8E8A94` for primary action labels.
- **NO Font Misuse**: Never use `Zen Old Mincho` in standard UI controls, body text, or form inputs.


