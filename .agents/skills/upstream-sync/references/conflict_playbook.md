# Upstream Conflict Resolution & Semantic Audit Playbook

Use this playbook during **Step 4** whenever resolving Git conflicts or reviewing cleanly-merged Zone D files and flagged Zone A files.

---

## 1. File-by-File Resolution Rules

### `app/body.html`
- **Header refactor**: Upstream keeps `.tag`/`.ver` inside `.bar .brand` and puts utility actions directly inside `<div class="acts">` with `<!-- @LANG_NAV@ -->` injected before `.acts`. Studio purposefully moved `.tag`/`.ver` and all `.acts` buttons into `#appDrawer` to keep `<header class="bar">` single-row alongside `#btnProjects`, `#songTitle`, `#songArtist`, and `#header-right`.
  - If upstream **adds a new header utility button** in `.acts`, move it into the matching `.drawer-group` inside `#appDrawer`, give it `class="drawer-item"` + a clean 24x24 Lucide inline `<svg>` icon (`stroke="currentColor"`), and update `app/english.py` & `app/i18n_vi.py`.
  - If upstream **modifies an existing button/dialog text** (e.g. `#btnSave`, `#btnAE`, `#btnReset`, `#btnTerms`, `#resetDlg`, `#termsDlg`), keep Studio's SVG icon + drawer container while taking upstream's updated title/attribute/text improvement — and mirror any changed Japanese copy into `app/i18n_vi.py`.
  - Never delete `#btnProjects`, `#syncIndicator`, `#btnAppDrawer`, `#appDrawer`, `#btnAiAlign`, `#btnAiConfig`, `#aiConsentDlg`, `#aiConfigDlg`, `#projectDlg`, or `<!-- @LANG_NAV@ -->`.
- **No emoji icons**: If upstream uses a Unicode symbol or emoji inside a `<button>` or `<label>` (outside help prose), convert it to a clean Lucide SVG icon matching `J.ICON`.

### `app/style.css`
- Keep upstream additions for new features/layouts in the main body of the stylesheet.
- Keep all Studio layout overrides:
  - `.bar`, `.brand .mark`, `.brand .tag, .brand .ver { display: none; }`, `.proj`, `.header-right`, `.app-drawer-btn`
  - `.icon-svg` & `.cutinfo` custom scrollbar/chip rules
  - Everything inside `/* ================= Project Manager & Studio UI ================= */` (`.proj-switcher-btn`, `.sync-dot`, `.project-modal`, `.proj-list`, `.app-drawer`, AI controls)
- Audit any new upstream CSS rules against [DESIGN.md](../../../../DESIGN.md): ensure dark palette compatibility, `border-radius <= 4px` (not pills), and `:focus-visible` `2px solid #16F4D4`.

### `src/12_ui.js`
1. **Header Injection Marker**: Line 1-2 MUST remain `/* ============================================================\n   JIZURA — editor UI` so `build.py` finds it.
2. **Icons (`J.ICON`)**: If upstream adds UI controls or line-list/timeline buttons with Unicode glyphs, add crisp SVG entries to `ICON` (and keep `J.ICON = ICON`). Never remove existing `ICON` keys.
3. **Storage & Playback Hooks**:
   - In `autosave()` -> always delegate to `flushSave()`.
   - In `replan()` -> preserve `updateProjHeaderButton()`.
   - In `play()` / `pause()` -> keep `this.audio` / WebAudio playback checks working cleanly alongside Demo Audio (`S.audio.isDemo`).
   - In `resetAll()` -> keep `J.forgetSong(S.projectId)` and `initDemoAudio()` + `updateProjHeaderButton()` + `flushSave()`.
   - In `loadAudioFile()` -> pass `S.projectId` to `J.saveSong(f, S.projectId)` and keep `aiTriggerAfterLoad` chain + `flushSave()` so pressing AI Sync with no audio loaded seamlessly runs `runAiAlignment()` right after file selection!
   - In `bind()` -> keep bindings for `#songTitle`/`#songArtist` -> `updateProjHeaderButton()`, `#btnProjects`, `#btnProjectsDrawer`, `#btnAppDrawer`, `#btnCloseDrawer`, `#drawerBackdrop`, `#projSearchInput`, `#btnNewProject`, `#btnDupProject`, `#btnAiAlign`, `#btnConfirmAiConsent`, `#btnAiConfig`, `#btnSaveAiConfig`, `#btnResetAiConfig`, and closing `#appDrawer` after clicking drawer items.
   - In `boot()` -> call `initDemoAudio()` right after `replan()`, pass `(S.projectId, S.project.audioName)` to `J.loadSong`, and call `initStudioStorage()` at the end.
   - At bottom of IIFE -> keep `J.uiApi` exporting both upstream CEP hooks and Studio/AI hooks (`applyAiAlignment`, `runAiAlignment`, `switchProject`, `createNewProject`, `duplicateCurrentProject`, `openProjectManager`, `flushSave`).

