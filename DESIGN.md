---
version: alpha
name: Jizura
description: |
  JIZURA's design embodies a dark, sophisticated aesthetic rooted in digital
  craftwork and precision. The system employs a nearly-achromatic palette
  anchored by warm grays and blacks, punctuated by a vibrant amber accent that
  signals interactivity and brand presence. Visual depth emerges not from
  layered shadows but from strategic color blocking—surfaces shift from canvas
  to surface to borders in distinct steps, creating a sense of intentional
  hierarchy. Typography mixing IBM Plex Sans JP for body and UI with Zen Old
  Mincho for prominent display creates a distinctive personality that bridges
  technical utility with editorial gravitas. The overall mood is minimalist yet
  expressive, favoring stark contrast and geometric precision.
source:
  url: "https://jizura.yangyry.site"
  pagesAnalyzed: 1
  extractedAt: 2026-11-08
  tokensMeasured: true
colors:
  primary: "#ECE7E1"
  accent: "#F5A50C"
  canvas: "#0C0C0E"
  surface: "#1B1B20"
  on-primary: "#0C0C0E"
  ink: "#ECE7E1"
  body: "#8E8A94"
  hairline: "#2A2A31"
  focus-ring: "#16F4D4"
  accent-1: "#383840"
  accent-2: "#120C00"
  accent-3: "#232329"
  accent-4: "#55525C"
typography:
  heading-sm:
    fontFamily: "IBM Plex Sans JP"
    fontSize: 15px
    fontWeight: 600
    lineHeight: 1.5
    letterSpacing: 2.1px
  heading-xs:
    fontFamily: "IBM Plex Sans JP"
    fontSize: 11px
    fontWeight: 600
    lineHeight: 1.5
    letterSpacing: 1.98px
  heading-xs-tight:
    fontFamily: "IBM Plex Sans JP"
    fontSize: 11px
    fontWeight: 600
    lineHeight: 1.5
    letterSpacing: 1.54px
  body-xl:
    fontFamily: "Zen Old Mincho"
    fontSize: 24px
    fontWeight: 900
    lineHeight: 1
    letterSpacing: 0.48px
  body-lg:
    fontFamily: "IBM Plex Sans JP"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 1.7
    letterSpacing: 0px
  button-md:
    fontFamily: "IBM Plex Sans JP"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: 0px
  button-md-strong:
    fontFamily: "IBM Plex Sans JP"
    fontSize: 13px
    fontWeight: 600
    lineHeight: 1.5
    letterSpacing: 0px
  button-md-2:
    fontFamily: "IBM Plex Sans JP"
    fontSize: 13px
    fontWeight: 700
    lineHeight: 1.5
    letterSpacing: 0px
  button-md-3:
    fontFamily: "IBM Plex Sans JP"
    fontSize: 13px
    fontWeight: 700
    lineHeight: 1.5
    letterSpacing: 1.04px
  button-sm:
    fontFamily: "IBM Plex Sans JP"
    fontSize: 12px
    fontWeight: 700
    lineHeight: 1.5
    letterSpacing: 0px
  button-xs:
    fontFamily: "IBM Plex Sans JP"
    fontSize: 11px
    fontWeight: 700
    lineHeight: 1.5
    letterSpacing: 0.55px
    textTransform: uppercase
  caption-md:
    fontFamily: "IBM Plex Sans JP"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: 0px
  caption-sm:
    fontFamily: "IBM Plex Sans JP"
    fontSize: 11px
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: 0px
  caption-sm-strong:
    fontFamily: "IBM Plex Sans JP"
    fontSize: 11px
    fontWeight: 500
    lineHeight: 1.5
    letterSpacing: 0px
  caption-xs:
    fontFamily: "IBM Plex Sans JP"
    fontSize: 10px
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: 0px
  code-sm:
    fontFamily: "IBM Plex Mono"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: 0px
  code-sm-strong:
    fontFamily: "IBM Plex Mono"
    fontSize: 13px
    fontWeight: 500
    letterSpacing: 0px
  code-sm-tight:
    fontFamily: "IBM Plex Mono"
    fontSize: 13px
    fontWeight: 700
    lineHeight: 1
    letterSpacing: 3.64px
  code-xs:
    fontFamily: "IBM Plex Mono"
    fontSize: 11px
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: 0px
  code-xs-strong:
    fontFamily: "IBM Plex Mono"
    fontSize: 11px
    fontWeight: 500
    letterSpacing: 0px
rounded:
  none: 0px
  xs: 2px
  sm: 4px
spacing:
  xxs: 4px
  xs: 8px
  sm: 12px
  md: 16px
  lg: 20px
  xl: 24px
  xxl: 28px
  xxxl: 32px
borderWidths:
  thin: 1px
