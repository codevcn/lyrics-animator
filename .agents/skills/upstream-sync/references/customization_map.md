# JIZURA Studio Customization Map & Invariants

Reference map separating **upstream `852wa/JIZURA` code** from **JIZURA Studio extensions** on the `studio` branch.

## 1. Git Topology

| Role | Name | URL / Target | Rule |
| :--- | :--- | :--- | :--- |
| Upstream source | `upstream` | `https://github.com/852wa/JIZURA.git` | Fetch only (`git fetch upstream --tags`). Never push. |
| Studio repo | `origin` | `https://github.com/codevcn/lyrics-animator.git` | Push `studio` branch only. |
| Clean upstream mirror | `main` (local) | Tracks `upstream/main` | Fast-forward only during sync; never commit Studio work here. |
| Studio development | `studio` (local) | Tracks `origin/studio` | Active working branch; always commit local work before syncing upstream. |

---

## 2. File Ownership Zones

### Zone A — Upstream-Owned (Safe Auto-Merge When Unedited Locally)
- Core browser modules: `src/01_util.js`, `src/02_fonts.js`, `src/02b_lang.js`, `src/03_text.js`, `src/04_styles.js`, `src/05_anim.js`, `src/05b_registry.js`, `src/06_layouts.js`, `src/07_decor.js`, `src/08_planner.js`, `src/08b_omakase.js`, `src/09_render.js`, `src/11_export.js`, `src/11q_sets.js`
- Expression packs: `src/11p_*.js`
- After Effects / CEP sources: `ae/*`, `cep/*`, `build_ae.py`, `build_cep.py`
- Localization modules for other languages: `app/i18n.py`, `app/i18n_id.py`, `app/i18n_ko.py`, `app/i18n_zh_hans.py`, `app/i18n_zh_hant.py`, `app/chinese.py`, `app/chinese.js`, `app/chinese_hans.js`, `app/korean.py`, `app/korean.js`
- Docs, vendor, tools, tests: `VERSION`, `CHANGELOG.md`, `README*.md`, `docs/*`, `vendor/*`, `tools/export_*.js`, `tools/fold_readme.py`, `tools/check_page_js.py`, `dev/build_test.py`, `dev/smoke_all.py`, `dev/ae_*.js`, `dev/aeom.js`, `dev/cost_scan.py`, `dev/overview.py`, `dev/pack_sheet.py`

> **Semantic Trigger Rule**: Even when Zone A merges cleanly, inspect downstream impact if `src/08_planner.js` (AI timing contract), `src/11p_*.js` / `src/04_styles.js` / `src/08b_omakase.js` (new styles/moods/parts needing smoke test + `vi`/`en` labels), or `app/i18n.py` (build/nav API) changed.

### Zone B — Generated Artifacts (Rebuild / Auto-Resolve)
- **Web Editions (Always rebuilt by `py build.py`)**:
  `index.html`, `en/index.html`, `vi/index.html`, `id/index.html`, `ko/index.html`, `zh-hans/index.html`, `zh-hant/index.html`, `sitemap.xml`
- **AE/CEP Prebuilt Artifacts (Web-only default policy)**:
  `JIZURA_AE.jsx`, `JIZURA_AE_en.jsx`, `JIZURA_CEP.zip`, `JIZURA_CEP_en.zip`, `ae/data.json`
  *(If Studio has not modified `ae/`, take upstream `--theirs` during merge to avoid noisy binary/minified zip conflicts. Only run `node tools/export_ae_data.js`, `build_ae.py`, `build_cep.py` if explicitly requested.)*

### Zone C — Protected Studio-Owned (Never Overwrite or Delete)
- Backend & AI alignment: `server/local_server.py`, `server/modal_app.py`, `data/jizura.db`, `data/audio/`
- Deploy & Windows launchers: `deploy_vps.py`, `deploy_to_vps.cmd`, `run-tool.cmd`, `run-project.cmd`, `init-project.cmd`
- Project governance & design spec: `AGENTS.md`, `DESIGN.md`, `.agents/`
- Studio tests: `dev/test_sqlite_backend.py`, `dev/test_ai_frontend.py`, `dev/test_modal_e2e.py`, `dev/test_complex_e2e.py`
- Branding / PWA assets: `apple-touch-icon.png`, `favicon-96x96.png`, `favicon.ico`, `favicon.svg`, `site.webmanifest`, `web-app-manifest-192x192.png`, `web-app-manifest-512x512.png`