### `src/10_audio.js`
- Accept upstream updates to `J.analyzeAudio`, `J.audioWav`, `J.beatGrid`.
- Preserve `J.hashBuffer`, `J.hashString`, the `(projectId)` server persistence branches in `J.saveSong` / `J.loadSong` / `J.forgetSong`, and `J.createDemoAudio` cleanly at module end.

### `build.py`
- Keep `replace('<!-- @LANG_NAV@ -->', language_nav, 1)` instead of upstream's `<div class="acts">` anchor.
- Keep `<link rel="icon" ...>` and `<link rel="manifest" href="/site.webmanifest">` inside `<head>`.
- Adopt any new upstream meta tags, script steps, or sitemap updates cleanly around those hooks.

### `app/english.py` & `app/i18n_vi.py`
1. Inspect `git diff BASE..TARGET -- app/english.py` to see every Japanese key added, modified, or deleted by upstream.
2. Mirror **all new or updated keys** from upstream `app/english.py` (`BODY`, `UI`, `EXPORT`, `STYLES`, `MOODS`, `TITLE`, `DESCRIPTION`, `SAMPLE`) into `app/i18n_vi.py` in natural Vietnamese consistent with existing wording (`Dự án`, `Bắt nhịp AI` / `AI 同期`, `Cắt cảnh`, `Khớp nhịp`, `Xuất tệp`).
3. Keep all Studio-specific keys in both `app/english.py` and `app/i18n_vi.py` (`プロジェクト一覧・管理`, `SQLite に保存済み`, `AI 同期`, `AI サーバー設定`, `メニュー`, drawer labels, etc.).
4. Check if upstream changed Japanese wording in `app/body.html` or `src/12_ui.js` — if so, replace-keys in `app/english.py` and `app/i18n_vi.py` must match the *exact* new Japanese string!
5. Do **not** manually translate `id`, `ko`, `zh-hans`, `zh-hant`, or `ja` — keep upstream's translations intact and let `py build.py` rebuild all 7 HTML files.

### `tools/check_i18n.py` & `.gitignore`
- Keep `sys.stdout.reconfigure(encoding='utf-8')` in `tools/check_i18n.py`.
- Keep `data/`, `.playwright-mcp/`, `temp/`, `dev/www/`, `.jizura-sync-backups/` in `.gitignore`.

---

## 2. Cross-File Semantic Audits (Even on Clean Merges!)

1. **Planner <-> AI Forced Alignment (`src/08_planner.js` + `src/12_ui.js` + `server/modal_app.py`)**:
   - Verify how `J.plan` reads `P.timing.lineTimes` and `P.overrides[idx].cutTime` (`1`-indexed cut start offsets in seconds relative to line start).
   - Verify `J.parseLyrics` syntax tokens (`/` cut split, `*word*` emphasis, `|note`, `[interlude N]` / `[間奏 N]`, `#` comment) still align with `parse_lyrics_for_alignment()` in `server/modal_app.py` and `applyAiAlignment()` in `src/12_ui.js`.
2. **Backend API Endpoints (`server/local_server.py` + `src/10_audio.js` + `src/12_ui.js`)**:
   - Confirm no endpoint URL mismatch: `/api/status`, `/api/projects`, `/api/projects/<id>`, `/api/projects/<id>/duplicate`, `/api/projects/<id>/audio`, `/api/ai_cache/lookup`, `/api/ai_cache/store`.
3. **Style / Mood Additions (`src/04_styles.js`, `src/08b_omakase.js`, `src/11p_*.js`)**:
   - If upstream adds new style or mood IDs, verify `app/english.py` and `app/i18n_vi.py` define `STYLES[id]` and `MOODS[id]`, and `app/english.js` defines part titles cleanly.
