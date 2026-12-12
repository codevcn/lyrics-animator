---
name: upstream-sync
description: >-
  Safely synchronize this customized JIZURA Studio fork (studio branch) with new releases
  or commits from upstream https://github.com/852wa/JIZURA without breaking Studio features
  (SQLite Project Manager, Modal AI Forced Alignment, Demo Audio synthesis, App Drawer,
  SVG icons, DESIGN.md compliance, or Vietnamese/English localizations). Use when the user
  asks to update, sync, pull, or merge changes from upstream JIZURA.
---

# Upstream Sync Workflow (`852wa/JIZURA` -> `studio`)

This project runs a customized **JIZURA Studio** branch (`studio` -> `origin`, i.e. `codevcn/lyrics-animator`) diverging from upstream (`upstream` -> `852wa/JIZURA`). A naive `git pull`, `git merge --theirs`, or blind conflict resolution will break Studio APIs, strip UI dialogs/buttons, or overwrite Vietnamese localization and `DESIGN.md` styling.

Always use [sync_upstream.py](./scripts/sync_upstream.py) together with semantic auditing. Read [customization_map.md](./references/customization_map.md) and [conflict_playbook.md](./references/conflict_playbook.md) before resolving any Zone D edits.

## Strict Safety Rules

- **NEVER push, force-push, or delete on `upstream`** (`852wa/JIZURA`). Only push the `studio` branch to `origin` (`lyrics-animator`), and only when explicitly requested by the user or after completing verified sync steps when authorized.
- **ALWAYS commit current uncommitted Studio work on `studio` first** before starting an upstream merge. Never discard dirty changes.
- **NEVER overwrite or delete** `data/jizura.db`, `server/`, `AGENTS.md`, `DESIGN.md`, `deploy_vps.py`, `run-tool.cmd`, favicons/manifest, or `.agents/`.
- **NEVER manually resolve git conflicts in built HTML/sitemap artifacts** (`index.html`, `en/index.html`, `vi/index.html`, etc.). Rebuild all web editions cleanly via `py build.py`.
- **Default sync scope**: Rebuild **Web editions (`py build.py`)** and maintain complete **`vi` + `en`** translations. Leave the other 5 editions (`ja`, `zh-hant`, `zh-hans`, `ko`, `id`) using upstream translations, and leave AE/CEP artifacts (`JIZURA_AE*.jsx`, `JIZURA_CEP*.zip`) unless the user explicitly asks for an After Effects rebuild.

## Execution Steps

### Step 1 — Inspect State & Commit Pending `studio` Work First

Run:

```powershell
py .agents/skills/upstream-sync/scripts/sync_upstream.py status
```

1. Verify you are on the `studio` branch (`main` tracks clean `upstream/main`).
2. If the working tree has uncommitted changes:
   - Inspect `git status` and `git diff`.
   - Ensure ignored paths (`data/`, `temp/`, `dev/www/`, `.jizura-sync-backups/`) are not accidentally staged.
   - Stage and commit your current work on `studio` with a clear commit message **before** fetching/merging upstream.

### Step 2 — Preflight Analysis (Read Before Merging)

Fetch upstream and inspect the delta:

```powershell
py .agents/skills/upstream-sync/scripts/sync_upstream.py preflight
```

*(Pass `--target <tag-or-ref>` if updating to a specific upstream release tag instead of `upstream/main`.)*

Review the preflight output carefully:
- Upstream commit list (`BASE..TARGET`) and `CHANGELOG.md` / `VERSION` changes.
- File classification across **Zone A** (upstream-owned), **Zone B** (generated web & AE builds), **Zone C** (protected Studio files), and **Zone D** (hybrid conflict hotspots).
- **Semantic risk triggers** (e.g., changes to `src/08_planner.js`, `src/09_render.js`, `src/11p_*.js`, `app/english.py`).

### Step 3 — Backup & Controlled 3-Way Merge

Run:

```powershell
py .agents/skills/upstream-sync/scripts/sync_upstream.py merge
```

The script automatically:
- Creates a rollback branch `backup/studio-<timestamp>` and backs up `data/jizura.db` under `.jizura-sync-backups/`.
- Fast-forwards local `main` cleanly to `<target>` (never touching `studio` work).
- Runs `git merge --no-commit --no-ff <target>` into `studio`.
- Clears noisy conflicts in **Zone B** web artifacts (scheduled for rebuild) and unchanged upstream AE/CEP bundles, while leaving **Zone D** conflicts and audit items clearly listed.