### Zone D — Hybrid Conflict Hotspots (3-Way Merge + Mandatory Semantic Audit)
- `src/12_ui.js`
- `src/10_audio.js`
- `app/body.html`
- `app/style.css`
- `build.py`
- `app/english.py`
- `app/i18n_vi.py`
- `tools/check_i18n.py`
- `.gitignore`

---

## 3. Critical Studio Contracts (Must Survive Every Sync)

### A. HTML DOM & Build Hooks (`app/body.html` + `build.py`)
- `app/body.html` must preserve:
  - Header switcher & sync dot: `#btnProjects`, `#syncIndicator`
  - Right header cluster: `.header-right`, `<!-- @LANG_NAV@ -->` placeholder (replaced by `build.py`), `#btnAppDrawer`
  - Slide-out drawer `#appDrawer` (`#drawerBackdrop`, `#btnCloseDrawer`, `#btnProjectsDrawer`, `#fileProject`, `#btnSave`, `#btnAE`, `#btnReset`, `#btnTerms`)
  - AI Sync controls & dialogs: `#btnAiAlign`, `#btnAiConfig`, `#aiConsentDlg` (`#btnConfirmAiConsent`), `#aiConfigDlg` (`#aiApiUrlInput`, `#aiApiLangSelect`, `#btnResetAiConfig`, `#btnSaveAiConfig`)
  - SQLite Project Manager dialog: `#projectDlg` (`#projSearchInput`, `#btnNewProject`, `#btnDupProject`, `#projectListContainer`, `#projectListLoading`, `#projectListItems`, `#projDbStatus`)
- `build.py` must preserve:
  - `replace('<!-- @LANG_NAV@ -->', language_nav, 1)`
  - `<link>` favicon & `/site.webmanifest` tags in `<head>`
  - Injection marker in `src/12_ui.js`: `/* ============================================================\n   JIZURA — editor UI`

### B. Audio & Storage Hooks (`src/10_audio.js`)
- `J.hashBuffer`, `J.hashString`
- `J.saveSong(file, projectId)` -> uploads to `/api/projects/<id>/audio` when `projectId` present, falls back/mirrors to IndexedDB
- `J.loadSong(projectId, expectedName)` -> fetches `/api/projects/<id>/audio` before IndexedDB fallback
- `J.forgetSong(projectId)` -> `DELETE /api/projects/<id>/audio` + IndexedDB cleanup
- `J.createDemoAudio(duration, bpm)` -> deterministic WebAudio lo-fi beat + 50Hz energy + 1600-bin peaks

### C. Editor UI, SQLite Studio & AI Alignment Hooks (`src/12_ui.js`)
- `J.ICON` Lucide inline SVG registry (no emojis in interactive UI)
- `S` state additions: `projectId`, `serverOnline`, `saveStatus`, `projectList`
- Demo audio helpers: `getDemoAudioLabel`, `initDemoAudio`, plus `audioLike()` treating `a.isDemo` as `duration = 0` for planner
- Studio project lifecycle: `updateSyncIndicator`, `updateProjHeaderButton`, `flushSave`, `openProjectManager`, `loadAndRenderProjects`, `renderProjectList`, `switchProject`, `createNewProject`, `duplicateCurrentProject`, `initStudioStorage` (called in `boot()`)
- AI Alignment: `AI_DEFAULT_URL`, `AI_DEFAULT_LANG` (`'vi'`), `applyAiAlignment(data)` writing `P.timing.lineTimes` & `setOv(targetIdx, { cutTime })`, `runAiAlignment()` checking `/api/ai_cache/lookup` -> `POST /align` -> `/api/ai_cache/store`, `openAiConfig`, `saveAiConfig`, `resetAiConfig`
- External CEP/test API: `J.uiApi` exposing `applyAiAlignment`, `runAiAlignment`, `switchProject`, `openProjectManager`, etc.

### D. Design System & Localization Rules
- **DESIGN.md / AGENTS.md**: Dark palette `#0C0C0E` / `#1B1B20` / `#2D2D32` / `#2A2A31`; amber `#F5A50C` primary accent; cyan `#16F4D4` `:focus-visible`; `border-radius <= 4px` (except `.sync-dot` 50%); `IBM Plex Sans JP` / `Zen Old Mincho` (brand/hero CTA only) / `IBM Plex Mono`; SVG icons only for interactive elements.
- **i18n (`vi` & `en`)**: Every key in `app/english.py` (`BODY`, `UI`, `EXPORT`) and every style/mood in `src/` must exist and be localized in `app/i18n_vi.py`. Do not overwrite `id`/`ko`/`zh-hans`/`zh-hant` unless updating from upstream.
