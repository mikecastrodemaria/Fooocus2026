<div align=center>
<img src="https://github.com/lllyasviel/Fooocus/assets/19834515/483fb86d-c9a2-4c20-997c-46dafc124f25">
</div>

# crispz-sdxl (formerly Fooocus2026)

> Version **`2026.7.0`** · A personal fork of **[lllyasviel/Fooocus](https://github.com/lllyasviel/Fooocus) v2.5.5** with a series of quality-of-life features: a **Save Preset** button, **CivitAI Model Settings** integration (checkpoint triggers, consensus settings, save-as-preset), **LoRA trigger words** from local metadata + CivitAI, **Embeddings panel** with bulk-insert, **Wildcards editor**, **Vary-with-aspect-ratio** override, **Custom Resolution** (any ratio + size, snapped to /64), an **🖼️ Asset Browser** (PhotoSwipe-based standalone gallery for outputs + LoRAs/Checkpoints/Embeddings previews — opt-in, zero impact when disabled), **architecture filtering** (auto-hides Flux/SD3/LLMs from dropdowns — SD/SDXL only), a real **Restart UI** button, and an **🧩 Extra Plugins** tab that runs external upscalers (e.g. **crispz**) installed straight from a GitHub URL, and a **⌨️ Tag Autocomplete** for prompts (Danbooru/e621 tags + your own LoRA triggers, embeddings and wildcards — zero impact when disabled), a **📋 Job Queue** (stack generations with different prompts/settings and run them back-to-back — Generate stays clickable mid-generation, jobs added on the fly start on their own), and an **📊 X/Y/Z Grid** that turns the queue into annotated comparison sheets.

![Fooocus2026 fork — Models tab showing CivitAI / LoRA / Embeddings / Wildcards accordions and Restart UI, with wildcards in the prompt](docs/screenshots/overview.png)

*Above: the Models tab of the Advanced panel, showing the four fork-specific accordions (CivitAI, LoRA, Embeddings, Wildcards) and the Restart UI button. The generated images come from a prompt that uses two wildcards: `__artist-anime__` for the style and `__neg-weight__` in the negative — each expands to a random line from the matching `.txt` at generation time.*

**Original project:** [github.com/lllyasviel/Fooocus](https://github.com/lllyasviel/Fooocus) · **Original Windows package (v2.5.0):** [Fooocus_win64_2-5-0.7z](https://github.com/lllyasviel/Fooocus/releases/download/v2.5.0/Fooocus_win64_2-5-0.7z)

> 💡 **For the complete upstream documentation** (installation, models, troubleshooting, CLI flags, etc.), scroll down to the [**Original Fooocus README**](#-original-fooocus-readme) section further down this page. This top section only documents what's different in this fork.

---

## Why "crispz-sdxl"? (formerly Fooocus2026)

**crispz-sdxl is Fooocus2026 under a new name.** It is the same repository, with the same history, stars, forks, issues and releases.

- **Why the change:** the project started as a personal fork of Fooocus 2.5.5 and is becoming the SDXL member of the [crispz](https://github.com/mikecastrodemaria/crispz) family, next to crispz-klein, crispz-flux3 and crispz-qwen-edit. The new name says both things: **crispz** for the family and its shared CLI protocol, **SDXL** for the engine.
- **Why a rename and not a new repository:** Fooocus2026 has a community and a history, and both stay here. Old GitHub links and existing clones are redirected to the new address.
- **What stays the same:** the Fooocus interface and engine, the GPL-3.0 license, and the credit to [lllyasviel/Fooocus](https://github.com/lllyasviel/Fooocus), which this project is still a fork of.
- **Where you will still see the old name:** `fooocus2026` remains the engine identifier in the CLI protocol, and the name appears in some scripts, in the published Docker image and in older documentation.

**Already have a clone?** It keeps working. To point it at the new address (if this repository is your `origin`):

```bash
git remote set-url origin https://github.com/mikecastrodemaria/crispz-sdxl.git
```

---

## ✨ What's new in this fork

### 1. 💾 Save Preset button
**Where:** `Advanced` tab → `Developer` sub-tab → *Developer Debug Tools* (below the Metadata Scheme control).

**What it does:** Saves your current Advanced-tab settings (sampler, steps, CFG, refiner, styles, etc.) as a reusable preset `.json` file in the `presets/` folder — without having to hand-edit JSON.

**How to use:**
1. Tune your settings in the Advanced tab as usual.
2. Open `Advanced → Developer → Developer Debug Tools`.
3. Type a name in the preset field:
   - A **new name** → creates `presets/<name>.json`.
   - An **existing preset name** → overwrites that preset.
4. Click **Save Preset**. The preset appears in the normal preset dropdown on next launch.

---

### 2. 🏷️ LoRA trigger words (local metadata + CivitAI, merged)
**Where:** below each LoRA slot in the Advanced tab.

**What it does:** Auto-detects trigger words for the selected LoRA from **two sources** and merges them in a small read-only field. One click injects them into your positive prompt — most LoRAs only activate their training when these tokens are present in the prompt.

**Two sources, combined for coverage:**
1. **Local safetensors metadata** — reads the `__metadata__` header directly from the `.safetensors` file. Pulls `modelspec.trigger_phrase`, the top-N most-frequent tags from `ss_tag_frequency`, and `ss_output_name` as fallback. **Instant, offline**, works for LoRAs never uploaded to CivitAI.
2. **CivitAI `trainedWords`** — hash-based lookup of the LoRA on CivitAI (cached per file).

Local triggers appear first (ground truth from training); any CivitAI-only extras are appended, deduped.

**How to use:**
1. Pick a LoRA in any of the 5 slots.
2. Triggers auto-fetch and appear under the row. Local read happens instantly; CivitAI lookup runs in the background on first fetch (cached from then on).
3. Click **📋 Copy to prompt** next to that slot — triggers are appended to the main prompt, de-duplicated against what's already there.
4. Or click **📋 Copy ALL active LoRA triggers to prompt** below the rows to pull triggers from every *enabled* LoRA at once.

CivitAI responses are cached in `civitai_cache/<lora_name>.lora.civitai.json` (git-ignored). LoRAs not found on CivitAI are also cached. Local metadata is read fresh each time (it's a sub-millisecond file read).

---

### 3. 🧩 Textual Inversion / Embeddings panel
**Where:** Advanced tab, right below the LoRA section.

**What it does:** Gives embeddings a proper UI instead of the hidden `(embedding:filename:weight)` syntax that most users never discover. **5 slots** (matching LoRA), each with a dropdown of available embeddings from `models/embeddings/`, a weight slider, and two buttons to inject the activation token into either the positive or negative prompt (embeddings are often negative-prompt tools — `BadHands`, `FastNegativeV2`, `unaestheticXL`, etc.).

**How to use:**
1. Select an embedding in any slot. Its activation token appears in the read-only field below the row (auto-detected — the filename stem, plus any extra tokens from safetensors metadata or CivitAI).
2. Set a weight (default 1.0).
3. Click **📋 Prompt** or **📋 Negative**. What gets inserted:
   - The token `(embedding:<name>:<weight>)`.
   - The **canonical keyword** (the filename stem, with any Windows-duplicate ` (N)` suffix stripped — so `lazyneg (1).safetensors` produces `lazyneg`).
   - Any **extra CivitAI / metadata trigger words** that differ from the canonical keyword.
   - Everything deduped against what's already in the textbox.
4. Or fill multiple slots and use **📋 Insert ALL active embeddings to prompt / negative** to inject all *included* slots at once.

The **Include** checkbox per slot only filters the Insert-ALL bulk button — embeddings activate purely from their token being in the text, not from any enable flag. The per-slot buttons always work regardless of the checkbox.

> 🩹 *(custom-7) Fix:* embeddings whose filename ends with the Windows-duplicate marker ` (1)` / ` (2)` / … no longer produce a duplicate trigger word. The canonical name (without the suffix) is appended once; the suffixed variant returned by CivitAI / local metadata is recognised as the same token and dropped.

Uses the same local-metadata + CivitAI merged-triggers pipeline as the LoRA feature (`fetch_model_triggers_combined(kind='embedding')`). Cache: `civitai_cache/<name>.embedding.civitai.json`.

---

### 4. 🎲 Wildcards editor
**Where:** Advanced tab, below the Embeddings section (collapsible accordion).

**What it does:** Gives Fooocus's built-in wildcards a full UI with an inline editor. Browse every `.txt` in your wildcards folder, edit the entries directly, save changes, create new wildcard files — all without leaving Fooocus.

**How to use:**
1. Open Advanced → 🎲 Wildcards.
2. Pick a file from the dropdown (lists every `.txt` in your wildcards folder, e.g., `animal`, `artist-anime`, `adj-general`).
3. The contents load into a scrollable editable text area (one entry per line).
4. **Edit** entries directly in the text area, then click **💾 Save** to overwrite the file.
5. To create a new wildcard: type a name in the new-name field, put the lines you want in the editor, click **➕ Create new** — a new `.txt` is written to the wildcards folder and the dropdown refreshes.
6. Click **📋 Insert __token__ to prompt** — the corresponding `__<filename>__` token is appended to the positive prompt, de-duplicated.
7. Generate — Fooocus expands each occurrence of the token to a random line from the file at generation time.

Filenames are sanitised (letters/digits/underscore/dash only). Create rejects collisions.

---

### 5. 🎨 CivitAI Model Settings integration
**Where:** Advanced tab → CivitAI accordion (collapsible, next to Refiner).

**What it does:** Queries [CivitAI](https://civitai.com/) for the currently selected checkpoint, aggregates the generation settings used in the **top-rated community images** for that model, and shows a consensus view (most-used **sampler**, **CFG scale**, **steps**, **clip skip**). Also surfaces the checkpoint's **trigger words** (`trainedWords` — e.g. `score_9, score_8_up, …` for Pony models) and lets you save the whole consensus as a reusable preset.

**How to use:**
1. **One-time setup:** paste your CivitAI API key into the field in the CivitAI panel — it is saved to `config.txt` for future sessions. Get a key at [civitai.com/user/account](https://civitai.com/user/account) (API Keys section).
2. Select any checkpoint in the model dropdown.
3. Expand the CivitAI accordion and click **🔍 Fetch CivitAI Settings**. First fetch for a new file runs a hash → CivitAI lookup; subsequent fetches are instant from the local cache (`civitai_cache/<name>.civitai.json`).
4. The panel displays:
   - **Triggers block** (if CivitAI lists any) — the checkpoint's `trainedWords`.
   - **Consensus settings table** — sampler (CivitAI name + Fooocus-mapped name), CFG scale (median + range), steps (median + range), clip skip, and the top resolution.
5. Click **✅ Apply These Settings** to inject sampler/CFG/steps/clip-skip into the Advanced tab.
6. Click **📋 Copy checkpoint triggers to prompt** (appears only when triggers exist) to append them, deduped.
7. Click **💾 Save CivitAI consensus as preset** to write a new preset `.json` combining:
   - the CivitAI consensus sampler/scheduler/CFG/steps/clip-skip,
   - the current base model, prompts, styles, aspect ratio, LoRAs, and embeddings.
   - Default preset name auto-suggested as `civitai_<ModelName>`; editable.

**Why it's useful:** every SDXL checkpoint has its own "sweet spot" parameters, and the uploader's page rarely lists them clearly. This reads them directly from what actually worked for the highest-rated outputs on CivitAI — and composes with your LoRA/embedding setup to produce a ready-to-reuse preset in one click.

**Cache location (configurable):** CivitAI responses are cached at `./civitai_cache/` by default. You can move the cache anywhere by setting **`path_civitai_cache`** in `config.txt` — useful when you have hundreds of models and want the cache on a faster/larger drive:
```json
{
  "path_civitai_cache": "D:/Caches/civitai"
}
```

**Search & download (custom-22):** the same accordion has a **🔎 Search & download from CivitAI** section. Type a name, pick the type (LoRA, Checkpoint, TextualInversion) and the base model to list first (SDXL 1.0 by default, Pony, Illustrious, NoobAI, SD 1.5), hit **Search**: every *version* is listed, with its base model, size, author, trigger words and a preview (NSFW excluded unless ticked; a video example — the Wan/LTX LoRAs — shows its first frame). Only architectures Fooocus can load are requested from CivitAI (SD 1.4/1.5 incl. LCM/Hyper, SDXL 0.9/1.0 incl. Lightning/Turbo/Hyper/Distilled, Pony, Illustrious, NoobAI — not Pony V7, which is AuraFlow), so a page of results is not filled with Flux; tick **Show other architectures** to list everything, the rest flagged ⛔ (the fork hides them from its lists). ⚠ marks SD 1.x (refiner / SD 1.5 LoRA only). **Save into** proposes where to file it inside the first folder of that type (`path_loras`, `path_checkpoints`, `path_embeddings`): an *existing* base folder matched loosely on the result's base model (`_SDXL_1_0`, `SDXL`, `_Pony`, `_Illustrous`, `_SD_1.5`…), then an existing category folder from its CivitAI tags (`style`, `actor`, `helper`, `accelerator`, `slider`…), or `.nsfw` / `.nsfw_style` for an NSFW model; `Other` (else the root) when no folder fits the base. Pick another folder or type a new one (created, always inside the models folder); no category folder is ever created on its own. **Download** streams the file there — skipping it when a file with that name is already filed anywhere in the tree — checks it against the SHA256 published by CivitAI (a mismatch deletes it), never overwrites an existing file, then refreshes the model and LoRA lists so it is selectable right away. Files restricted to logged-in users need the API key saved above.

---

### 6. 📐 Use Aspect Ratio for Vary
**Where:** Advanced tab → Aspect Ratios accordion (below the aspect-ratio grid).

**What it does:** Forces Vary (Subtle) and Vary (Strong) outputs to use the selected Aspect Ratios dimensions instead of the input image's native shape. The input image is centre-cropped and resized to fit (not stretched). Upstream Fooocus always uses the input image's aspect for Vary/Upscale — this checkbox is the toggle for when you want to re-frame.

**How to use:**
1. Enable **☑ Advanced** mode.
2. Expand the **Aspect Ratios** accordion.
3. Pick the output aspect you want (e.g., `1152×896`).
4. Tick **Use selected Aspect Ratio for Vary (crop input to fit)**.
5. Load a source image into the Vary tab, pick Vary (Subtle) or Vary (Strong), Generate.

Unchecked → original upstream behaviour (preserves input's native aspect). Does **not** affect Upscale (which keeps its fixed 1.5x / 2x factor).

---

### 7. 📏 Aspect Ratios dropdown + Custom Resolution
**Where:** Advanced tab → Aspect Ratios accordion.

**What changed (UI):** the Aspect Ratios picker is now a **dropdown list** (instead of the upstream radio grid), with **`Custom`** as the first entry. Picking any preset works exactly like before; picking `Custom` reveals the resolution panel below.

**What Custom does:** Pick **any** aspect ratio + size on the fly without editing `config.txt` or restarting. Result is always snapped to multiples of 64 (the SDXL hard requirement). Useful for one-off ratios that aren't worth permanently adding to the dropdown — 16:9 banners, 4:5 IG portraits, 21:9 cinema, A4-ratio prints, etc.

**How to use:**
1. Expand the **Aspect Ratios** accordion.
2. Open the dropdown and pick **`Custom`** — the resolution panel unfolds below.
3. Either type a ratio in the **Ratio W** / **Ratio H** fields, or click one of the **quick chips** (3-column × 2-row grid):

   | | | |
   |---|---|---|
   | `1:1` | `3:2` | `4:3` |
   | `16:9` | `21:9` | `√2 (A4)` |

   Click **🔄 Swap** to flip W ↔ H (landscape ↔ portrait).
4. Pick a **Mode** — controls what the size slider means:
   - **Max edge** (default) — the longer side equals the slider value.
   - **~1 MP target** — total pixels stay near `size²` regardless of ratio (matches SDXL's training sweet-spot).
   - **Min edge** — the shorter side equals the slider value.
5. Adjust the **Size** slider (512–2048, step 64).
6. Read the live result line: `→ 1344 × 768 · 1.03 MP · 7:4`. A warning appears (non-blocking) if the result drops below 0.25 MP or exceeds 2 MP.
7. **Generate** — Vary, Upscale, Inpaint and the standard text-to-image path all pick up the override transparently.

**💾 Save as preset entry** — one-click button that appends the computed `W*H` to `available_aspect_ratios` in `config.txt`. After the next restart the resolution shows up directly in the Aspect Ratios dropdown, so you don't have to re-dial it every session.

**Preset round-trip:** `save_preset_to_file` writes a `custom_resolution: {enabled, ratio_w, ratio_h, mode, size}` block into preset JSONs. Old presets without the block default to OFF (full back-compat). The block is invisible to vanilla Fooocus, so cross-loading a Fooocus2026 preset on upstream Fooocus is safe.

**Compose with custom-6:** select **`Custom`** in the Aspect Ratios dropdown AND tick **Use Aspect Ratio for Vary** to force Vary outputs to your custom W × H — handy for re-framing source images to arbitrary print/social formats.

---

### 8. 🖼️ Asset Browser (autonomous gallery)
**Where:** Advanced tab → **🖼️ Asset Browser** accordion (master toggle is **ON by default** — set `asset_browser.enabled=false` in `config.txt` to opt out). When enabled, a **🖼️ Asset Browser** link appears next to **📚 History Log** in the prompt area; clicking it opens the gallery in a new browser tab.

**What it does:** A standalone HTML/JSON gallery served from `outputs/index.html` — built on **PhotoSwipe v5** + **Dynamic Caption plugin** + **Deep Zoom plugin** (all MIT, vanilla JS, no React/Vue, ~50 KB gzip total). Browses **outputs** and **model previews** (LoRAs / Checkpoints / Embeddings) in the same UI, with click-to-zoom lightbox + per-type metadata sidebar + clipboard copy buttons.

**Why it exists separately:** Designed as an **autonomous module** — Fooocus only knows it exists via 2 link buttons in the UI. The SPA is plain `outputs/index.html` reading JSON manifests, so it works even if Fooocus is not running. **Master toggle in `config.txt` (ON by default)** still keeps zero overhead on Fooocus when set to `false` (<1µs hook check). User-facing accordion in Advanced lets you enable + tune sub-features.

**4 tabs:**
- **📅 Outputs** — left timeline (one entry per generation day, "today" highlighted), grid of thumbnails for the selected day. Click → PhotoSwipe lightbox with metadata sidebar (prompt, negative, sampler, CFG, steps, seed, resolution, model, LoRAs…) + 📋 Copy Prompt / Copy Negative / Copy All Params (JSON) buttons.
- **🎨 LoRAs** — left subfolder facets, grid of preview images (auto-discovered sidecar `<model>.preview.png` etc., or hash-derived placeholder gradient if missing). Lightbox shows triggers + size + 📋 Copy triggers / 🔗 Open on CivitAI link.
- **📦 Models (Checkpoints)** — same UX + base model + CivitAI consensus settings (sampler / CFG / steps / clip skip) read from the cache populated by the existing **🎨 CivitAI Model Settings** panel. Lightbox has 📋 Copy consensus (JSON) for re-pasting elsewhere.
- **🧩 Embeddings** — same UX + auto-detected `(embedding:name:1.0)` token + negative-prompt heuristic flag. Lightbox has 📋 Copy embedding token / Copy trigger only.

**How to enable:**
1. **Advanced → 🖼️ Asset Browser** → tick **Enable Asset Browser** → click **💾 Save settings**.
2. Restart Fooocus (Restart UI button works fine).
3. Click **🔄 Reindex everything now** to backfill thumbnails + manifests for your existing outputs and your installed models. Console shows progress.
4. Click the new **🖼️ Asset Browser** link in the prompt area → opens in a new tab.

**UI sub-toggles** (all default ON when master is enabled, exposed in the Advanced accordion):
- *Generate thumbnails on save* — JPEG centre-crop, ~10 ms/image, makes the grid load instantly even with thousands of images.
- *Generate deep-zoom tiles for big images* — `auto` (>4 MP by default), `always`, `never`. Currently a no-op in v1 (the Deep Zoom plugin falls back to PhotoSwipe's native pinch/scroll zoom on the full image — fine for everything except gigapixel scans).
- *Index models on startup* — daemon thread, ~2-5 s for hundreds of LoRAs (uses cache, never makes fresh CivitAI API calls in bulk).
- *🌫 Blur thumbnails by default (NSFW privacy)* — when ON, all thumbnails are CSS-blurred with hover/click reveal. The Browser header has a per-browser override toggle (sticky in localStorage).

**Browser-side features (no Fooocus involvement):**
- **Hide / show days + subfolders** — hover over any item in the sidebar (a day in 📅 Outputs, a subfolder in 🎨 LoRAs / 📦 Models / 🧩 Embeddings) → small `🚫 hide` button appears → click to remove from the list. Header shows `👁️ Hidden N` badge with the count; clicking the badge toggles "show hidden" mode where they reappear greyed with `↩ unhide`. Persisted per-browser via localStorage. Useful to hide a Flux experiments subfolder, an NSFW day, or duplicate organisational folders.
- **🌐 Fetch from CivitAI** button — appears in the lightbox caption when a model has no sidecar preview (placeholder). One click downloads the top-rated CivitAI image for that model (a video example is saved as its first frame, rendered by the CivitAI CDN) and saves it as `<stem>.preview.png` next to the model file (A1111/ComfyUI sidecar convention — visible in those tools too). Manifest is rebuilt automatically; the page reloads to show the new preview. Refuses to overwrite an existing sidecar (data-loss avoidance — user must delete first).
- **Async reindex with live progress** — clicking 🔄 Reindex everything now spawns a daemon thread; the button returns immediately with `Reindex started in background`, then the status line updates every 2 s with the current phase (`🔄 Outputs: [42/135] · current: 2024-06-08 · 8124 image(s) processed so far`, then `Now scanning models…`, then `✓ Reindex complete: 135 day(s), 24831 image(s). · models: 5234 LoRAs, 153 ckpts, 603 embeds`). No more browser HTTP timeouts on large collections.
- **Console silenced** — Pillow's DecompressionBombWarning (triggered by Fooocus's own Upscale 2x outputs >89 MP) and the Windows asyncio Win10054 connection-reset noise are both filtered out at startup. Real errors still bubble up.

**Advanced tunables (`config.txt` only — not exposed in the UI to avoid clutter):**

```json
{
  "asset_browser": {
    "thumbnail_size": 256,         // 64..1024 px square. Try 128 to ~quarter disk usage + speed up grid load.
    "thumbnail_quality": 85,       // 40..100 JPEG quality. 70 ~halves file size at minor visual cost.
    "dzi_threshold_mp": 4.0,       // 0.5..64.0 MP — when generate_dzi_tiles='auto' kicks in (DZI gen still deferred in v1).
    "placeholder_label_max": 24    // 8..64 chars before truncating the filename overlay on placeholder previews.
  }
}
```

Each value is clamped on save — bad values in `config.txt` fall back to the default rather than crashing.

**Browser navigation** — URL hash for tab state: `outputs/index.html#loras` / `#checkpoints` / `#embeddings` are all bookmarkable.

**Generated artifacts** — everything the Asset Browser writes lives under your `path_outputs` (configurable in `config.txt`):
- `outputs/index.html` + `outputs/_assets/` — the SPA + bundled PhotoSwipe.
- `outputs/_index/{days,loras,checkpoints,embeddings}.json` — the manifests the SPA reads.
- `outputs/_previews/<kind>/<hash>.jpg` — model preview thumbnails (sidecars + placeholders).
- `outputs/<DATE>/<image>_thumb.jpg` — output thumbnails next to each image.

All are gitignored under `outputs/` and can be wiped at any time — the next Reindex rebuilds them.

**Future v2 (not in this release):** open the SPA as an **iframe modal inside Fooocus** when the user clicks a LoRA/Checkpoint dropdown — picks a model visually instead of by filename. Already feasible without changes to the SPA itself (just a JS bridge in Fooocus).

---

### 9. 🔄 Restart UI button
**Where:** bottom of the Advanced tab, next to **Refresh All Files**.

**What it does:** Exits the Python process with code `42`. The included `.bat` launchers detect that exit code and relaunch automatically — a real restart (re-reads `config.txt`, re-imports modules, re-loads the model). Takes ~30 s on an RTX 5090; refresh the browser tab once the Gradio server is back.

**Setup for your launcher:** wrap your launch command in a `:fooocus_start` loop that checks `%ERRORLEVEL% EQU 42`:

```bat
:fooocus_start
.\python_embeded\Scripts\python.exe -s Fooocus\entry_with_update.py
if %ERRORLEVEL% EQU 42 goto fooocus_start
pause
```

Without this loop, the restart button still works — it just becomes a clean exit instead of a restart.

---

### 10. 🧬 Architecture filtering (SD/SDXL only)
**Where:** Automatic — no UI toggle needed.

**What it does:** Reads safetensors headers at startup (~1 ms per file, no weight loading) and hides incompatible models from **all three dropdowns** (checkpoints, LoRAs, embeddings). Only SD 1.x and SDXL models appear. Flux, SD3, SVD, LLMs, and any other architecture are silently hidden. Console shows a one-line summary: `[arch-filter] Kept 42, hidden 3 incompatible checkpoint(s): flux-dev.safetensors, sd3-medium.safetensors, ...`.

**Detection strategies:**
- **Checkpoints:** positive-match on `model.diffusion_model.input_blocks.*` (SD/SDXL signature). Everything else is hidden.
- **LoRAs:** blacklist approach — only blocks Flux LoRAs (`lora_transformer_double*`), SD3 LoRAs (`lora_transformer_joint*`), and full models accidentally placed in the LoRA folder. Keeps kohya, diffusers, LyCORIS, LoHa, LoKr, Pony, and everything else.
- **Embeddings:** files under 10 MB are always kept (covers all real embeddings). Larger files are checked for full-model signatures and hidden if found.

**Cache:** results are stored in `model_arch_cache.json` (gitignored) keyed by filename + mtime. Delete the file to force a full rescan.

---

### 11. 🖼️ Asset Browser shortcut icons
**Where:** Next to **Base Model**, **Refiner**, **LoRA**, and **Textual Inversion** labels in the Advanced tab.

**What it does:** Small clickable icons that open the corresponding Asset Browser tab in a new browser tab — `#checkpoints` for Base Model / Refiner, `#loras` for LoRA, `#embeddings` for Textual Inversion. Saves you from hunting for the Asset Browser link when you're already looking at the model selector.

**Requires:** Asset Browser enabled in `config.txt`.

---

### 12. 🧩 Extra Plugins (external upscalers via GitHub)
**Where:** **Advanced** panel → tick **🧩 Extra Plugins** (same enable-in-Advanced pattern as the Asset Browser). A new **Extra** panel appears with a tab per installed plugin plus a **Manager** tab.

**What it does:** lets you install and run external image tools that ship a `fooocus_extra.json` manifest, the way ComfyUI loads custom nodes. The first plugin is **[crispz](https://github.com/mikecastrodemaria/crispz)** (ESRGAN upscale + Z-Image Turbo detail pass).

**How it works:**
- **Manager tab:** paste a GitHub URL → the plugin is `git clone`d into `extra_plugins/installed/<name>/`, gets its **own isolated venv** (full-auto), and is registered from its manifest. A **⚠ Restart UI** button reloads Fooocus so the plugin's tab shows up.
- **Process isolation:** the plugin runs as a **separate process via its CLI**, never imported into Fooocus. This is what lets crispz use its own `torch 2.x / CUDA 12.8 + diffusers` stack without touching Fooocus's pinned environment. Two install strategies: `fresh_venv` (installs torch from scratch) or `reuse_python` (inherits an existing interpreter's torch via `--system-site-packages` — fast).
- **VRAM coordination:** before each call the host SDXL model is unloaded (`model_management.unload_all_models()`), giving the plugin the whole card; Fooocus reloads its model on the next generation.
- **Plugin tab:** images on the left (input + result), settings on the right (built dynamically from the manifest). A **⬇ Get a generated image** button pulls your selected gallery image (or the latest output) straight into the plugin input. The ESRGAN folder, chosen model and settings are **remembered** between launches; the **🧩 Extra Plugins** toggle stays on after reboot.

- **Update a plugin (custom-20):** Manager tab → *Updates* → **🔍 Check** lists the new commits of the plugin repo, **⬆ Update** fast-forwards to them — never over a file you modified inside the plugin (same guard as the boot update). Dependencies are reinstalled only when their `requirements` file changed (the torch step is never replayed); tick the box to force it. The install strategy is remembered and replayed. The Manager shows the installed commit of each plugin.
- **Server mode (custom-20):** when the manifest declares a `server` block (crispz and the whole crispz family ship `app.py --serve`), the plugin tab offers **Server mode** (on by default). The server starts on the first run and keeps the model loaded — no model reload per call (66 s cold vs 46 s warm measured in 2K on an RTX 5090). As soon as Fooocus starts a generation, every warm server receives `POST /unload`: the process stays, the VRAM goes back to SDXL. If the server cannot start (fastapi missing, port taken), the status says so with the end of its log and the run falls back to the CLI. **Stop server** per plugin; servers stop with Fooocus, on Restart UI and before a plugin update. A server you started by hand on the same port is reused, never killed. Log: `extra_plugins/outputs/<id>/<id>_server.log`.

- **Several actions per plugin (custom-24):** a manifest may declare an `actions` block; the plugin tab then shows one sub-tab per action, each with its own parameters, CLI flags and extra image inputs. First use: install **crispz-studio** as a plugin (`https://github.com/mikecastrodemaria/crispz-studio`) to get a **Face swap** action next to *Upscale* — the exact face from a *Source face* image, pasted with an occlusion mask (a hand, food or a mic in front of the mouth is kept), face-region mask, colour match and CodeFormer restore. It complements Fooocus's own FaceSwap (IP-Adapter face), which injects an approximate identity during diffusion and cannot edit an existing image. Needs insightface + onnxruntime-gpu in the plugin venv and `faceswap/inswapper_128.onnx`.

- **Interrupted torch install detected (custom-30):** the torch step is the longest of an install (a 3 GB cu128 wheel). If Fooocus is closed, restarted or killed in the middle of it, the venv keeps a `torch/` folder without its `torch-*.dist-info`: pip does not list it and `import torch` dies on `WinError 127` (`cudnn_cnn64_9.dll`). Before each run, the plugin tab now checks the venv and, in that state, prints the cause and the manifest's own torch command to paste in a terminal (or *Manager → Install with Force*). A failed run whose output shows a torch DLL error gets the same hint, which also covers a second CUDA/cuDNN copy shadowing `torch\lib`. *Update* never replays the torch step by design, so this message is the way out.

**Files:** the whole feature lives in a self-contained `extra_plugins/` package; `webui.py` only adds the checkbox + panel + toggle, and one call to release plugin VRAM when a generation starts. See [`extra_plugins/INTEGRATION.md`](extra_plugins/INTEGRATION.md) to port it.

---

### 13. 🧭 Layout / Omost (prompt builder via local LLM)
**Where:** Advanced tab → **🧭 Layout / Omost** accordion, just below **🎲 Wildcards** (master toggle `omost.enabled`, **ON by default** — set it to `false` in `config.txt` to hide the panel).

**What it does:** Turns a short idea into a structured scene layout using an [Omost](https://github.com/lllyasviel/Omost) LLM (the Canvas DSL), then flattens that layout into a rich, deduplicated SDXL prompt you can inject into the main prompt box. This version is **prompt generation only** — no regional attention conditioning (kept for a future V2). The raw layout JSON is shown and stored so a later V2 can reuse it.

**Requires:** A local [Ollama](https://ollama.com) server exposing an OpenAI-compatible endpoint, with an Omost model loaded. The default expects a model named `omost-llama3` (a Modelfile wrapping the `omost-llama-3-8b` GGUF, Q8) at `http://127.0.0.1:11434/v1/chat/completions`. No new pip dependency — the call uses the bundled `requests`.

**Setting up the Omost model in Ollama (one time):**
1. Install [Ollama](https://ollama.com) and make sure it is running — `ollama list` should respond. It serves on `http://127.0.0.1:11434` by default.
2. Pull a Q8 GGUF of the Omost model (lllyasviel does not ship a GGUF, so use a community conversion, ~8.5 GB):
   ```
   ollama pull hf.co/zhaijunxiao/omost-llama-3-8b-Q8_0-GGUF:Q8_0
   ```
3. Register it under the name Fooocus expects (`omost-llama3`), with a larger context so long layouts are not truncated. Create a file named `Modelfile`:
   ```
   FROM hf.co/zhaijunxiao/omost-llama-3-8b-Q8_0-GGUF:Q8_0
   PARAMETER num_ctx 8192
   PARAMETER temperature 0.6
   ```
   then build it:
   ```
   ollama create omost-llama3 -f Modelfile
   ```
   Quick alternative without context tuning: `ollama cp hf.co/zhaijunxiao/omost-llama-3-8b-Q8_0-GGUF:Q8_0 omost-llama3`.
4. `ollama list` should now show `omost-llama3`. You can `ollama rm` the `hf.co/...` source afterwards — the weights are content-addressed shared blobs, so the alias keeps working and nothing is re-downloaded.

If you use a different model name or endpoint, set `omost.model` / `omost.endpoint` in `config.txt` to match.

**How to use:**
1. Nothing to switch on — `omost.enabled` defaults to `true`, so the panel is there after a normal launch. (Optionally tune `omost.endpoint` / `omost.model` / `omost.timeout` in `config.txt`, or set `omost.enabled` to `false` to hide it, then Restart UI.)
2. Open **Advanced → 🧭 Layout / Omost**.
3. Type a short idea in **💡 Idea**, e.g. `amira sato-chan in a neon tokyo alley at night`.
4. Click **🧭 Generate layout**. Two read-only fields fill in: the raw **layout JSON** and the proposed **flattened prompt**.
5. Click **➕ Inject into prompt** — the flattened prompt is appended to the positive prompt, deduplicated against what's already there (same helper as the LoRA trigger buttons, never overwrites).
6. Generate as usual — a standard SDXL run picks up the enriched prompt transparently.

**Zero impact when off:** with `omost.enabled=false` the accordion is never created — no import, no thread, no network call. If Ollama is unreachable or the model is missing, a readable error appears in the layout box and the UI stays alive.

**Licensing:** `modules/omost_lib/canvas.py` is vendored verbatim from [lllyasviel/Omost](https://github.com/lllyasviel/Omost) (Apache-2.0, see `modules/omost_lib/NOTICE`). The LLM-returned code runs in Omost's own `Canvas` namespace, exactly as upstream — no custom parser.

---

### 14. ⌨️ Tag Autocomplete (booru tags + local assets)
**Where:** the positive & negative prompt textareas (master toggle `tag_autocomplete.enabled`, **ON by default** — set it to `false` in `config.txt` to opt out).

**What it does:** as you type, a dropdown suggests Danbooru/e621 tags sorted by popularity, aliases included (`1girls` suggests `1girl`), merged with **your own library**: LoRA trigger words (from `civitai_cache`, badge `[lora-name]`), embeddings (inserted as `(embedding:name:1.0)`) and wildcards (type `__`). Arrow keys to navigate, **Tab/Enter** to insert, **Esc** to close. Formatted post counts (`4.4M`) and colour-coded entries:

| Colour | Meaning |
|---|---|
| blue | general tag (danbooru cat. 0) |
| red | artist |
| purple | copyright / series |
| green | character |
| orange | meta (danbooru) / species (e621) |
| gold | LoRA trigger word or embedding-related entry from your civitai cache |
| teal | your embeddings — inserted as `(embedding:name:1.0)` |
| mauve | your wildcards — inserted as `__name__` |

Local entries also carry a text badge (`[lora-name]`, `[embedding]`, `[wildcard]`) so the colour is never the only cue. Aliases show as `alias → canonical_tag`.

**First launch:** downloads `danbooru.csv` + `e621.csv` (~6 MB total, once) into `tags/` — delete a CSV to force a refresh. Any extra `.csv` you drop into `tags/` (full format or just one word per line) is picked up at boot as an additional source. `tags/local_assets.json` is rebuilt at every boot (<100 ms scan, no thread).

**Insertion behaviour:** underscores become spaces (`long_hair` → `long hair`, better for SDXL/Juggernaut) and parentheses are escaped `\( \)` so attention weights are never corrupted. Set `tag_autocomplete.replace_underscores` to `false` for Pony-style raw tags. LoRA triggers are always inserted verbatim (`score_9` stays `score_9`). Native browser spellcheck/writing-suggestions are disabled on the prompt fields to keep the dropdown clean.

**Zero impact when off:** nothing is downloaded, nothing is injected, the module is never imported.

---

### 15. 📋 Job Queue (batch generations, run overnight)
**Where:** a **+ Queue** button under Generate + a **📋 Job Queue** checkbox next to Input Image / Enhance / Advanced that unfolds the queue panel inline (master toggle `job_queue.enabled`, **ON by default** — set it to `false` to opt out).

**What it does:** each click on **+ Queue** freezes a full snapshot of the current settings (prompt, negative, model, LoRAs, resolved seed, resolution, everything) and stacks it. The queue panel lists pending jobs with a readable label (`prompt | model | perf | seed | count`); select one to **Up / Down / Remove**, or **Clear** all. **▶ Run queue** chains the jobs one by one in the same progress window as Generate. Stack 15 variations, go to bed.

**Fire-and-forget (custom-17):** **Generate stays clickable while a generation is running** — each click stacks one more job, which starts automatically as soon as the previous one finishes. Tweak the prompt, hit Generate again, repeat; you never wait for the GPU to be free before queuing the next idea. Under the hood Generate and Run queue share a single execution path: the queue is drained by a live runner that idles instead of exiting, so jobs added mid-flight are picked up on their own. Execution stays strictly sequential (one worker thread, one GPU) — what custom-17 removes is the *queuing* lock, not the serialisation.

**Stop, Pause, Skip:** **⏸ Pause** lets the current job finish, then suspends the queue. **Stop** interrupts the current job and pauses the queue; the interrupted job **stays at the head of the queue** (marked `▶` while it runs) and restarts in full on the next Run queue (custom-21 — before, it was dropped). Skip skips the current image and the series continues. Nothing is ever lost.

**Survives a restart (custom-21):** the queue is written to `cache/job_queue/queue.json` on every change and after every job, input images included (stored once in `cache/job_queue/assets/`, deduplicated by content). At the next launch it is restored **waiting** — nothing starts on its own, Run queue resumes it — and so are unfinished X/Y/Z grids with the cells already rendered. If Fooocus changed between two sessions and a snapshot no longer matches the UI controls, that job is set aside in `queue.json.rejected-<date>` with the reason instead of being replayed with shifted settings. Turn it off with `job_queue.persist: false`.

**Notes:** the `job_queue.max_jobs` guard (50 by default) also applies to the restored queue. The runner goes back to sleep after 60 s with an empty queue; the next Generate wakes it.

**Zero impact when off:** no button, no panel, no import.

---

### 16. 📊 X/Y/Z Grid (comparison sheets)
**Where:** inside the **📋 Job Queue** panel, "X/Y/Z Grid" accordion (needs `job_queue.enabled`, ON by default).

**What it does:** pick 1 to 3 axes among CFG, Steps, Sampler, Scheduler, Sharpness, Checkpoint, LoRA 1 weight, **LoRA 1 name**, **LoRA 1 name+weight** and **Preset** (applies the whole preset per cell — model, LoRAs, CFG, sampler, styles, negative — while keeping your prompt and aspect ratio constant), plus **Prompt S/R** (a1111-style search & replace: first value is the term to find in your prompt, the rest are its replacements, quotes protect commas), give each a comma-separated value list, hit build. Every combination lands in the job queue as a regular job (1 image per cell, same seed everywhere so the comparison is honest). When the series finishes, an annotated sheet (512px thumbnails, X values as columns, Y as rows, one sheet per Z value) is saved to `outputs/xyz_grids/` and shown in the gallery. Individual full-res images stay in outputs and the Asset Browser as usual.

**Comparing LoRA epochs (custom-18):** the **LoRA 1 name** axis swaps the file in LoRA slot 1 while keeping the weight set in the panel — exactly what you want when the same LoRA was trained over several epochs (`sickOllie_e000010, sickOllie_e000020, sickOllie_e000030`) or re-uploaded as several CivitAI versions. Names are matched loosely: any unambiguous fragment works, so `e000020` is enough — no need to paste `subfolder\myLora_v3_e000020.safetensors`. An ambiguous or unknown fragment is rejected **when you click Build**, not 40 minutes into the series. Use `None` as a value for a LoRA-free control cell, and quotes if a filename contains a comma. **LoRA 1 name+weight** varies both at once, written `name:weight` (`myLora_e10:0.6, myLora_e20:0.8`) — handy when the best weight differs per epoch. Cell labels are trimmed from the *left*, so the `_e000020` suffix that tells your epochs apart always stays visible.

**CLI:** `xyz_cli.py` runs a grid headless: `python_embeded\Scripts\python.exe -s xyz_cli.py --prompt "..." --x "CFG:3,5,7" --y "Steps:20,40" --dry-run` (drop `--dry-run` to generate). Presets, seed, performance and Fooocus flags are supported; sheets land in `outputs/xyz_grids/` as usual.

**Notes:** value fields have context-aware autosuggest (samplers, schedulers, your checkpoints and presets, classic calibration values for numeric axes; partial names accepted). A 3x2x2 grid is 12 generations, plan accordingly. Stop pauses the queue as usual; the sheet assembles once the series is completed on a later run.

---

### 17. 🔄 Safe update at boot (never over your local work)
**Where:** the console of `run.bat`, before Fooocus starts.

**What it does:** upstream Fooocus fast-forwarded to GitHub at every launch with a hard reset, silently overwriting any tracked file you had edited. This fork checks GitHub, lists the incoming commits, and **offers** the update (`Update now? [y/N]`, N after 20 s) — only when it is safe: no incoming commit touches a file you modified, none adds a path that already exists here outside git, and your branch has not diverged. Otherwise the console says which file blocks it and nothing is touched. The update itself is a plain `git merge --ff-only`, which keeps your edits to every file it does not touch.

**Knobs (environment variables):** `FOOOCUS_NO_UPDATE_CHECK=1` skips the check, `FOOOCUS_AUTO_UPDATE=1` applies a *safe* update without asking (Colab, services — a blocked update is never forced), `FOOOCUS_UPDATE_TIMEOUT=20` sets the fetch/question delay. Offline or without git, Fooocus simply starts.

**CLI:** `python update_check.py` prints the diagnosis (exit 0 nothing to do / 10 safe / 11 blocked); `--guard` returns 0 when a fast-forward can run, for your own update script.

---

### 18. 🏷️ AI provenance on every image (EU AI Act, art. 50)
**Where:** automatic, on every saved image; readable in **Input Image → Metadata**.

**What it does:** every image Fooocus saves now declares, in a machine-readable way, that it was generated by AI: an XMP packet with the standard IPTC property `Iptc4xmpExt:DigitalSourceType = trainedAlgorithmicMedia` and `xmp:CreatorTool` (PNG iTXt chunk, JPEG APP1 segment, WEBP XMP chunk — X/Y/Z sheets included). It carries **no prompt and no parameter**, so it is written even when metadata saving is off. Optionally, an invisible **TrustMark** watermark (Adobe, open source) is embedded too: set `provenance.watermark: true` and `pip install trustmark` (runs on CPU; if the package is missing the image is still saved, with the XMP declaration).

**Reading it:** drop an image in the Metadata tab — the JSON gets a `provenance` section: IPTC declaration found or not, creator tool, C2PA manifest (with `pip install c2pa-python`), TrustMark watermark (with `trustmark`). The absence of a mark proves nothing (metadata stripped by a website, another tool, recompression): the tab never says "authentic" or "not AI".

**Config:** `provenance.enabled` (default `true`), `provenance.watermark` (default `false`), `provenance.watermark_id` (9 ASCII chars, default `Fooocus26`).

---

### 19. 🗣️ Describe with a local vision model (Ollama)
**Where:** Input Image → **Describe** → tick **Ollama vision (prose)** (next to *Photograph* and *Art/Anime*).

**What it does:** a local [Ollama](https://ollama.com) vision model writes a prompt that rebuilds the image, in the style you pick — *Prompt (prose)*, *Prompt (tags)*, *Photo (technical)*, *Art & style*, *Composition & layout*, *Character sheet*, *Text & typography*, *Dataset paragraph*, *Short caption* — and at the length you pick (60 to 300 words). BLIP and WD14 give a short caption or a tag list; this gives the medium, subject, clothing, pose, setting, camera, lighting, palette and era. The instructions come from crispz-klein, where naming the medium and the era was measured to rebuild images more faithfully.

**How to use:** pull a vision model once (for example `ollama pull qwen2.5vl:7b` or `ollama pull llava`), click **🔍 Detect** to list the vision models Ollama reports, pick a style and a length, then **Describe this Image into Prompt**. The answer is cleaned before it lands in the prompt: reasoning blocks removed, sentences stating what is *absent* dropped (they tend to make it appear), hedges like "appears to be" rewritten.

**Config:** `ollama_describe.endpoint` (empty = the host of `omost.endpoint`, so the Ollama you set up for Layout/Omost works as is), `.model` (empty = first vision model), `.style`, `.length`, `.timeout`, `.temperature`, `.keep_alive`. If Ollama is down or the model is missing, the error says which command to run; other ticked methods still return their description. The Ollama calls never go through an HTTP proxy, whatever `HTTP_PROXY` / `HTTPS_PROXY` say in the environment (custom-35): a local server stays local.

---

### 20. 🔌 crispz family CLI protocol (`czp`) — Fooocus2026 as an SDXL engine
**Where:** `czp.bat` / `czp.sh` at the repo root.

**What it does:** implements the [crispz family CLI protocol v1](https://github.com/mikecastrodemaria/comics2crispz/blob/main/docs/CLI_PROTOCOL.md): a JSON spec in, **one JSON line** out, exit codes `0` ok · `1` run error · `2` invalid spec · `3` unsupported · `4` no route. Any family interface — comics2crispz, a night batch script, an agent — can then drive Fooocus2026 exactly like crispz-studio.

```bat
czp.bat caps
czp.bat gen --spec panel.json          :: or --spec - to read stdin
czp.bat upscale --spec up.json
czp.bat inpaint --spec fix.json
```

```json
{"protocol": 1, "prompt": "ink comic panel, @Lea running in the rain <lora:ink_style:0.7>",
 "width": 1024, "height": 1344, "seed": -1, "refs": ["C:/book/lea.png"], "detail_faces": true,
 "out_dir": "C:/book/panels"}
```

**Routing:** `czp` first looks for the running Fooocus (`cli_protocol.instance_url`, default `http://127.0.0.1:7865`) through its hidden `cli_caps` / `cli_gen` endpoints, and runs the spec there, in the worker thread, behind your own renders — one GPU, one queue. Without an instance it loads the backend itself (like `xyz_cli.py`). `--remote URL` forces an instance, `--local` forces the process. The answering app's identity is checked: another app on the port is never taken for Fooocus.

**Mapping:** `gen` = SDXL txt2img — `width`/`height` exact size, `steps`, `loras` plus `<lora:…>` tags in the prompt (fuzzy names, unknown = exit 2), `refs` → Image Prompt (IP-Adapter, 4 max), `detail_faces` / `detail_hands` → Enhance with a `face` / `hand` mask. `upscale`: factor `1` = Vary (strength = `denoise`), `1.5` / `2` = Fooocus upscale (`denoise` 0 at 2x = Upscale Fast). `inpaint`: white mask = redraw, `denoise` = strength, prompt local to the area. `edit` answers 3 (no instruction-edit pipeline). On the remote route `model` is refused with a warning — the running instance's checkpoint is never swapped under your feet.

**comics2crispz:** declare the engine with its czp path only — `"engines": {"fooocus2026": {"czp": "D:/Github/Fooocus2026/czp.bat"}}` — the czp routes to the warm instance itself.

---

### 21. 🎲 `{a|b|c}` variant groups in prompts (dynamic-prompts syntax)
**Where:** the positive prompt, the negative prompt and the extra prompts — next to the `__wildcards__` you already use. Nothing to switch on.

**What it does:** picks one option per image inside braces, the way the Automatic1111 *dynamic prompts* extension does. `portrait of a woman, {disdainful|disgusted|shy|sad|smiling|surprised|scared|angry} expression` gives one expression per image of the batch.

| Syntax | Result |
|---|---|
| `{shy\|sad\|smile}` | one option, at random |
| `{smile\|}` | one option, and the empty one is allowed: 50 % chance of nothing |
| `{2$$shy\|sad\|smile}` | two distinct options, joined with `, ` |
| `{1-3$$a\|b\|c\|d}` | between one and three options |
| `{2$$ and $$a\|b\|c}` | custom separator between the picked options |
| `{a\|{b\|c}}` | groups nest, innermost first; a wildcard file line may hold a group too |

**Rules, the same as wildcards:** the pick is bound to the image seed, so a seed reproduces its picks. With **Read wildcards in order** (Developer Debug Mode) the options are walked top to bottom, one per image, which is the quick way to get every expression of a list in one batch. A group is only expanded when it holds a `|` or a `N$$` prefix: `{prompt}` (the style placeholder) and an unclosed `{a|b` stay as written.

**Improve prompt (custom-28):** the button still sends your text raw, braces included. When the text holds a group or a `__wildcard__`, the instruction sent to Ollama gains a note explaining the syntax and asking the model to keep every group and placeholder verbatim, so it improves the words around and inside the options without flattening them. If the model drops them anyway, the console says so and you can undo.

---

### 22. ✨ Improve prompt: directives panel and standard negative
**Where:** the two **✨ Improve** buttons under the prompt column (custom-28), each with a small **▾** next to it.

**What it does:**
- **▾** unfolds a panel with a two-line text area and **✨ Improve with these directives**. Whatever you type is added to the default instruction for that call only, as a `USER DIRECTIVES` block the model must follow on top of the general rules: "more cinematic", "keep it under 60 words", "write it in French", "add anime-specific defects" for the negative. The plain button keeps its one-click behaviour; **Close** folds the panel.
- **Improve negative on an empty box** starts from a standard SDXL negative (lowres, worst quality, bad anatomy, bad hands, extra limbs, watermark, text...) and lets the model expand and tidy it, directives included. If Ollama is unreachable, the standard negative is inserted as is, with a warning saying why.

**Format kept (custom-34):** the positive prompt's format is detected in code and stated to the model. A comma-separated tag list comes back as tags (short phrases, no sentences); prose comes back as one flowing paragraph. Sentence punctuation inside the text means prose; otherwise fragments of up to 4 words on average mean tags. `{a|b|c}` groups, `__wildcards__`, `<lora:...>` and `(word:1.2)` weights are blanked before judging. The negative prompt is always a list. Directives typed in the panel win ("in prose" forces prose). Config `ollama_improve.format`: `auto` (default), `tags`, `prose`, `off`.

**Config:** `ollama_improve.default_negative` (empty = the built-in baseline). Directives are not saved: the box keeps its text for the session only.

---

### 23. 🪞 Global FaceSwap (one face on every generation)
**Where:** Settings tab → **🪞 Global FaceSwap (every generation)** accordion.

**What it does:** one face reference, an on/off checkbox and the usual *Stop At* / *Weight* sliders. When on, the face is applied to **every** generation: text-to-image, Vary, Upscale, Inpaint and Enhance, without going through Input Image → Image Prompt → Advanced → FaceSwap. It is the same IP-Adapter FaceSwap as the Image Prompt type, so the identity is approximate and it acts during diffusion (*Upscale Fast*, which does not diffuse, is unchanged). For the exact face see the crispz-studio Face swap plugin (feature 12).

**How it works:** the task builder appends a FaceSwap task and opens the worker's gates for the current tab (Input Image, Image Prompt tab, mixing flags) so the face reaches the diffusion passes, without ever turning on a Vary or an Inpaint you did not ask for, and without reviving stale Image Prompt images unless you had a mixing flag on yourself. The Job Queue and the X/Y/Z Grid go through the same builder, so they get the face too.

**Config:** block `global_faceswap` (`enabled`, `stop`, `weight`) in `config.txt`, written as soon as you touch a control; the face is `global_faceswap_face.png` next to `config.txt`. No restart needed.

**Exact face swap on every output (custom-33):** below the sliders, a second checkbox pastes the *real* face from the same reference on each final image, through the Face swap action of the crispz-studio plugin (feature 12: inswapper, occlusion mask, colour match, CodeFormer). It runs on the final image before metadata, AI provenance and watermark, so those apply to the swapped result. One plugin call per image, a few seconds each. Options: *Also save the image before the swap* and *Free the SDXL VRAM before each swap* (slower, for small cards). The status line says whether a swap can run (plugin installed, face loaded, venv healthy); an image where no face is found, or any plugin failure, is saved unchanged with a console line. Config block `exact_faceswap` (`enabled`, `keep_original`, `offload_host`, `timeout`).

---

### 24. 📁 Batch input (one queue job per image of a folder)
**Where:** a **📁 Batch** accordion in the **Upscale or Variation** tab, full width under the image and the method radio, before the Documentation link (needs the Job Queue, ON by default; master toggle `batch_input.enabled`).

**What it does:** instead of one uploaded image, point to a **folder on the machine running Fooocus** (type the path and press Enter or **Scan folder**, optional name filter `*.png, IMG_*` and sub-folders) or **pick files** from the browser. The list of files then **takes the place of the drop zone**, in this tab and in the Enhance tab (custom-40), with a *Clear batch* button to go back to a single image. **Queue the batch** stacks **one Job Queue job per image** without starting (run them with ▶ Run queue); **Generate** or **+ Queue** do the same, Generate starting the queue at once. Each job carries the settings of the active tab: **Upscale or Variation** (the method chosen on the right applies to every image; pick one first) or **Enhance** (tick the Enhance checkbox first). On the other tabs (Image Prompt, Inpaint, Describe) the batch is ignored and Generate behaves as usual. The queue then processes the series with everything it already offers: order, Pause, Stop, Skip, restart survival, Generate clickable mid-series. Upscale *Fast* plus the Global FaceSwap exact swap (feature 23) swaps a whole folder in one queue.

**Outputs:** with *Name outputs after the source file* (default) the result of `photo_12.jpg` is `photo_12_upscaled.png` (`_vary`, `_enhanced`) in the usual dated output folder, numbered `_2`, `_3` on collision, instead of the time stamp. Untick it for the usual names.

**Seeds:** Random seed = a different seed per image; a fixed seed applies to the whole batch, as it does for a single generation.

**Memory and files:** a folder image is **not** decoded when the batch is built. The job holds a reference to the file, read when its turn comes, so 200 photos in the queue cost nothing until then; the saved queue stores the path, not a copy. A file deleted or renamed in between is **skipped with a console line** and the series continues. Files picked from the browser are decoded at once (they live in Gradio's temp folder, which does not survive a restart), so keep that path for a handful of images. The queue's `job_queue.max_jobs` guard (50 by default) applies: raise it in `config.txt` for bigger folders.

**Config:** block `batch_input` (`enabled`, `allowed_roots`, `recursive`, `keep_name`). `allowed_roots` is empty by default (any folder of the machine, local use); with `--listen` on a shared network, list the folders a batch may read from, anything else is refused with a message.

---

## 🚀 Getting this fork

### Option A — I already have Fooocus installed
```bash
git clone https://github.com/mikecastrodemaria/crispz-sdxl.git
# or, inside an existing clone:
git remote add fork2026 https://github.com/mikecastrodemaria/crispz-sdxl.git
git fetch fork2026 && git checkout -b fork2026-main fork2026/main
```

### Option B — Fresh install on Windows
1. Download the original Windows package: **[Fooocus_win64_2-5-0.7z](https://github.com/lllyasviel/Fooocus/releases/download/v2.5.0/Fooocus_win64_2-5-0.7z)** (≈1.7 GB).
2. Extract it.
3. Inside the extracted `Fooocus/` subfolder, replace its contents with a clone of this fork:
   ```bash
   cd Fooocus_win64_2-5-0/Fooocus
   git init && git remote add origin https://github.com/mikecastrodemaria/crispz-sdxl.git
   git fetch origin && git reset --hard origin/main
   ```
4. Run `run.bat` from the install root as usual.

### Hardware note (RTX 5090 users)
The install root of the original package can include launcher scripts tuned for an **NVIDIA RTX 5090** (`boot_check_rtx5090.bat`, `run_quality_rtx5090.bat`). These are *not* part of this git repo — use the stock `run.bat` / `run_realistic.bat` / `run_anime.bat` for any other hardware.

---

## 🔒 Security note — local-use deployment

This fork is designed for **local single-user use** on a workstation, behind your
own firewall. The Gradio 3.41.2 server it ships is pinned for compatibility
(every JS/DOM injection patch in this fork — Asset Browser, custom tabs, header
icons — assumes Gradio 3.x). Several known CVEs in Gradio 3.41.x require a
remote attacker who can reach the web server: they are **not exploitable in the
intended deployment** (localhost binding, no public exposure).

If you decide to expose Fooocus on a network — even a "trusted" LAN — observe:

- **Never use `--share`** on an untrusted network. The `--share` flag opens a
  public Gradio tunnel and re-introduces the full attack surface of the CVEs.
- **Do not bind Fooocus to a public interface.** Stay on `127.0.0.1`.
- If you must run on a LAN, put it behind an authenticated reverse proxy
  (Caddy / Nginx + basic auth) — Gradio 3.x's own `--auth` is the bare minimum
  and not a substitute for a proper proxy.
- Don't load `.safetensors` or `.pth` checkpoints from untrusted sources.
  Several CVEs in `transformers` / `torch` are deserialization issues triggered
  by loading malicious model files; the only realistic mitigation is the same
  rule as for any ML stack — only run models you trust.

The other deps (`transformers`, `torch`, `pytorch_lightning`) have been
upgraded to the latest fixed versions in custom-11. `pytorch_lightning` was
dropped entirely since the only reference in the codebase was a commented-out
import in `ldm_patched/ldm/models/autoencoder.py`.

---

## ⚙️ Fork-specific `config.txt` keys

All upstream keys still apply. The fork adds a few of its own. Most have a UI control (Advanced tab) but the ones below are useful enough to be tunable directly in `config.txt`:

| Key | Default | Range / Type | Used by | Purpose |
|---|---|---|---|---|
| `civitai_api_key` | `""` | string | custom-2 | API key persisted from the CivitAI panel. |
| `path_civitai_cache` | `"./civitai_cache"` | path string | custom-2 (custom-8 made it configurable) | CivitAI response cache directory. Move to a different drive if you have hundreds of cached models. |
| `asset_browser.enabled` | `true` | bool | custom-8 | Master toggle. **ON by default** — set to `false` to opt out; when off the per-image hook returns in <1 µs and the indexer thread is never spawned. |
| `asset_browser.generate_thumbnails` | `true` | bool | custom-8 | Generate `*_thumb.jpg` next to each output (~10 ms/image). |
| `asset_browser.generate_dzi_tiles` | `"auto"` | `"auto"` / `"always"` / `"never"` | custom-8 | DZI tile generation mode (`auto` = above `dzi_threshold_mp`). DZI generation itself is still deferred in v1. |
| `asset_browser.index_models_on_boot` | `true` | bool | custom-8 | Daemon thread on startup, scans LoRAs / Checkpoints / Embeddings (~2-5 s, cached). |
| `asset_browser.thumbnail_size` | `256` | 64..1024 | custom-8 | Square thumbnail size in pixels. 128 cuts disk usage / load time ~75 %. |
| `asset_browser.thumbnail_quality` | `85` | 40..100 | custom-8 | JPEG quality for thumbnails. 70 ~halves file size. |
| `asset_browser.dzi_threshold_mp` | `4.0` | 0.5..64.0 | custom-8 | Megapixel threshold for `generate_dzi_tiles="auto"`. |
| `asset_browser.placeholder_label_max` | `24` | 8..64 | custom-8 | Filename length on placeholder previews before truncation. |
| `asset_browser.blur_thumbnails` | `false` | bool | custom-8.1 | NSFW privacy default — blur all thumbnails with hover/click reveal. Per-browser override available in the Browser header. |
| `path_face_restore_models` | `"../models/face_restore_models/"` | path string | custom-10 | Default folder for CodeFormer / GFPGAN models (auto-downloaded here on first use). |
| `path_esrgan` | `""` | path string (optional) | custom-10 | A1111-compatible: extra folder scanned for ESRGAN-family models. Empty = disabled. |
| `path_realesrgan` | `""` | path string (optional) | custom-10 | A1111-compatible: extra folder for RealESRGAN models (SRVGG arch). |
| `path_swinir` | `""` | path string (optional) | custom-10 | A1111-compatible: extra folder for SwinIR / Swin2SR models. |
| `path_dat` | `""` | path string (optional) | custom-10 | A1111-compatible: extra folder for DAT models. |
| `path_gfpgan` | `""` | path string (optional) | custom-10 | A1111-compatible: extra folder for GFPGAN models. |
| `path_codeformer` | `""` | path string (optional) | custom-10 | A1111-compatible: extra folder for CodeFormer models. |
| `omost.enabled` | `true` | bool | Layout/Omost | Master toggle for **🧭 Layout / Omost**. **ON by default** — set to `false` to hide it; when off the accordion is never built (no import, no thread, no network call). |
| `omost.endpoint` | `"http://127.0.0.1:11434/v1/chat/completions"` | URL string | Layout/Omost | OpenAI-compatible chat/completions endpoint (Ollama by default). |
| `omost.model` | `"omost-llama3"` | string | Layout/Omost | Name of the Omost model served by the endpoint. |
| `omost.timeout` | `120` | 10..600 (int, seconds) | Layout/Omost | HTTP timeout for the LLM call. Clamped on load. |
| `tag_autocomplete.enabled` | `true` | bool | custom-13 | Master toggle for **⌨️ Tag Autocomplete**. ON by default since custom-14.1 — when off, nothing is downloaded or injected. |
| `tag_autocomplete.sources` | `["danbooru", "e621"]` | list | custom-13 | Tag CSVs downloaded once into `tags/`. Also available: `EnglishDictionary`, `derpibooru`, `danbooru_e621_merged` (the merged one replaces danbooru + e621 — do not combine). |
| `tag_autocomplete.min_chars` | `2` | int | custom-13 | Characters typed before suggesting. |
| `tag_autocomplete.max_results` | `12` | int | custom-13 | Dropdown size. |
| `tag_autocomplete.replace_underscores` | `true` | bool | custom-13 | `long_hair` → `long hair` on insert. Set `false` for Pony-style raw tags. |
| `tag_autocomplete.insert_comma` | `true` | bool | custom-13 | Append `", "` after each inserted tag. |
| `tag_autocomplete.suggest_lora_triggers` / `.suggest_embeddings` / `.suggest_wildcards` | `true` | bool | custom-13 | Per-source toggles for the local library suggestions. |
| `job_queue.enabled` | `true` | bool | custom-14 | Master toggle for the **📋 Job Queue**. ON by default since custom-14.1 — when off, no button, no panel, no import. |
| `job_queue.max_jobs` | `50` | int | custom-14 | Max pending jobs (snapshots with input images live in RAM). Also applies when a saved queue is restored. |
| `job_queue.persist` | `true` | bool | custom-21 | Save the queue on every change and restore it (waiting) at the next launch. |
| `job_queue.persist_path` | `""` | path string | custom-21 | Where the saved queue lives. Empty = `cache/job_queue` at the Fooocus root. |
| `batch_input.enabled` / `.allowed_roots` / `.recursive` / `.keep_name` | `true` / `[]` / `false` / `true` | bool / list of paths / bool / bool | custom-39 | **📁 Batch** accordion under Input Image (needs the Job Queue). `allowed_roots` empty = any folder of this machine; otherwise a batch folder must be under one of them (for `--listen` on a shared network). `recursive` and `keep_name` are the defaults of the two boxes. |
| `provenance.enabled` | `true` | bool | custom-23 | Write the machine-readable AI declaration (IPTC `DigitalSourceType` in XMP) on every saved image. No prompt, no parameter. |
| `provenance.watermark` | `false` | bool | custom-23 | Also embed an invisible TrustMark watermark. Needs `pip install trustmark`; missing package = image saved without it, never a failed save. |
| `provenance.watermark_id` | `"Fooocus26"` | string (9 ASCII chars) | custom-23 | Payload of the TrustMark watermark. |
| `ollama_describe.endpoint` | `""` | URL string | custom-25 | Ollama server for Describe. Empty = the host of `omost.endpoint`, else `http://127.0.0.1:11434`. |
| `ollama_describe.model` | `""` | string | custom-25 | Vision model. Empty = the first model Ollama reports with the `vision` capability. |
| `ollama_describe.style` / `.length` | `"Prompt (prose)"` / `"Long"` | string | custom-25 | Default style and length of the Describe panel (and of auto-describe). |
| `ollama_describe.timeout` / `.temperature` / `.keep_alive` | `180` / `0.3` / `"5m"` | int / float / string | custom-25 | HTTP timeout (s), sampling temperature, how long Ollama keeps the model loaded. |
| `cli_protocol.instance_url` | `""` | URL string | custom-26 | Running Fooocus instance `czp` talks to. Empty = `http://127.0.0.1:<GRADIO_SERVER_PORT or 7865>`. Env `FOOOCUS_CLI_URL` overrides it. |
| `ollama_improve.default_negative` | `""` | string | custom-31 | What *Improve negative* starts from when the box is empty. Empty = the built-in SDXL baseline. |
| `ollama_improve.format` | `"auto"` | `auto` / `tags` / `prose` / `off` | custom-34 | Format stated to the model for *Improve prompt*: detected from the input (`auto`), forced, or not mentioned (`off`). |
| `global_faceswap.enabled` / `.stop` / `.weight` | `false` / `0.9` / `0.75` | bool / 0..1 / 0..2 | custom-32 | Global FaceSwap (Settings): apply the saved face (`global_faceswap_face.png` next to `config.txt`) to every generation. Written by the Settings controls themselves. |
| `exact_faceswap.enabled` / `.keep_original` / `.offload_host` / `.timeout` | `false` / `false` / `false` / `600` | bool / bool / bool / 30..3600 s | custom-33 | Exact face swap of the same face on every output through the crispz-studio Face swap plugin, before metadata and provenance. Written by the Settings controls themselves. |

Each value is clamped on save — bad values in `config.txt` fall back to the default rather than crashing.

Example fragment:
```json
{
  "path_civitai_cache": "D:/Caches/civitai",
  "path_esrgan": "D:/stable-diffusion-webui/models/ESRGAN",
  "path_realesrgan": "D:/stable-diffusion-webui/models/RealESRGAN",
  "path_gfpgan": "D:/stable-diffusion-webui/models/GFPGAN",
  "asset_browser": {
    "enabled": true,
    "thumbnail_size": 128,
    "thumbnail_quality": 70
  },
  "omost": {
    "enabled": true,
    "endpoint": "http://127.0.0.1:11434/v1/chat/completions",
    "model": "omost-llama3",
    "timeout": 120
  },
  "tag_autocomplete": {
    "enabled": true
  },
  "job_queue": {
    "enabled": true
  }
}
```

---

## 📁 Files touched by this fork
| File | Purpose |
|---|---|
| `fooocus_version.py` | Version bumped to `2026.7.0` (CalVer): custom-19 to custom-39 |
| `modules/civitai_api.py` | **New** — CivitAI client, caching, consensus aggregation, model+embedding triggers; search + SHA256-verified download (custom-22) |
| `modules/lora_metadata.py` | **New** — local safetensors metadata reader for LoRA/embedding triggers |
| `modules/util.py` | Adds `compute_custom_wh()` — ratio + size → snapped W×H (custom-7) |
| `modules/config.py` | Save Preset / preset round-trip (LoRAs, embeddings, custom resolution) + API key persistence + `asset_browser` config block (custom-8) + `omost` config block (Layout/Omost) + `tag_autocomplete` config block (custom-13) |
| `modules/async_worker.py` | Reads `use_aspect_for_vary` (custom-6) and `custom_resolution` (custom-7) flags |
| `modules/private_logger.py` | Silent hook into `gallery_writer.on_image_logged()` (custom-8); AI provenance declaration + optional watermark on save (custom-23) |
| `modules/provenance.py` | **New** — IPTC `trainedAlgorithmicMedia` XMP writer (PNG / JPEG / WEBP), optional TrustMark watermark, provenance reader for the Metadata tab (custom-23) |
| `modules/ollama_describe.py` | **New** — Describe through an Ollama vision model: styles, instruction, vision-model detection, answer cleaning (custom-25) |
| `modules/ollama_improve.py` | **New** — Improve the positive/negative prompt through an Ollama text model, reusing the Describe transport (custom-28); syntax note when the text uses variant groups or wildcards (custom-29) |
| `modules/prompt_variants.py` | **New** — `{a|b|c}` variant groups (dynamic-prompts syntax), standard library only, called from `apply_wildcards` (custom-29) |
| `modules/gallery_writer.py` | **New** — Asset Browser per-image hook, thumbnails, manifests, days.json (custom-8) |
| `modules/model_indexer.py` | **New** — Asset Browser model scanners (LoRAs / Checkpoints / Embeddings) + sidecar preview lookup + placeholder generation (custom-8) |
| `modules/omost_lib/canvas.py` | **New** — vendored verbatim from Omost (Apache-2.0): the `Canvas` DSL + system prompt (Layout/Omost) |
| `modules/omost_lib/NOTICE` | **New** — Omost license attribution (Layout/Omost) |
| `modules/omost_client.py` | **New** — Omost LLM call + `parse_canvas` + `flatten_to_prompt` helpers, Gradio-free (Layout/Omost) |
| `gallery_template/index.html` + `_assets/` | **New** — Asset Browser SPA + bundled PhotoSwipe v5 / Dynamic Caption / Deep Zoom (custom-8) |
| `launch.py` | Spawns Asset Browser model indexer in a daemon thread when enabled (custom-8) |
| `webui.py` | All fork UI: Save Preset, CivitAI / LoRA / Embeddings / Wildcards accordions, Aspect-for-Vary, Custom Resolution panel, Asset Browser accordion + link button, **Layout/Omost** accordion (Layout/Omost), Restart UI button (moved to end of Advanced tab), **Extra Plugins** checkbox + panel + toggle (custom-12), **Job Queue** button + accordion + run/pause wiring (custom-14) |
| `extra_plugins/` | **New** — self-contained Extra Plugins subsystem: GitHub install + isolated venv, manifest parsing, CLI runner, per-plugin UI, settings persistence (custom-12); plugin update + server mode with VRAM release (custom-20); `envcheck.py` preflight of the venv, interrupted torch install named with its repair command (custom-30). Runtime dirs (`installed/`, `outputs/`, `settings.json`) gitignored |
| `run*.bat` / `run*.sh` / `boot_check_rtx5090.*` | **New** — RTX 5090 launch scripts (standard, realistic, anime, quality, boot diagnostic) for Windows + Mac/Linux |
| `modules/tag_autocomplete.py` | **New** — tag CSV download + `tags/local_assets.json` builder (custom-13) |
| `javascript/tag_autocomplete.js` | **New** — autocomplete dropdown UX, zero dependency (custom-13) |
| `modules/ui_gradio_extensions.py` | Conditional injection of the Tag Autocomplete script + config meta (custom-13) |
| `modules/job_queue.py` | **New** — thread-safe pending-jobs queue + labels, pure stdlib (custom-14); persistence with input images, job kept until finished, soft pause (custom-21) |
| `modules/xyz_grid.py` | **New** — X/Y/Z grid: axis registry, combo expansion, Pillow sheet assembly (custom-15) |
| `modules/batch_input.py` | **New** — Batch input: folder scan, lazy file references resolved when the job starts, one queue job per image, source-named outputs (custom-39) |
| `xyz_cli.py` | **New** — headless X/Y/Z grid runner with ctrl-order validation (custom-15.3) |
| `update_check.py` | **New** — boot update offered only when safe: fetch, local-work guard, `--ff-only` apply (custom-19) |
| `fooocus_protocol.py`, `czp.bat`, `czp.sh` | **New** — crispz family CLI protocol v1: spec validation, SDXL mapping, instance / local routing, hidden `cli_caps` / `cli_gen` endpoints (custom-26) |
| `modules/task_args.py` | **New** — AsyncTask ctrl snapshot built outside the UI, with positions recorded while building; shared by `xyz_cli.py` and the protocol (custom-26) |
| `entry_with_update.py` | Calls `update_check.boot()` instead of the pygit2 fast-forward + hard reset (custom-19) |
| `CHANGELOG.md` | Per-release fork history |
| `.gitignore` | Excludes `civitai_cache/`, local presets, assistant artifacts |

See [`CHANGELOG.md`](CHANGELOG.md) for versioned history.

---
---

# 📖 Original Fooocus README

*Everything below this point is the unmodified upstream readme from [lllyasviel/Fooocus](https://github.com/lllyasviel/Fooocus) — installation, models, features table, troubleshooting, etc.*

[>>> Click Here to Install Fooocus <<<](#download)

Fooocus is an image generating software (based on [Gradio](https://www.gradio.app/) <a href='https://github.com/gradio-app/gradio'><img src='https://img.shields.io/github/stars/gradio-app/gradio'></a>).

Fooocus presents a rethinking of image generator designs. The software is offline, open source, and free, while at the same time, similar to many online image generators like Midjourney, the manual tweaking is not needed, and users only need to focus on the prompts and images. Fooocus has also simplified the installation: between pressing "download" and generating the first image, the number of needed mouse clicks is strictly limited to less than 3. Minimal GPU memory requirement is 4GB (Nvidia).

**Recently many fake websites exist on Google when you search “fooocus”. Do not trust those – here is the only official source of Fooocus.**

# Project Status: Limited Long-Term Support (LTS) with Bug Fixes Only

The Fooocus project, built entirely on the **Stable Diffusion XL** architecture, is now in a state of limited long-term support (LTS) with bug fixes only. As the existing functionalities are considered as nearly free of programmartic issues (Thanks to [mashb1t](https://github.com/mashb1t)'s huge efforts), future updates will focus exclusively on addressing any bugs that may arise. 

**There are no current plans to migrate to or incorporate newer model architectures.** However, this may change during time with the development of open-source community. For example, if the community converge to one single dominant method for image generation (which may really happen in half or one years given the current status), Fooocus may also migrate to that exact method.

For those interested in utilizing newer models such as **Flux**, we recommend exploring alternative platforms such as [WebUI Forge](https://github.com/lllyasviel/stable-diffusion-webui-forge) (also from us), [ComfyUI/SwarmUI](https://github.com/comfyanonymous/ComfyUI). Additionally, several [excellent forks of Fooocus](https://github.com/lllyasviel/Fooocus?tab=readme-ov-file#forks) are available for experimentation.

Again, recently many fake websites exist on Google when you search “fooocus”. Do **NOT** get Fooocus from those websites – this page is the only official source of Fooocus. We never have any website like such as “fooocus.com”, “fooocus.net”, “fooocus.co”, “fooocus.ai”, “fooocus.org”, “fooocus.pro”, “fooocus.one”. Those websites are ALL FAKE. **They have ABSOLUTLY no relationship to us. Fooocus is a 100% non-commercial offline open-source software.**

# Features

Below is a quick list using Midjourney's examples:

| Midjourney | Fooocus |
| - | - |
| High-quality text-to-image without needing much prompt engineering or parameter tuning. <br> (Unknown method) | High-quality text-to-image without needing much prompt engineering or parameter tuning. <br> (Fooocus has an offline GPT-2 based prompt processing engine and lots of sampling improvements so that results are always beautiful, no matter if your prompt is as short as “house in garden” or as long as 1000 words) |
| V1 V2 V3 V4 | Input Image -> Upscale or Variation -> Vary (Subtle) / Vary (Strong)|
| U1 U2 U3 U4 | Input Image -> Upscale or Variation -> Upscale (1.5x) / Upscale (2x) |
| Inpaint / Up / Down / Left / Right (Pan) | Input Image -> Inpaint or Outpaint -> Inpaint / Up / Down / Left / Right <br> (Fooocus uses its own inpaint algorithm and inpaint models so that results are more satisfying than all other software that uses standard SDXL inpaint method/model) |
| Image Prompt | Input Image -> Image Prompt <br> (Fooocus uses its own image prompt algorithm so that result quality and prompt understanding are more satisfying than all other software that uses standard SDXL methods like standard IP-Adapters or Revisions) |
| --style | Advanced -> Style |
| --stylize | Advanced -> Advanced -> Guidance |
| --niji | [Multiple launchers: "run.bat", "run_anime.bat", and "run_realistic.bat".](https://github.com/lllyasviel/Fooocus/discussions/679) <br> Fooocus support SDXL models on Civitai <br> (You can google search “Civitai” if you do not know about it) |
| --quality | Advanced -> Quality |
| --repeat | Advanced -> Image Number |
| Multi Prompts (::) | Just use multiple lines of prompts |
| Prompt Weights | You can use " I am (happy:1.5)". <br> Fooocus uses A1111's reweighting algorithm so that results are better than ComfyUI if users directly copy prompts from Civitai. (Because if prompts are written in ComfyUI's reweighting, users are less likely to copy prompt texts as they prefer dragging files) <br> To use embedding, you can use "(embedding:file_name:1.1)" |
| --no | Advanced -> Negative Prompt |
| --ar | Advanced -> Aspect Ratios |
| InsightFace | Input Image -> Image Prompt -> Advanced -> FaceSwap |
| Describe | Input Image -> Describe |

Below is a quick list using LeonardoAI's examples:

| LeonardoAI | Fooocus |
| - | - |
| Prompt Magic | Advanced -> Style -> Fooocus V2 |
| Advanced Sampler Parameters (like Contrast/Sharpness/etc) | Advanced -> Advanced -> Sampling Sharpness / etc |
| User-friendly ControlNets | Input Image -> Image Prompt -> Advanced |

Also, [click here to browse the advanced features.](https://github.com/lllyasviel/Fooocus/discussions/117)

# Download

### Windows

You can directly download Fooocus with:

**[>>> Click here to download <<<](https://github.com/lllyasviel/Fooocus/releases/download/v2.5.0/Fooocus_win64_2-5-0.7z)**

After you download the file, please uncompress it and then run the "run.bat".

![image](https://github.com/lllyasviel/Fooocus/assets/19834515/c49269c4-c274-4893-b368-047c401cc58c)

The first time you launch the software, it will automatically download models:

1. It will download [default models](#models) to the folder "Fooocus\models\checkpoints" given different presets. You can download them in advance if you do not want automatic download.
2. Note that if you use inpaint, at the first time you inpaint an image, it will download [Fooocus's own inpaint control model from here](https://huggingface.co/lllyasviel/fooocus_inpaint/resolve/main/inpaint_v26.fooocus.patch) as the file "Fooocus\models\inpaint\inpaint_v26.fooocus.patch" (the size of this file is 1.28GB).

After Fooocus 2.1.60, you will also have `run_anime.bat` and `run_realistic.bat`. They are different model presets (and require different models, but they will be automatically downloaded). [Check here for more details](https://github.com/lllyasviel/Fooocus/discussions/679).

After Fooocus 2.3.0 you can also switch presets directly in the browser. Keep in mind to add these arguments if you want to change the default behavior:
* Use `--disable-preset-selection` to disable preset selection in the browser.
* Use `--always-download-new-model` to download missing models on preset switch. Default is fallback to `previous_default_models` defined in the corresponding preset, also see terminal output.

![image](https://github.com/lllyasviel/Fooocus/assets/19834515/d386f817-4bd7-490c-ad89-c1e228c23447)

If you already have these files, you can copy them to the above locations to speed up installation.

Note that if you see **"MetadataIncompleteBuffer" or "PytorchStreamReader"**, then your model files are corrupted. Please download models again.

Below is a test on a relatively low-end laptop with **16GB System RAM** and **6GB VRAM** (Nvidia 3060 laptop). The speed on this machine is about 1.35 seconds per iteration. Pretty impressive – nowadays laptops with 3060 are usually at very acceptable price.

![image](https://github.com/lllyasviel/Fooocus/assets/19834515/938737a5-b105-4f19-b051-81356cb7c495)

Besides, recently many other software report that Nvidia driver above 532 is sometimes 10x slower than Nvidia driver 531. If your generation time is very long, consider download [Nvidia Driver 531 Laptop](https://www.nvidia.com/download/driverResults.aspx/199991/en-us/) or [Nvidia Driver 531 Desktop](https://www.nvidia.com/download/driverResults.aspx/199990/en-us/).

Note that the minimal requirement is **4GB Nvidia GPU memory (4GB VRAM)** and **8GB system memory (8GB RAM)**. This requires using Microsoft’s Virtual Swap technique, which is automatically enabled by your Windows installation in most cases, so you often do not need to do anything about it. However, if you are not sure, or if you manually turned it off (would anyone really do that?), or **if you see any "RuntimeError: CPUAllocator"**, you can enable it here:

<details>
<summary>Click here to see the image instructions. </summary>

![image](https://github.com/lllyasviel/Fooocus/assets/19834515/2a06b130-fe9b-4504-94f1-2763be4476e9)

**And make sure that you have at least 40GB free space on each drive if you still see "RuntimeError: CPUAllocator" !**

</details>

Please open an issue if you use similar devices but still cannot achieve acceptable performances.

Note that the [minimal requirement](#minimal-requirement) for different platforms is different.

See also the common problems and troubleshoots [here](troubleshoot.md).

### Colab

(Last tested - 2026 Sep 18 on the free T4 tier, Colab Python 3.13 with a Python 3.11 venv)

| Colab | Info
| --- | --- |
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/mikecastrodemaria/crispz-sdxl/blob/main/fooocus_colab.ipynb) | crispz-sdxl (this fork)

The notebook clones **this fork** (`mikecastrodemaria/crispz-sdxl`) into `/content/crispz-sdxl`, creates a **Python 3.11 venv** with [uv](https://github.com/astral-sh/uv) in `/content/venv` and starts it with `!/content/venv/bin/python entry_with_update.py --share --always-high-vram`. Add `--preset anime`, `--preset realistic`, `--preset lightning`, `--preset lcm`, `--preset pony_v6`, `--preset playground_v2.5` or `--preset sai` to the last line to start on one of the presets shipped in `presets/`.

Three differences with the upstream notebook: the venv, because Colab runs Python 3.13 and the pinned stack (torch 2.1.0, gradio 3.41.2, onnxruntime 1.18.1, safetensors 0.4.3...) has no wheels for it (pip tries to compile scipy and friends from source, then fails on `onnxruntime==1.18.1`, and the start dies later on `No module named 'supervision'`); `pygit2` is not installed (the fork's safe update at boot, feature 17, replaced it, and it does not build on Colab's Python 3.13 anyway), and `FOOOCUS_AUTO_UPDATE=1` is set so the boot update check applies a *safe* fast-forward without asking (a Colab console is not interactive; without the variable the check only reports and starts as is). The Ollama features (Layout/Omost, Describe, Improve) and the Extra plugins need a machine of your own; on Colab they simply say so when clicked.

You can also change the preset in the UI. Please be aware that this may lead to timeouts after 60 seconds. If this is the case, please wait until the download has finished, change the preset to initial and back to the one you've selected or reload the page.

Note that this Colab will disable refiner by default because Colab free's resources are relatively limited (and some "big" features like image prompt may cause free-tier Colab to disconnect). We make sure that basic text-to-image is always working on free-tier Colab.

Using `--always-high-vram` shifts resource allocation from RAM to VRAM and achieves the overall best balance between performance, flexibility and stability on the default T4 instance. Please find more information [here](https://github.com/lllyasviel/Fooocus/pull/1710#issuecomment-1989185346).

### Hugging Face Space

The project does not host a public Space (a GPU Space is paid hardware), but the fork can run as a **Docker Space** that pulls the image built by this repository's CI (`ghcr.io/mikecastrodemaria/fooocus2026`, public): the Space itself holds two files, both in [`huggingface/`](huggingface/).

1. [huggingface.co/new-space](https://huggingface.co/new-space): name it, **SDK: Docker** (blank template), hardware **CPU basic** for now, Create.
2. In the Space's *Files* tab, add `Dockerfile` and `README.md` with the contents of `huggingface/Dockerfile` and `huggingface/README.md` (the README front matter carries `sdk: docker` and `app_port: 7860`).
3. Settings > **Hardware**: `Nvidia T4 small` at least (SDXL does not run on CPU). Paid hardware needs a payment method under Settings > Billing. **ZeroGPU is not an option** here: it only serves Gradio-SDK Spaces with `@spaces.GPU` functions, and the fork is a Docker Space on Gradio 3.41.
4. Settings > **Sleep time**: pick a short delay so the GPU is not billed while nobody uses it.
5. Optional, Settings > **Storage** (persistent disk), then Settings > **Variables**: `DATADIR=/data`, `config_path=/data/config.txt`, `config_example_path=/data/config_modification_tutorial.txt`. Without it the models (about 7 GB) are downloaded again at every cold start.

Update the Space with Settings > **Factory rebuild** (tag `edge` follows `main`), or pin it to a release by replacing `edge` with a version tag in the Dockerfile.

**Hugging Face CLI skill for AI agents.** The repository ships the [`hf-cli` skill](https://huggingface.co/docs/hub/en/agents-cli) in `.claude/skills/hf-cli/` (Claude Code) and `.agents/skills/hf-cli/` (Codex, Cursor, OpenCode and any agent reading `.agents/skills`), so an agent opened in this repository knows the `hf` CLI: `hf auth login`, `hf repos create <user>/fooocus2026 --type space --sdk docker --flavor t4-small --sleep-time 900` to create the Space with its GPU in one go (the web form only offers ZeroGPU for a new Space), `hf upload <user>/fooocus2026 huggingface/ . --type space` to push the two Space files, `hf spaces ...` for hardware, variables and secrets, `hf jobs` for compute. Install the CLI with `pip install -U "huggingface_hub[cli]"` or `curl -LsSf https://hf.co/cli/install.sh | bash -s`. The skill is generated from the installed CLI version: after `hf update`, refresh it with `hf skills add --claude --force` and copy `.agents/skills/hf-cli` over `.claude/skills/hf-cli` (a real copy, not the symlink the command creates, so Windows checkouts work).

Thanks to [camenduru](https://github.com/camenduru) for the template!

### Linux (Using Anaconda)

If you want to use Anaconda/Miniconda, you can

    git clone https://github.com/lllyasviel/Fooocus.git
    cd Fooocus
    conda env create -f environment.yaml
    conda activate fooocus
    pip install -r requirements_versions.txt

Then download the models: download [default models](#models) to the folder "Fooocus\models\checkpoints". **Or let Fooocus automatically download the models** using the launcher:

    conda activate fooocus
    python entry_with_update.py

Or, if you want to open a remote port, use

    conda activate fooocus
    python entry_with_update.py --listen

Use `python entry_with_update.py --preset anime` or `python entry_with_update.py --preset realistic` for Fooocus Anime/Realistic Edition.

### Linux (Using Python Venv)

Your Linux needs to have **Python 3.10** installed, and let's say your Python can be called with the command **python3** with your venv system working; you can

    git clone https://github.com/lllyasviel/Fooocus.git
    cd Fooocus
    python3 -m venv fooocus_env
    source fooocus_env/bin/activate
    pip install -r requirements_versions.txt

See the above sections for model downloads. You can launch the software with:

    source fooocus_env/bin/activate
    python entry_with_update.py

Or, if you want to open a remote port, use

    source fooocus_env/bin/activate
    python entry_with_update.py --listen

Use `python entry_with_update.py --preset anime` or `python entry_with_update.py --preset realistic` for Fooocus Anime/Realistic Edition.

### Linux (Using native system Python)

If you know what you are doing, and your Linux already has **Python 3.10** installed, and your Python can be called with the command **python3** (and Pip with **pip3**), you can

    git clone https://github.com/lllyasviel/Fooocus.git
    cd Fooocus
    pip3 install -r requirements_versions.txt

See the above sections for model downloads. You can launch the software with:

    python3 entry_with_update.py

Or, if you want to open a remote port, use

    python3 entry_with_update.py --listen

Use `python entry_with_update.py --preset anime` or `python entry_with_update.py --preset realistic` for Fooocus Anime/Realistic Edition.

### Linux (AMD GPUs)

Note that the [minimal requirement](#minimal-requirement) for different platforms is different.

Same with the above instructions. You need to change torch to the AMD version

    pip uninstall torch torchvision torchaudio torchtext functorch xformers 
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/rocm5.6

AMD is not intensively tested, however. The AMD support is in beta.

Use `python entry_with_update.py --preset anime` or `python entry_with_update.py --preset realistic` for Fooocus Anime/Realistic Edition.

### Windows (AMD GPUs)

Note that the [minimal requirement](#minimal-requirement) for different platforms is different.

Same with Windows. Download the software and edit the content of `run.bat` as:

    .\python_embeded\python.exe -m pip uninstall torch torchvision torchaudio torchtext functorch xformers -y
    .\python_embeded\python.exe -m pip install torch-directml
    .\python_embeded\python.exe -s Fooocus\entry_with_update.py --directml
    pause

Then run the `run.bat`.

AMD is not intensively tested, however. The AMD support is in beta.

For AMD, use `.\python_embeded\python.exe Fooocus\entry_with_update.py --directml --preset anime` or `.\python_embeded\python.exe Fooocus\entry_with_update.py --directml --preset realistic` for Fooocus Anime/Realistic Edition.

### Mac

Note that the [minimal requirement](#minimal-requirement) for different platforms is different.

Mac is not intensively tested. Below is an unofficial guideline for using Mac. You can discuss problems [here](https://github.com/lllyasviel/Fooocus/pull/129).

You can install Fooocus on Apple Mac silicon (M1 or M2) with macOS 'Catalina' or a newer version. Fooocus runs on Apple silicon computers via [PyTorch](https://pytorch.org/get-started/locally/) MPS device acceleration. Mac Silicon computers don't come with a dedicated graphics card, resulting in significantly longer image processing times compared to computers with dedicated graphics cards.

1. Install the conda package manager and pytorch nightly. Read the [Accelerated PyTorch training on Mac](https://developer.apple.com/metal/pytorch/) Apple Developer guide for instructions. Make sure pytorch recognizes your MPS device.
1. Open the macOS Terminal app and clone this repository with `git clone https://github.com/lllyasviel/Fooocus.git`.
1. Change to the new Fooocus directory, `cd Fooocus`.
1. Create a new conda environment, `conda env create -f environment.yaml`.
1. Activate your new conda environment, `conda activate fooocus`.
1. Install the packages required by Fooocus, `pip install -r requirements_versions.txt`.
1. Launch Fooocus by running `python entry_with_update.py`. (Some Mac M2 users may need `python entry_with_update.py --disable-offload-from-vram` to speed up model loading/unloading.) The first time you run Fooocus, it will automatically download the Stable Diffusion SDXL models and will take a significant amount of time, depending on your internet connection.

Use `python entry_with_update.py --preset anime` or `python entry_with_update.py --preset realistic` for Fooocus Anime/Realistic Edition.

### Docker

See [docker.md](docker.md)

### Download Previous Version

See the guidelines [here](https://github.com/lllyasviel/Fooocus/discussions/1405).

## Minimal Requirement

Below is the minimal requirement for running Fooocus locally. If your device capability is lower than this spec, you may not be able to use Fooocus locally. (Please let us know, in any case, if your device capability is lower but Fooocus still works.)

| Operating System  | GPU                          | Minimal GPU Memory           | Minimal System Memory     | [System Swap](troubleshoot.md) | Note                                                                       |
|-------------------|------------------------------|------------------------------|---------------------------|--------------------------------|----------------------------------------------------------------------------|
| Windows/Linux     | Nvidia RTX 4XXX              | 4GB                          | 8GB                       | Required                       | fastest                                                                    |
| Windows/Linux     | Nvidia RTX 3XXX              | 4GB                          | 8GB                       | Required                       | usually faster than RTX 2XXX                                               |
| Windows/Linux     | Nvidia RTX 2XXX              | 4GB                          | 8GB                       | Required                       | usually faster than GTX 1XXX                                               |
| Windows/Linux     | Nvidia GTX 1XXX              | 8GB (&ast; 6GB uncertain)    | 8GB                       | Required                       | only marginally faster than CPU                                            |
| Windows/Linux     | Nvidia GTX 9XX               | 8GB                          | 8GB                       | Required                       | faster or slower than CPU                                                  |
| Windows/Linux     | Nvidia GTX < 9XX             | Not supported                | /                         | /                              | /                                                                          |
| Windows           | AMD GPU                      | 8GB    (updated 2023 Dec 30) | 8GB                       | Required                       | via DirectML (&ast; ROCm is on hold), about 3x slower than Nvidia RTX 3XXX |
| Linux             | AMD GPU                      | 8GB                          | 8GB                       | Required                       | via ROCm, about 1.5x slower than Nvidia RTX 3XXX                           |
| Mac               | M1/M2 MPS                    | Shared                       | Shared                    | Shared                         | about 9x slower than Nvidia RTX 3XXX                                       |
| Windows/Linux/Mac | only use CPU                 | 0GB                          | 32GB                      | Required                       | about 17x slower than Nvidia RTX 3XXX                                      |

&ast; AMD GPU ROCm (on hold): The AMD is still working on supporting ROCm on Windows.

&ast; Nvidia GTX 1XXX 6GB uncertain: Some people report 6GB success on GTX 10XX, but some other people report failure cases.

*Note that Fooocus is only for extremely high quality image generating. We will not support smaller models to reduce the requirement and sacrifice result quality.*

## Troubleshoot

See the common problems [here](troubleshoot.md).

## Default Models
<a name="models"></a>

Given different goals, the default models and configs of Fooocus are different:

| Task      | Windows | Linux args | Main Model                  | Refiner | Config                                                                         |
|-----------| --- | --- |-----------------------------| --- |--------------------------------------------------------------------------------|
| General   | run.bat |  | juggernautXL_v8Rundiffusion | not used | [here](https://github.com/lllyasviel/Fooocus/blob/main/presets/default.json)   |
| Realistic | run_realistic.bat | --preset realistic | realisticStockPhoto_v20     | not used | [here](https://github.com/lllyasviel/Fooocus/blob/main/presets/realistic.json) |
| Anime     | run_anime.bat | --preset anime | animaPencilXL_v500          | not used | [here](https://github.com/lllyasviel/Fooocus/blob/main/presets/anime.json)     |

Note that the download is **automatic** - you do not need to do anything if the internet connection is okay. However, you can download them manually if you (or move them from somewhere else) have your own preparation.

## UI Access and Authentication
In addition to running on localhost, Fooocus can also expose its UI in two ways: 
* Local UI listener: use `--listen` (specify port e.g. with `--port 8888`). 
* API access: use `--share` (registers an endpoint at `.gradio.live`).

In both ways the access is unauthenticated by default. You can add basic authentication by creating a file called `auth.json` in the main directory, which contains a list of JSON objects with the keys `user` and `pass` (see example in [auth-example.json](./auth-example.json)).

## List of "Hidden" Tricks
<a name="tech_list"></a>

<details>
<summary>Click to see a list of tricks. Those are based on SDXL and are not very up-to-date with latest models.</summary>

1. GPT2-based [prompt expansion as a dynamic style "Fooocus V2".](https://github.com/lllyasviel/Fooocus/discussions/117#raw) (similar to Midjourney's hidden pre-processing and "raw" mode, or the LeonardoAI's Prompt Magic).
2. Native refiner swap inside one single k-sampler. The advantage is that the refiner model can now reuse the base model's momentum (or ODE's history parameters) collected from k-sampling to achieve more coherent sampling. In Automatic1111's high-res fix and ComfyUI's node system, the base model and refiner use two independent k-samplers, which means the momentum is largely wasted, and the sampling continuity is broken. Fooocus uses its own advanced k-diffusion sampling that ensures seamless, native, and continuous swap in a refiner setup. (Update Aug 13: Actually, I discussed this with Automatic1111 several days ago, and it seems that the “native refiner swap inside one single k-sampler” is [merged]( https://github.com/AUTOMATIC1111/stable-diffusion-webui/pull/12371) into the dev branch of webui. Great!)
3. Negative ADM guidance. Because the highest resolution level of XL Base does not have cross attentions, the positive and negative signals for XL's highest resolution level cannot receive enough contrasts during the CFG sampling, causing the results to look a bit plastic or overly smooth in certain cases. Fortunately, since the XL's highest resolution level is still conditioned on image aspect ratios (ADM), we can modify the adm on the positive/negative side to compensate for the lack of CFG contrast in the highest resolution level. (Update Aug 16, the IOS App [Draw Things](https://apps.apple.com/us/app/draw-things-ai-generation/id6444050820) will support Negative ADM Guidance. Great!)
4. We implemented a carefully tuned variation of Section 5.1 of ["Improving Sample Quality of Diffusion Models Using Self-Attention Guidance"](https://arxiv.org/pdf/2210.00939.pdf). The weight is set to very low, but this is Fooocus's final guarantee to make sure that the XL will never yield an overly smooth or plastic appearance (examples [here](https://github.com/lllyasviel/Fooocus/discussions/117#sharpness)). This can almost eliminate all cases for which XL still occasionally produces overly smooth results, even with negative ADM guidance. (Update 2023 Aug 18, the Gaussian kernel of SAG is changed to an anisotropic kernel for better structure preservation and fewer artifacts.)
5. We modified the style templates a bit and added the "cinematic-default".
6. We tested the "sd_xl_offset_example-lora_1.0.safetensors" and it seems that when the lora weight is below 0.5, the results are always better than XL without lora.
7. The parameters of samplers are carefully tuned.
8. Because XL uses positional encoding for generation resolution, images generated by several fixed resolutions look a bit better than those from arbitrary resolutions (because the positional encoding is not very good at handling int numbers that are unseen during training). This suggests that the resolutions in UI may be hard coded for best results.
9. Separated prompts for two different text encoders seem unnecessary. Separated prompts for the base model and refiner may work, but the effects are random, and we refrain from implementing this.
10. The DPM family seems well-suited for XL since XL sometimes generates overly smooth texture, but the DPM family sometimes generates overly dense detail in texture. Their joint effect looks neutral and appealing to human perception.
11. A carefully designed system for balancing multiple styles as well as prompt expansion.
12. Using automatic1111's method to normalize prompt emphasizing. This significantly improves results when users directly copy prompts from civitai.
13. The joint swap system of the refiner now also supports img2img and upscale in a seamless way.
14. CFG Scale and TSNR correction (tuned for SDXL) when CFG is bigger than 10.
</details>

## Customization

After the first time you run Fooocus, a config file will be generated at `Fooocus\config.txt`. This file can be edited to change the model path or default parameters.

For example, an edited `Fooocus\config.txt` (this file will be generated after the first launch) may look like this:

```json
{
    "path_checkpoints": "D:\\Fooocus\\models\\checkpoints",
    "path_loras": "D:\\Fooocus\\models\\loras",
    "path_embeddings": "D:\\Fooocus\\models\\embeddings",
    "path_vae_approx": "D:\\Fooocus\\models\\vae_approx",
    "path_upscale_models": "D:\\Fooocus\\models\\upscale_models",
    "path_inpaint": "D:\\Fooocus\\models\\inpaint",
    "path_controlnet": "D:\\Fooocus\\models\\controlnet",
    "path_clip_vision": "D:\\Fooocus\\models\\clip_vision",
    "path_fooocus_expansion": "D:\\Fooocus\\models\\prompt_expansion\\fooocus_expansion",
    "path_outputs": "D:\\Fooocus\\outputs",
    "default_model": "realisticStockPhoto_v10.safetensors",
    "default_refiner": "",
    "default_loras": [["lora_filename_1.safetensors", 0.5], ["lora_filename_2.safetensors", 0.5]],
    "default_cfg_scale": 3.0,
    "default_sampler": "dpmpp_2m",
    "default_scheduler": "karras",
    "default_negative_prompt": "low quality",
    "default_positive_prompt": "",
    "default_styles": [
        "Fooocus V2",
        "Fooocus Photograph",
        "Fooocus Negative"
    ]
}
```

Many other keys, formats, and examples are in `Fooocus\config_modification_tutorial.txt` (this file will be generated after the first launch).

Consider twice before you really change the config. If you find yourself breaking things, just delete `Fooocus\config.txt`. Fooocus will go back to default.

A safer way is just to try "run_anime.bat" or "run_realistic.bat" - they should already be good enough for different tasks.

~Note that `user_path_config.txt` is deprecated and will be removed soon.~ (Edit: it is already removed.)

### All CMD Flags

```
entry_with_update.py  [-h] [--listen [IP]] [--port PORT]
                      [--disable-header-check [ORIGIN]]
                      [--web-upload-size WEB_UPLOAD_SIZE]
                      [--hf-mirror HF_MIRROR]
                      [--external-working-path PATH [PATH ...]]
                      [--output-path OUTPUT_PATH]
                      [--temp-path TEMP_PATH] [--cache-path CACHE_PATH]
                      [--in-browser] [--disable-in-browser]
                      [--gpu-device-id DEVICE_ID]
                      [--async-cuda-allocation | --disable-async-cuda-allocation]
                      [--disable-attention-upcast]
                      [--all-in-fp32 | --all-in-fp16]
                      [--unet-in-bf16 | --unet-in-fp16 | --unet-in-fp8-e4m3fn | --unet-in-fp8-e5m2]
                      [--vae-in-fp16 | --vae-in-fp32 | --vae-in-bf16]
                      [--vae-in-cpu]
                      [--clip-in-fp8-e4m3fn | --clip-in-fp8-e5m2 | --clip-in-fp16 | --clip-in-fp32]
                      [--directml [DIRECTML_DEVICE]]
                      [--disable-ipex-hijack]
                      [--preview-option [none,auto,fast,taesd]]
                      [--attention-split | --attention-quad | --attention-pytorch]
                      [--disable-xformers]
                      [--always-gpu | --always-high-vram | --always-normal-vram | --always-low-vram | --always-no-vram | --always-cpu [CPU_NUM_THREADS]]
                      [--always-offload-from-vram]
                      [--pytorch-deterministic] [--disable-server-log]
                      [--debug-mode] [--is-windows-embedded-python]
                      [--disable-server-info] [--multi-user] [--share]
                      [--preset PRESET] [--disable-preset-selection]
                      [--language LANGUAGE]
                      [--disable-offload-from-vram] [--theme THEME]
                      [--disable-image-log] [--disable-analytics]
                      [--disable-metadata] [--disable-preset-download]
                      [--disable-enhance-output-sorting]
                      [--enable-auto-describe-image]
                      [--always-download-new-model]
                      [--rebuild-hash-cache [CPU_NUM_THREADS]]
```

## Inline Prompt Features

### Wildcards

Example prompt: `__color__ flower`

Processed for positive and negative prompt.

Selects a random wildcard from a predefined list of options, in this case the `wildcards/color.txt` file. 
The wildcard will be replaced with a random color (randomness based on seed). 
You can also disable randomness and process a wildcard file from top to bottom by enabling the checkbox `Read wildcards in order` in Developer Debug Mode.

Wildcards can be nested and combined, and multiple wildcards can be used in the same prompt (example see `wildcards/color_flower.txt`).

### Variant groups

Example prompt: `{red|blue|green} flower`

Processed for positive and negative prompt, with the same seed binding and the same `Read wildcards in order` behaviour as wildcards.

Picks one of the options in the braces. `{2$$a|b|c}` picks two, `{1-3$$a|b|c}` a range, `{2$$ and $$a|b|c}` uses a custom separator, `{a|}` may pick nothing. Groups nest, innermost first. See fork feature 21 for the full table.

### Array Processing

Example prompt: `[[red, green, blue]] flower`

Processed only for positive prompt.

Processes the array from left to right, generating a separate image for each element in the array. In this case 3 images would be generated, one for each color.
Increase the image number to 3 to generate all 3 variants.

Arrays can not be nested, but multiple arrays can be used in the same prompt.
Does support inline LoRAs as array elements!

### Inline LoRAs

Example prompt: `flower <lora:sunflowers:1.2>`

Processed only for positive prompt.

Applies a LoRA to the prompt. The LoRA file must be located in the `models/loras` directory.

## Advanced Features

[Click here to browse the advanced features.](https://github.com/lllyasviel/Fooocus/discussions/117)

## Forks

Below are some Forks to Fooocus:

| Fooocus' forks |
| - |
| [fenneishi/Fooocus-Control](https://github.com/fenneishi/Fooocus-Control) </br>[runew0lf/RuinedFooocus](https://github.com/runew0lf/RuinedFooocus) </br> [MoonRide303/Fooocus-MRE](https://github.com/MoonRide303/Fooocus-MRE) </br> [mashb1t/Fooocus](https://github.com/mashb1t/Fooocus) </br> and so on ... |

## Thanks

Many thanks to [twri](https://github.com/twri) and [3Diva](https://github.com/3Diva) and [Marc K3nt3L](https://github.com/K3nt3L) for creating additional SDXL styles available in Fooocus. 

The project starts from a mixture of [Stable Diffusion WebUI](https://github.com/AUTOMATIC1111/stable-diffusion-webui) and [ComfyUI](https://github.com/comfyanonymous/ComfyUI) codebases.

Also, thanks [daswer123](https://github.com/daswer123) for contributing the Canvas Zoom!

## Update Log

The log is [here](update_log.md).

## Localization/Translation/I18N

You can put json files in the `language` folder to translate the user interface.

For example, below is the content of `Fooocus/language/example.json`:

```json
{
  "Generate": "生成",
  "Input Image": "入力画像",
  "Advanced": "고급",
  "SAI 3D Model": "SAI 3D Modèle"
}
```

If you add `--language example` arg, Fooocus will read `Fooocus/language/example.json` to translate the UI.

For example, you can edit the ending line of Windows `run.bat` as

    .\python_embeded\python.exe -s Fooocus\entry_with_update.py --language example

Or `run_anime.bat` as

    .\python_embeded\python.exe -s Fooocus\entry_with_update.py --language example --preset anime

Or `run_realistic.bat` as

    .\python_embeded\python.exe -s Fooocus\entry_with_update.py --language example --preset realistic

For practical translation, you may create your own file like `Fooocus/language/jp.json` or `Fooocus/language/cn.json` and then use flag `--language jp` or `--language cn`. Apparently, these files do not exist now. **We need your help to create these files!**

Note that if no `--language` is given and at the same time `Fooocus/language/default.json` exists, Fooocus will always load `Fooocus/language/default.json` for translation. By default, the file `Fooocus/language/default.json` does not exist.