shadows:
  sm: "rgba(0, 0, 0, 0.55) 0px 20px 60px 0px"
  md: "rgba(0, 0, 0, 0.2) 0px 1px 3px 0px"
elevationStrategy: progressive
themes:
  derived: light   # the other theme is the site's measured palette
  light:
    bg: "#FFFCF7"
    surface: "#F5F2ED"
    surfaceRaised: "#EDEAE6"
    text: "#1C1811"
    textMuted: "#706E68"
    border: "#DBD9D4"
    accent: "#956406"
    accentFg: "#FFFFFF"
    focusRing: "#079D87"
    elevation: shadow
  dark:
    bg: "#0C0C0E"
    surface: "#1B1B20"
    surfaceRaised: "#2D2D32"
    text: "#ECE7E1"
    textMuted: "#8E8A94"
    border: "#2A2A31"
    accent: "#F5A50C"
    accentFg: "#0B0B0C"
    focusRing: "#16F4D4"
    elevation: "border+surface"
components:
  button-primary:
    textColor: "{colors.on-primary}"
    height: 58px
    padding: "18px 14px 18px 14px"
    fontSize: 22px
    boxShadow: "{colors.focus-ring} -3px -2px 0px 0px, {colors.accent} 3px 2px 0px 0px"
    fontFamily: "Zen Old Mincho"
    fontWeight: 900
    lineHeight: 1
    rounded: "{rounded.sm}"
    backgroundColor: "{colors.primary}"
  button-filled:
    typography: "{typography.button-md}"
    textColor: "{colors.ink}"
    border: "1px solid {colors.accent-1}"
    height: 33.5px
    padding: "6px 12px 6px 12px"
    rounded: "{rounded.sm}"
    backgroundColor: "{colors.surface}"
  button-filled-lg:
    typography: "{typography.button-md-2}"
    textColor: "{colors.accent-2}"
    border: "1px solid {colors.accent}"
    height: 41.5px
    padding: "10px 12px 10px 12px"
    rounded: "{rounded.sm}"
    backgroundColor: "{colors.accent}"
  button-icon:
    textColor: "{colors.ink}"
    border: "1px solid {colors.accent-1}"
    height: 34px
    fontSize: 14px
    fontFamily: "IBM Plex Sans JP"
    fontWeight: 400
    lineHeight: 1.5
    rounded: "{rounded.sm}"
    backgroundColor: "{colors.surface}"
  badge-text:
    typography: "{typography.button-xs}"
    textColor: "{colors.body}"
    height: 16.5px
states:
  button-hover:
    target: button
    state: hover
    borderColor: "rgb(74, 74, 84)"
  button-disabled:
    target: button
    state: disabled
    opacity: 0.45
  button-active:
    target: button
    state: active
    transform: "translateY(1px) scale(0.99)"
  other-hover:
    target: other
    state: hover
    textColor: "rgb(239, 68, 68)"
    borderColor: "rgba(239, 68, 68, 0.3)"
    backgroundColor: "rgba(239, 68, 68, 0.1)"
breakpoints:
  - width: 375
    containerWidth: 1920
    gridColumns: 0
    navLinksVisible: 0
    menuToggleVisible: true
    headingPx: 11
    bodyPx: 13
    sectionPaddingX: 16
  - width: 768
    containerWidth: 1920
    gridColumns: 0
    navLinksVisible: 0
    menuToggleVisible: true
    headingPx: 11
    bodyPx: 13
    sectionPaddingX: 16
  - width: 1024
    containerWidth: 1920
    gridColumns: 8
    navLinksVisible: 0
    menuToggleVisible: true
    headingPx: 11
    bodyPx: 13
    sectionPaddingX: 16
  - width: 1280
    containerWidth: 1920
    gridColumns: 0
    navLinksVisible: 0
    menuToggleVisible: true
    headingPx: 11
    bodyPx: 13
    sectionPaddingX: 16
  - width: 1440
    containerWidth: 1920
    gridColumns: 0
    navLinksVisible: 0
    menuToggleVisible: true
    headingPx: 11
    bodyPx: 13
    sectionPaddingX: 16
coverage:
  statesFound: 24
  gradientsFound: 0
  rolesUnassigned: 4
  archetypesUnnamed: 0
  archetypesDetected: 0
  responsiveMeasured: true
  stylesheetsBlocked: true
  semanticRampDeclared: true
---

# Design System Inspired by JIZURA

## 1. Visual Theme & Atmosphere

JIZURA's design embodies a dark, sophisticated aesthetic rooted in digital craftwork and precision. The system employs a nearly-achromatic palette anchored by warm grays and blacks, punctuated by a vibrant amber accent that signals interactivity and brand presence. Visual depth emerges not from layered shadows but from strategic color blocking—surfaces shift from canvas to surface to borders in distinct steps, creating a sense of intentional hierarchy. Typography mixing IBM Plex Sans JP for body and UI with Zen Old Mincho for prominent display creates a distinctive personality that bridges technical utility with editorial gravitas. The overall mood is minimalist yet expressive, favoring stark contrast and geometric precision.