*(If anything goes unexpectedly wrong at any point before committing the merge, run `py .agents/skills/upstream-sync/scripts/sync_upstream.py rollback`.)*

### Step 4 — Semantic Resolution & Cross-File Audit

Load [customization_map.md](./references/customization_map.md) and [conflict_playbook.md](./references/conflict_playbook.md), then process **both**:

1. **Every conflicted file** (`<<<<<<<` markers) — weave upstream improvements cleanly into Studio structures without dropping Studio hooks.
2. **Every cleanly-merged Zone D file and flagged Zone A trigger** — check for silent semantic breakage:
   - [app/body.html](../../../app/body.html) & [app/style.css](../../../app/style.css): Preserve `.bar` + `.header-right` + `<!-- @LANG_NAV@ -->` + `#appDrawer` + `#btnProjects` + `#btnAiAlign`/`#btnAiConfig` + `#projectDlg` / `#aiConsentDlg` / `#aiConfigDlg`. Place new top-level utility buttons in `#appDrawer`, replace any Unicode/emoji icons with inline Lucide SVGs, and follow [DESIGN.md](../../../DESIGN.md) (`4px` max radius, stepped dark surfaces, `#F5A50C` amber, `#16F4D4` `:focus-visible`).
   - [src/12_ui.js](../../../src/12_ui.js) & [src/10_audio.js](../../../src/10_audio.js): Preserve `J.ICON`, `initDemoAudio` / `J.createDemoAudio`, SQLite Project Manager & `/api/projects/*` storage + IndexedDB fallback, `runAiAlignment` / `applyAiAlignment`, `J.uiApi`, and the `build.py` injection comment `/* ============================================================\n   JIZURA — editor UI`.
   - [src/08_planner.js](../../../src/08_planner.js) -> AI Sync contract: If upstream changed `timing.lineTimes`, `overrides.cutTime`, or `J.parseLyrics`, verify `applyAiAlignment()` in `src/12_ui.js` and [server/modal_app.py](../../../server/modal_app.py) remain compatible.
   - [build.py](../../../build.py): Preserve `<!-- @LANG_NAV@ -->` replacement and `/favicon-*` + `/site.webmanifest` links in `<head>`.
   - [app/english.py](../../../app/english.py) -> [app/i18n_vi.py](../../../app/i18n_vi.py): Compare `git diff BASE..TARGET -- app/english.py` and mirror all new/updated UI, style, and mood keys into `app/i18n_vi.py` in natural Vietnamese. Keep all existing Studio Vietnamese keys intact. If upstream altered a Japanese phrase in `app/body.html` or `src/12_ui.js`, update that exact Japanese key in `app/i18n_vi.py` so `replace_copy` never misses it.

### Step 5 — Rebuild, Guardrail Verification & Live Browser Test

Run the automated verifier (rebuilds all 7 HTML files, checks syntax across all 7 editions, verifies `vi`/`en` glossary parity, checks Studio DOM/JS/CSS invariants, validates SQLite DB integrity, and runs `dev/test_sqlite_backend.py`):

```powershell
py .agents/skills/upstream-sync/scripts/sync_upstream.py verify
```

If upstream modified `src/11p_*.js`, styles, or renderer core, also run full pack smoke verification:

```powershell
py .agents/skills/upstream-sync/scripts/sync_upstream.py verify --smoke
```

Next, perform live browser verification per [AGENTS.md](../../../AGENTS.md):
1. Start the Studio server (`py server/local_server.py 8765` or run it in background).
2. Open `http://localhost:8765/vi/` and `http://localhost:8765/en/` in a real browser (using the browser subagent or Playwright).
3. Verify zero console/page errors, clean header/drawer layout, Project Manager modal & SQLite sync indicator, Demo Audio playback, AI Sync modal open/close, and new upstream features.

### Step 6 — Finalize Merge Commit (and Push If Requested)

Once `verify` passes and live browser checks are clean, commit the completed merge on `studio`:

```powershell
py .agents/skills/upstream-sync/scripts/sync_upstream.py finalize
```

Only add `--push` (to push `studio` -> `origin` `codevcn/lyrics-animator`) if the user explicitly asked to push or confirms pushing in this session.