**Key Characteristics**
- Dark-first palette with warm gray and black neutrals
- Amber (`#F5A50C`) as the primary interactive accent
- Cyan focus indicators (`#16F4D4`) for keyboard navigation
- Geometric radius constraints (2px–4px) for controlled sharpness
- Progressive depth via surface color shifts rather than heavy shadows
- Typography mixing Japanese serif display with sans-serif UI
- Cyan and amber shadow accents on prominent CTAs for tactile emphasis

## 2. Color Palette & Roles

### Primary

- **Primary Brand / Ink** (`{colors.primary}` — `#ECE7E1`): Primary CTA fills, brand accent, active states, headings, and primary text on dark backgrounds. This near-white serves as the main actionable hue and reading voice.
- **Brand Accent** (`{colors.accent}` — `#F5A50C`): Secondary brand hue used alongside the primary in interactive states, hover effects, borders, and decorative shadows. Signals warmth and urgency.

### Accent Colors (Decorative)

- **Accent Decorative 1** (`{colors.accent-1}` — `#383840`): Unassigned decorative gray; used in visual texture and mid-tone accents.
- **Accent Decorative 2** (`{colors.accent-2}` — `#120C00`): Unassigned very dark brown; reserves for deep shadow or decorative overlay roles.
- **Accent Decorative 3** (`{colors.accent-3}` — `#232329`): Unassigned dark gray; used for subtle layering and tonal separation.
- **Accent Decorative 4** (`{colors.accent-4}` — `#55525C`): Unassigned mid-dark gray; reserves for secondary borders and dividers.

### Interactive

- **Focus Ring** (`{colors.focus-ring}` — `#16F4D4`): Keyboard focus indicator; bright cyan used in outline and box-shadow accents on buttons and form elements.

### Neutral Scale

- **Canvas** (`{colors.canvas}` — `#0C0C0E`): Default page background and primary text on brand-colored surfaces.
- **Surface** (`{colors.surface}` — `#1B1B20`): Card, panel, and container backgrounds; one step above canvas in lightness.
- **Body** (`{colors.body}` — `#8E8A94`): Body copy, secondary text, and labels on dark surfaces.
- **Hairline** (`{colors.hairline}` — `#2A2A31`): 1px borders, dividers, and subtle visual separators.

## 3. Typography Rules

### Font Family

**Primary:** IBM Plex Sans JP (https://fonts.googleapis.com/) with fallback `"IBM Plex Sans JP", "IBM Plex Sans", sans-serif`

**Secondary (Display):** Zen Old Mincho (https://fonts.googleapis.com/) with fallback `"Zen Old Mincho", serif`

**Monospace:** IBM Plex Mono (https://fonts.googleapis.com/) with fallback `"IBM Plex Mono", monospace`

### Hierarchy

| Role | Font | Size | Weight | Line Height | Letter Spacing | Notes |
|---|---|---|---|---|---|---|
| Heading XS | IBM Plex Sans JP | 11px | 600 | 1.5 | 1.98px | Tight tracking; used for small section titles |
| Heading XS Tight | IBM Plex Sans JP | 11px | 600 | 1.5 | 1.54px | Reduced letter-spacing variant |
| Heading SM | IBM Plex Sans JP | 15px | 600 | 1.5 | 2.1px | Primary heading size; high tracking |
| Body XL | Zen Old Mincho | 24px | 900 | 1 | 0.48px | Display weight; serif, used for prominent callouts |
| Body LG | IBM Plex Sans JP | 13px | 400 | 1.7 | 0px | Main body copy; generous line-height for readability |
| Button XS | IBM Plex Sans JP | 11px | 700 | 1.5 | 0.55px | Small button labels; uppercase text-transform |
| Button SM | IBM Plex Sans JP | 12px | 700 | 1.5 | 0px | Small button variant |
| Button MD | IBM Plex Sans JP | 13px | 400 | 1.5 | 0px | Standard button text |
| Button MD Strong | IBM Plex Sans JP | 13px | 600 | 1.5 | 0px | Medium weight button variant |
| Button MD 2 | IBM Plex Sans JP | 13px | 700 | 1.5 | 0px | Bold button variant |
| Button MD 3 | IBM Plex Sans JP | 13px | 700 | 1.5 | 1.04px | Bold button with letter-spacing |
| Caption XS | IBM Plex Sans JP | 10px | 400 | 1.5 | 0px | Smallest caption; metadata and hints |
| Caption SM | IBM Plex Sans JP | 11px | 400 | 1.5 | 0px | Small caption and labels |
| Caption SM Strong | IBM Plex Sans JP | 11px | 500 | 1.5 | 0px | Medium weight caption |
| Caption MD | IBM Plex Sans JP | 12px | 400 | 1.5 | 0px | Standard caption size |
| Code XS | IBM Plex Mono | 11px | 400 | 1.5 | 0px | Smallest code blocks |
| Code XS Strong | IBM Plex Mono | 11px | 500 | 1.5 | — | Monospace emphasis (line-height not measured) |
| Code SM | IBM Plex Mono | 13px | 400 | 1.5 | 0px | Standard code text |
| Code SM Strong | IBM Plex Mono | 13px | 500 | 1.5 | 0px | Monospace emphasis at standard size |
| Code SM Tight | IBM Plex Mono | 13px | 700 | 1 | 3.64px | Bold code with extreme letter-spacing |

### Principles

- **High Tracking on Headings:** Small heading sizes employ generous letter-spacing (1.54px–2.1px) to add visual hierarchy and breathing room.
- **Serif for Display:** Zen Old Mincho at 24px/900 weight is reserved for prominent callouts and hero text, providing editorial warmth against the utilitarian sans-serif body.
- **Monospace for Technical:** IBM Plex Mono covers all code and technical labels, with weight and spacing variations for emphasis.
- **Line-Height Generosity:** Body copy uses 1.7 line-height for comfort on dark backgrounds; buttons and captions compress to 1.5 for efficiency.
- **Letter-Spacing as Visual Signal:** Buttons and captions vary letter-spacing to signal size and weight hierarchy without altering font metrics.

## 4. Component Stylings

### Buttons

#### Primary (CTA)
- **Background:** `{colors.primary}` (`#ECE7E1`)
- **Text Color:** `{colors.canvas}` (`#0C0C0C`)
- **Font:** Zen Old Mincho, 22px, weight 900
- **Padding:** 18px 14px
- **Height:** 58px
- **Width:** 317px
- **Border Radius:** `{rounded.sm}` (4px)
- **Border:** None
- **Box Shadow:** `rgba(22, 244, 212, 1) -3px -2px 0px 0px, rgba(245, 165, 12, 1) 3px 2px 0px 0px` (cyan and amber shadow accents)
- **Line Height:** 22px
- **Hover State:** Background stays `#ECE7E1`; box-shadow becomes `-5px -3px 0 rgba(22, 244, 212, 1), 5px 3px 0 rgba(245, 165, 12, 1)` (larger shadow offset); color stays `#0C0C0C`
- **Active State:** Box-shadow becomes `-1px -1px 0 rgba(22, 244, 212, 1), 1px 1px 0 rgba(245, 165, 12, 1)`; transform: `translateY(1px) scale(0.99)`
- **Disabled State:** Opacity 0.45; box-shadow: none

#### Filled (Secondary)
- **Background:** `{colors.surface}` (`#1B1B20`)
- **Text Color:** `{colors.primary}` (`#ECE7E1`)
- **Font:** IBM Plex Sans JP, 13px, weight 400
- **Padding:** 6px 12px
- **Height:** 33.5px
- **Width:** 162px
- **Border:** `thin` (1px) solid `{colors.accent-1}` (`#383840`)
- **Border Radius:** `{rounded.sm}` (4px)
- **Line Height:** 19.5px
- **Box Shadow:** None
- **Hover State:** Border color changes to `{colors.accent}` (`#F5A50C`); text color becomes `{colors.primary}` (`#ECE7E1`)

#### Filled Large (CTA Secondary)
- **Background:** `{colors.accent}` (`#F5A50C`)
- **Text Color:** `{colors.accent-2}` (`#120C00`)
- **Font:** IBM Plex Sans JP, 13px, weight 700
- **Padding:** 10px 12px
- **Height:** 41.5px
- **Width:** 317px
- **Border:** `thin` (1px) solid `{colors.accent}` (`#F5A50C`)
- **Border Radius:** `{rounded.sm}` (4px)
- **Line Height:** 19.5px
- **Box Shadow:** None
- **Hover State:** Background becomes `rgba(255, 181, 42, 1)`; text color remains `#120C00`

#### Icon Button
- **Background:** `{colors.surface}` (`#1B1B20`)
- **Text Color:** `{colors.primary}` (`#ECE7E1`)
- **Font:** IBM Plex Sans JP, 14px, weight 400
- **Padding:** 0px
- **Height:** 34px
- **Width:** 40px
- **Border:** `thin` (1px) solid `{colors.accent-1}` (`#383840`)
- **Border Radius:** `{rounded.sm}` (4px)
- **Line Height:** 21px
- **Box Shadow:** None

### Badges

#### Text Badge
- **Background:** Transparent (rgba(0, 0, 0, 0))
- **Text Color:** `{colors.body}` (`#8E8A94`)
- **Font:** IBM Plex Sans JP, 11px, weight 700
- **Padding:** 0px
- **Height:** 16.5px
- **Width:** Auto (measured: 41.3125px on example)
- **Border:** None
- **Border Radius:** `{rounded.none}` (0px)
- **Line Height:** 16.5px
- **Box Shadow:** None

### Cards & Containers

- **Background:** `{colors.surface}` (`#1B1B20`)
- **Border:** `thin` (1px) solid `{colors.hairline}` (`#2A2A31`)
- **Border Radius:** `{rounded.sm}` (4px) or `{rounded.none}` (0px) depending on context
- **Padding:** Contextual; typically `{spacing.md}` (16px) to `{spacing.lg}` (20px)

### Inputs & Forms

- **Background:** `{colors.surface}` (`#1B1B20`)
- **Border:** `thin` (1px) solid `{colors.hairline}` (`#2A2A31`)
- **Text Color:** `{colors.primary}` (`#ECE7E1`)
- **Font:** IBM Plex Sans JP, 13px, weight 400
- **Padding:** `{spacing.sm}` (12px)
- **Border Radius:** `{rounded.sm}` (4px)
- **Focus State:** Outline 2px solid `{colors.focus-ring}` (`#16F4D4`)

### Navigation

- **Background:** `{colors.canvas}` (`#0C0C0E`)
- **Link Text Color:** `{colors.body}` (`#8E8A94`)
- **Link Hover State:** Text color becomes `{colors.primary}` (`#ECE7E1`)
- **Active Link:** Text color `{colors.accent}` (`#F5A50C`)
- **Font:** IBM Plex Sans JP, `{typography.body-lg}` (13px, weight 400)

## 5. Layout Principles

### Spacing System

**Base Unit:** `{spacing.xs}` (8px)

**Scale:**
- `{spacing.xxs}` = 4px — Micro gutters and tight component spacing
- `{spacing.xs}` = 8px — Standard component padding
- `{spacing.sm}` = 12px — Small section gutters
- `{spacing.md}` = 16px — Primary section spacing and card padding
- `{spacing.lg}` = 20px — Major section spacing
- `{spacing.xl}` = 24px — Large spacing between major sections
- `{spacing.xxl}` = 28px — Extra-large spacing
- `{spacing.xxxl}` = 32px — Maximum section margin

**Usage Context:**
- Buttons and form inputs: `{spacing.xs}` to `{spacing.sm}` padding
- Cards and containers: `{spacing.md}` to `{spacing.lg}` padding
- Section vertical spacing: `{spacing.lg}` to `{spacing.xl}`
- Page horizontal gutters: `{spacing.md}` (16px)

### Grid & Container

- **Max Content Width:** 1920px (measured at all breakpoints)
- **Column Strategy:** 8-column grid observed at 1024px breakpoint; column count not variable across measured sizes
- **Section Padding Horizontal:** `{spacing.md}` (16px) consistently across all breakpoints (375px–1440px)
- **Flexible Single-Column Layout:** Content flows in a single vertical column on all measured viewports, with the menu toggle always visible

### Whitespace Philosophy

JIZURA employs deliberate, breathing whitespace to separate functional regions. Spacing scales are used consistently to create rhythm: small units (`{spacing.xs}`, `{spacing.sm}`) bind related UI elements, while larger scales (`{spacing.lg}`, `{spacing.xl}`) mark semantic boundaries between sections. Dark backgrounds amplify the effect of whitespace, making breathing room feel intentional rather than empty.

### Border Radius Scale

- `{rounded.none}` = 0px — Sharp edges; used on badges and some decorative elements
- `{rounded.xs}` = 2px — Minimal softening on badge-like elements
- `{rounded.sm}` = 4px — Primary radius for buttons, inputs, cards, and containers

**Component Application:**
- Buttons: `{rounded.sm}` (4px)
- Inputs: `{rounded.sm}` (4px)
- Badges: `{rounded.xs}` (2px)
- Cards: `{rounded.sm}` (4px) or `{rounded.none}` (0px)

### Border Widths

- **thin** = 1px — Default border width for buttons, inputs, containers, and dividers

## 6. Depth & Elevation

| Level | Treatment | Use |
|---|---|---|
| Flat | No shadow | Badges, text-only elements, backgrounds |
| Raised MD | `rgba(0, 0, 0, 0.2) 0px 1px 3px 0px` | Buttons, interactive elements |
| Accent Lift LG | `rgb(245, 165, 12) 0px -2px 0px 0px inset` | Primary button decorative shadow |
| Modal SM | `rgba(0, 0, 0, 0.55) 0px 20px 60px 0px` | Modals and deep overlays |

**Shadow Philosophy:**

JIZURA's elevation strategy is progressive but restrained. Rather than relying on diffuse blur-based shadows for depth, the system employs color-blocking as the primary depth signal—surfaces shift from `{colors.canvas}` to `{colors.surface}` to `{colors.hairline}`. Where shadows are used, they are sharp and directional (cyan and amber accents on primary CTAs) or deep and atmospheric (modal shadows). This creates a tactile, almost printed appearance.

### Opacity Levels

- **70%** (`0.7`) — Light hover states and subtle overlays
- **55%** (`0.55`) — Modal backdrop and deep shadows
- **45%** (`0.45`) — Disabled button state

### Z-index / Layering

- **base** = 1 — Default document flow
- **base** = 2 — Slightly raised elements
- **dropdown** = 20 — Dropdown menus and popovers
- **sticky** = 200 — Sticky/fixed headers and navigation
- **modal** = 1000 — Modals, overlays, and topmost content

## 7. Do's and Don'ts

### Do

- Use the amber accent (`{colors.accent}` — `#F5A50C`) sparingly to highlight primary interactions and CTAs.
- Maintain consistent `{spacing.md}` (16px) horizontal padding on all viewport sizes; do not reduce gutters on mobile.
- Apply cyan focus rings (`{colors.focus-ring}` — `#16F4D4`) to all keyboard-navigable elements for accessibility.
- Pair serif display text (Zen Old Mincho) with sans-serif body copy (IBM Plex Sans JP) to signal visual hierarchy.
- Use color-blocking (surface shifts) to establish depth before resorting to shadows.
- Keep button border-radius at `{rounded.sm}` (4px) for consistency; avoid 0px unless specifically decorative.
- Employ IBM Plex Mono for all code, technical labels, and monospace content.
- Layer amber and cyan shadows on primary CTAs to create tactile emphasis.

### Don't

- Mix sans-serif and serif fonts within a single heading; reserve Zen Old Mincho for display-weight callouts only.
- Exceed `{spacing.xl}` (24px) for standard component padding; use `{spacing.xxxl}` (32px) only for major section margins.
- Apply rounded corners larger than `{rounded.sm}` (4px); the system is intentionally angular, not pill-shaped.
- Use `{colors.body}` (`#8E8A94`) for interactive text; reserve it for secondary labels and disabled states.
- Apply blur-based shadows without color-blocking; prioritize surface color shifts.
- Vary button border width; keep all borders at `thin` (1px).
- Use opacity to hide disabled buttons; combine opacity (0.45) with visual feedback (no shadow, changed border color).
- Forget keyboard focus states; cyan focus rings are mandatory.

## 8. Responsive Behavior

### Breakpoints

| Viewport | Content Column | Grid Columns | Nav Links Visible | Menu Toggle | Largest Heading | Body | Section Padding-X |
|---|---|---|---|---|---|---|---|
| 375px | 1920px | — | 0 | yes | 11px (`{typography.heading-xs}`) | 13px (`{typography.body-lg}`) | 16px (`{spacing.md}`) |
| 768px | 1920px | — | 0 | yes | 11px (`{typography.heading-xs}`) | 13px (`{typography.body-lg}`) | 16px (`{spacing.md}`) |
| 1024px | 1920px | 8 | 0 | yes | 11px (`{typography.heading-xs}`) | 13px (`{typography.body-lg}`) | 16px (`{spacing.md}`) |
| 1280px | 1920px | — | 0 | yes | 11px (`{typography.heading-xs}`) | 13px (`{typography.body-lg}`) | 16px (`{spacing.md}`) |
| 1440px | 1920px | — | 0 | yes | 11px (`{typography.heading-xs}`) | 13px (`{typography.body-lg}`) | 16px (`{spacing.md}`) |

**Key Observations:**
- No responsive text scaling detected; heading and body sizes remain constant across all breakpoints.
- Horizontal padding is static at `{spacing.md}` (16px) on all screen sizes; no mobile-specific gutter reduction.
- Navigation menu toggle is always visible; no nav links are exposed at any measured breakpoint.
- Single-column layout throughout; grid structure observed at 1024px (8 columns) but not visibly used to vary layout.

### Touch Targets

- **Minimum Interactive Height:** 34px (icon buttons); 33.5px–41.5px for standard buttons
- **Minimum Interactive Width:** 40px (icon buttons)
- **Padding:** `{spacing.xs}` (8px) to `{spacing.sm}` (12px) around interactive elements for touch comfort

### Collapsing Strategy

- **Mobile (375px–768px):** Single-column layout with full-width buttons and inputs. Navigation remains hamburger-only; no visible nav links.
- **Tablet (1024px):** Layout remains single-column. 8-column grid available but not visibly used to split layout.
- **Desktop (1280px+):** Single-column layout persists; no multi-column layout observed. Content and controls remain full-width.

**Behavior:**
- Buttons scale to container width; primary CTAs maintain 317px width where space allows, else adapt to container.
- Form inputs and cards flex to available width; padding remains `{spacing.md}` (16px) on all sides.
- Typography does not resize; hierarchy is maintained through weight and color rather than size scaling.

## 9. Agent Prompt Guide

### Quick Color Reference

- **Primary CTA:** Primary (`#ECE7E1`) text on Brand Accent (`#F5A50C`) background, or vice versa
- **Background:** Canvas (`#0C0C0E`)
- **Surface/Cards:** Surface (`#1B1B20`)
- **Heading Text:** Primary (`#ECE7E1`) on dark backgrounds
- **Body Text:** Body (`#8E8A94`) for secondary content
- **Borders & Dividers:** Hairline (`#2A2A31`) for subtle, Focus Ring (`#16F4D4`) for keyboard navigation
- **Accent (Interactive):** Brand Accent (`#F5A50C`) for hover states and secondary CTAs
- **Decorative Accents:** Accent 1–4 (`#383840`, `#120C00`, `#232329`, `#55525C`) for texture and visual layering

### Iteration Guide

1. **Start with Color Blocking:** Establish depth via surface color shifts (`#0C0C0E` → `#1B1B20` → `#2A2A31`) before adding shadows.
2. **Typography Hierarchy via Tracking:** Use letter-spacing (1.54px–2.1px on headings, 0px on body) to signal size and importance, not just font-size changes.
3. **Button Emphasis via Directional Shadows:** Primary CTAs get cyan (`#16F4D4`) and amber (`#F5A50C`) shadow accents; secondary buttons stay flat with border changes on hover.
4. **Consistent Radius:** Keep all rounded elements at 4px (`{rounded.sm}`); sharp borders (0px) are reserved for badges and decorative elements.
5. **Spacing Discipline:** Use the 4px–32px scale; don't invent intermediate values. 16px (`{spacing.md}`) is the default for cards, sections, and gutter padding.
6. **Focus Accessibility:** Every interactive element must have a cyan 2px outline on `:focus-visible`; do not skip keyboard navigation styling.
7. **Dark-First Assumption:** All text, borders, and backgrounds assume `#0C0C0E` canvas; test contrast against this baseline.
8. **Font Family Separation:** IBM Plex Sans JP for all UI and body; Zen Old Mincho (24px, weight 900) only for editorial display; IBM Plex Mono for code.
9. **Hover State Patterns:** Borders change to amber, shadows enlarge or shift, text may lighten; do not rely on background color alone for hover feedback.
10. **Disabled UX:** Combine opacity (45%) with removal of shadows and border color changes to signal unavailability clearly.

## 10. Known Gaps

- **Interaction States Not Measured:** Focus, active, and disabled states were extracted from stylesheets, but hover interactions on less common elements (e.g., complex form states, nested dropdowns, multi-select patterns) may not be fully captured.
- **Gradients & Decorative Meshes:** No gradients or mesh overlays were observed in the extracted styles; all surfaces use solid colors.
- **4 Unassigned Accent Colors:** Accent colors 1–4 (`#383840`, `#120C00`, `#232329`, `#55525C`) have no measured semantic role; they are inferred as decorative and may be used for texture, layering, or bespoke component styling not visible in the sampled page.
- **Cross-Origin Stylesheets:** Some stylesheets were cross-origin and unreadable, so CSS-declared details (e.g., vendor prefixes, calc()-based spacing, or animation keyframes) may be missing.
- **Authentication-Gated Content:** Only the public-facing pages were analyzed; surfaces behind login or paywall were not visited and may employ additional component patterns, colors, or typography roles.
- **Responsive Grid Behavior:** An 8-column grid was measured at 1024px but never visibly used to split layout; the actual grid strategy (e.g., when columns activate, how they reflow) is unclear.
- **Animation & Transition Timing:** No animation keyframes, transition durations, or easing functions were extracted from the available styles.
- **Status Colors (Error/Success/Warning):** No semantic color ramp for validation states (error, success, warning, info) was observed; the system may not expose these roles, or they may be context-specific and not globally declared.
- **Light Mode / Dark Mode:** Only one theme was measured (dark). A derived light theme was calculated but is not confirmed as a shipped variant; treat single-theme assumption as verified from the site alone.
- **Line-Height on Code Strong Variants:** Code SM Strong and Code XS Strong have weight data but line-height was not measurable; they may inherit from context or use dynamic values.

---

**tokens:**

```yaml
colors:
  primary:
    value: "#ECE7E1"
    description: "Primary brand ink; used for CTAs, headings, and primary text"
  accent:
    value: "#F5A50C"
    description: "Brand accent; interactive and secondary CTA hue"
  accent-1:
    value: "#383840"
    description: "Decorative accent; mid-dark gray"
  accent-2:
    value: "#120C00"
    description: "Decorative accent; very dark brown"
  accent-3:
    value: "#232329"
    description: "Decorative accent; dark gray"
  accent-4:
    value: "#55525C"
    description: "Decorative accent; secondary border gray"
  canvas:
    value: "#0C0C0E"
    description: "Default page background; text on brand surfaces"
  surface:
    value: "#1B1B20"
    description: "Card and panel backgrounds"
  body:
    value: "#8E8A94"
    description: "Body copy and secondary text"
  hairline:
    value: "#2A2A31"
    description: "1px borders and dividers"
  focus-ring:
    value: "#16F4D4"
    description: "Keyboard focus indicator; bright cyan"

typography:
  heading-xs:
    font-family: "IBM Plex Sans JP"
    font-size: "11px"
    font-weight: 600
    line-height: 1.5
    letter-spacing: "1.98px"
  heading-sm:
    font-family: "IBM Plex Sans JP"
    font-size: "15px"
    font-weight: 600
    line-height: 1.5
    letter-spacing: "2.1px"
  body-lg:
    font-family: "IBM Plex Sans JP"
    font-size: "13px"
    font-weight: 400
    line-height: 1.7
    letter-spacing: "0px"
  button-md:
    font-family: "IBM Plex Sans JP"
    font-size: "13px"
    font-weight: 400
    line-height: 1.5
    letter-spacing: "0px"
  caption-sm:
    font-family: "IBM Plex Sans JP"
    font-size: "11px"
    font-weight: 400
    line-height: 1.5
    letter-spacing: "0px"
  caption-md:
    font-family: "IBM Plex Sans JP"
    font-size: "12px"
    font-weight: 400
    line-height: 1.5
    letter-spacing: "0px"
  heading-xs-tight:
    font-family: "IBM Plex Sans JP"
    font-size: "11px"
    font-weight: 600
    line-height: 1.5
    letter-spacing: "1.54px"
  button-md-2:
    font-family: "IBM Plex Sans JP"
    font-size: "13px"
    font-weight: 700
    line-height: 1.5
    letter-spacing: "0px"
  button-md-3:
    font-family: "IBM Plex Sans JP"
    font-size: "13px"
    font-weight: 700
    line-height: 1.5
    letter-spacing: "1.04px"
  caption-sm-strong:
    font-family: "IBM Plex Sans JP"
    font-size: "11px"
    font-weight: 500
    line-height: 1.5
    letter-spacing: "0px"
  button-sm:
    font-family: "IBM Plex Sans JP"
    font-size: "12px"
    font-weight: 700
    line-height: 1.5
    letter-spacing: "0px"
  caption-xs:
    font-family: "IBM Plex Sans JP"
    font-size: "10px"
    font-weight: 400
    line-height: 1.5
    letter-spacing: "0px"
  button-md-strong:
    font-family: "IBM Plex Sans JP"
    font-size: "13px"
    font-weight: 600
    line-height: 1.5
    letter-spacing: "0px"
  button-xs:
    font-family: "IBM Plex Sans JP"
    font-size: "11px"
    font-weight: 700
    line-height: 1.5
    letter-spacing: "0.55px"
    text-transform: "uppercase"
  body-xl:
    font-family: "Zen Old Mincho"
    font-size: "24px"
    font-weight: 900
    line-height: 1
    letter-spacing: "0.48px"
  code-xs:
    font-family: "IBM Plex Mono"
    font-size: "11px"
    font-weight: 400
    line-height: 1.5
    letter-spacing: "0px"
  code-sm:
    font-family: "IBM Plex Mono"
    font-size: "13px"
    font-weight: 400
    line-height: 1.5
    letter-spacing: "0px"
  code-sm-strong:
    font-family: "IBM Plex Mono"
    font-size: "13px"
    font-weight: 500
    letter-spacing: "0px"
  code-xs-strong:
    font-family: "IBM Plex Mono"
    font-size: "11px"
    font-weight: 500
    letter-spacing: "0px"
  code-sm-tight:
    font-family: "IBM Plex Mono"
    font-size: "13px"
    font-weight: 700
    line-height: 1
    letter-spacing: "3.64px"

spacing:
  xxs: "4px"
  xs: "8px"
  sm: "12px"
  md: "16px"
  lg: "20px"
  xl: "24px"
  xxl: "28px"
  xxxl: "32px"

rounded:
  none: "0px"
  xs: "2px"
  sm: "4px"

shadows:
  md:
    value: "rgba(0, 0, 0, 0.2) 0px 1px 3px 0px"
    description: "Raised button shadow"
  lg:
    value: "rgb(245, 165, 12) 0px -2px 0px 0px inset"
    description: "Accent lift on primary button"
  sm:
    value: "rgba(0, 0, 0, 0.55) 0px 20px 60px 0px"
    description: "Modal and deep overlay shadow"

opacity:
  disabled: 0.45
  overlay: 0.55
  hover-light: 0.7

z-index:
  base: 1
  base-alt: 2
  dropdown: 20
  sticky: 200
  modal: 1000
```