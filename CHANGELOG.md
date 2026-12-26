# Changelog — Fooocus2025 (mikecastrodemaria fork)

This fork is based on [lllyasviel/Fooocus](https://github.com/lllyasviel/Fooocus) **v2.5.5**.
Only fork-specific changes are listed here — upstream history is available via `git log`.

## [crispz-sdxl 0.1.0] (unreleased): lot 4, install, update and boot check scripts

### Added
- `install.bat` / `install.sh`: Python (python_embeded, or a `.venv` with 3.10 / 3.11),
  torch (`TORCH_COMMAND` overrides the cu121 default, e.g. cu128 for an RTX 5090), the
  Fooocus requirements, `requirements_crispz.txt` (insightface 0.7.3 for the faces op, a
  warning and faces off when it fails), `config.txt` from `config-sample.txt`, then
  `czp doctor`. Idempotent.
- `update.bat` / `update.sh`: `update_check.py --guard` (custom-19, never over a modified
  file), `git pull --ff-only`, the requirements, the doctor. torch is left alone.
- `boot_check.bat` / `boot_check.sh`: the family boot check. GPU line, `czp doctor`, then
  the choice: Fooocus UI, crispz UI alone, both (Fooocus first, the crispz UI drives it once
  its endpoints answer), or open the crispz UI on an instance already up.
  `boot_check_rtx5090.*` stay the Fooocus tuning scripts.
- `Dockerfile`: `requirements_crispz.txt` installed (best effort, announced), `EXPOSE 7865 7866`.
- `tests/test_cz_scripts.py`: shell syntax, entry points, ASCII `.bat`, pins, Dockerfile.

### Notes
- Not run here: the Windows scripts (no cmd.exe) and a full install (no GPU). The first real
  pass is on Mike's machine: `install.bat`, then `boot_check.bat`.

## [crispz-sdxl 0.1.0] (unreleased): lot 3, the family UI and app.py

The Fooocus UI stays what `run.bat` starts; the crispz UI is a second app, `app.py`
(`run_crispz.bat` / `run_crispz.sh`), on `crispz.ui_port` (7866).

### Added
- `cz_ui.py`: the family tabs Text to Image / Edit or Image Prompt / Image to Image, refine,
  upscale / Inpaint, Outpaint / Faces, plus Settings; a shared right column with the
  checkpoint (SDXL list from caps), five LoRA slots and the Fooocus advanced knobs (styles,
  performance, guidance, sharpness, sampler, scheduler, refiner, refiner switch). Every
  callback is a plain function over values; the layout goes through the `gr` module it is
  given, so the whole UI is tested on CPU with a recording fake (Gradio 3.41.2 does not
  install on Python 3.13). Batches: a fixed seed gives seed, seed+1, ...; -1 gives random.
- `cz_backend.py`: `RemoteBackend` (the running Fooocus app through its hidden endpoints,
  one GPU one queue) and `LocalBackend` (cz_pipeline in this process, engine loaded on
  first use, or the fake engine). `choose()` probes the instance and falls back to the
  local engine, saying so on the console.
- `app.py`: `--remote URL`, `--local`, `--fake`, `--port`, `--listen`, `--share`,
  `--no-browser`; Fooocus flags pass through to `args_manager`. Standalone, it also binds
  the four protocol endpoints (crispz-dataset-studio and czp can target it).
- Pipeline extras (`cz_pipeline.EXTRA_FIELDS`): `styles`, `refiner`, `refiner_switch`,
  `performance`, `guidance`, `sharpness`, `sampler`, `scheduler`, `outpaint`, validated
  against the Fooocus lists (unknown value = code 2) and mapped onto the snapshot by name.
  `inpaint` with `outpaint` and no mask is the Fooocus outpaint; `caps.options` lists the
  choices and the defaults, `caps.extras` the field names.
- `crispz.ui_port` in `config-sample.txt`; `tests/test_cz_backend.py`, `tests/test_cz_ui.py`
  (specs, batches, extras, outpaint, faces, layout and wiring); 75 crispz tests on CPU.

### Notes
- Not run here: Gradio 3.41.2 itself (no wheel for the CPU test machine). The first real
  build is on Mike's machine: `run_crispz.bat --fake` builds the UI with placeholder
  images and no GPU; `run_crispz.bat` with `run.bat` already up drives the warm instance.

## [crispz-sdxl 0.1.0] (unreleased): lot 2, engine wrapper and protocol complete

Decisions (Mike, 2026-10-31): the Fooocus UI stays, `cli_caps` answers as `crispz-sdxl`.

### Added
- `cz_face.py`: `detect_faces`, `detect_faces_full` (box, mouth, score, 512-float normed
  embedding, biggest first) and `similarity`, on insightface `buffalo_l` (lazy import, CPU
  provider unless onnxruntime has CUDA). Fooocus2026 does not ship insightface: without it
  the error says `pip install insightface` and `caps.supports.faces` is false. The fake
  engine has a deterministic detector (one centred face, hashed embedding).
- Op `edit` (`cz_pipeline.validate_edit_spec`, `build_edit_args`): SDXL has no
  instruction pipeline, so an edit is an image to image pass. Without a mask: Vary (Strong)
  on the input with `denoise` (default 0.6) and the refs as Image Prompt; with a mask:
  inpaint of the white area with the main prompt. The result says `edit_mode`.
- Op `faces` (`cz_pipeline.run_faces`): `{input}` -> `{faces, count, width, height}`.
- `cz_protocol.bind_gradio(gr)`: the four hidden endpoints in the running app, out of the
  Gradio queue; `ROUTE` becomes `remote` and a spec's `model` is refused with a warning
  (custom-26 rule) unless `crispz.allow_model_switch` is set. `caps` carries `route`,
  `model_switch`, `faces_engine`, `edit_mode`.
- Real outputs in the family layout: the final Fooocus image is imported into
  `out/YYYY-MM-DD/{date}_{tag}_seed{seed}_{w}x{h}.png` with the crispz chunk, the Fooocus
  `parameters` chunk kept, the sidecar, then copied into the spec's `out_dir`
  (`cz_imageio.import_image`, `copy_to`). `crispz.keep_fooocus_outputs` (true) leaves the
  Fooocus file in `path_outputs` for `log.html` and the Asset Browser.
- Tests: `tests/test_cz_face.py` (fake detector, insightface mapping with a stub, missing
  package), `tests/test_cz_protocol.py` (edit img2img and masked, faces, remote route and
  model switch, `bind_gradio` wiring, Fooocus file import); 49 CPU tests with custom-26.

- `czp.bat` / `czp.sh` speak crispz-sdxl on both routes (2026-10-31, after Mike's first run
  answered `fooocus2026` with `route: local` and nothing said why): the local route goes
  through `cz_protocol.caps_dict()` and `cz_pipeline.generate()`, new commands `edit`,
  `faces` and `doctor`, a stderr line when no instance answers and czp falls back to its
  own process, relative paths of the spec resolved from the caller before any `chdir`.
- `cz_doctor.py` (`czp.bat doctor [--remote URL]`): a readable report, branch and commit of
  the app folder, Python and packages (torch, gradio, insightface, CUDA), the `crispz`
  config, and the instance at the URL: answers as crispz-sdxl, as the old `fooocus2026`
  (restart on the branch), as another crispz app, without endpoints, or not at all; each
  finding ends with what to do. Exit 0 only when the instance answers as crispz-sdxl.
- `cz_models.py`: `caps.models` and `caps.loras` list SDXL only. The Fooocus lists keep
  SD 1.5 checkpoints and every LoRA that is not Flux or SD3 (custom-8); on Mike's library
  the local route listed SD 1.5, SVD, an x4 upscaler, Flux, Qwen, Z-Image, Wan and Krea.
  Headers are read (no weights), the arch is cached by path and mtime in
  `crispz_arch_cache.json`, the hidden counts come back in `caps.hidden` and on the console.
- Tests: `tests/test_cz_models.py` (crafted headers, cache), `tests/test_cz_doctor.py`
  (fake instances: down, legacy, foreign, no endpoint, good), `tests/test_protocol.py`
  (local route as crispz-sdxl with the fake engine, edit and faces routing). 58 CPU tests.

### Changed
- `fooocus_protocol.py` run as a script registers itself as `fooocus_protocol` in
  `sys.modules`: `cz_pipeline` imported a second copy with its own `ProtocolError`, so a
  code 2 came out as 1 (seen on the first `czp.bat edit`).
- `webui.py`: the custom-26 pair is replaced by `cz_protocol.bind_gradio(gr)`;
  `fooocus_protocol.remote_caps` / `remote_run` stay for the `czp --local` route.
- `fooocus_protocol.probe_instance` accepts a `crispz-sdxl` answer whose
  `engine.tool` is `fooocus2026`, so `czp` and comics2crispz keep routing to the warm
  instance (test added).

### Notes
- The real engine path (torch, the 5090) is not run in the cloud: to validate on the
  machine, `czp.bat caps` must answer `crispz-sdxl`, then a `gen` spec with `out_dir`.
- Remaining for lot 3: `cz_ui.py` and `app.py`; lot 4 adds insightface to the install.

## [crispz-sdxl 0.1.0] (unreleased): lot 1, plan and skeleton of the crispz layer

crispz-sdxl is a member of the crispz family (crispz-klein, crispz-flux3, crispz-qwen-edit,
crispz-krea2, crispz-studio) whose engine is SDXL as this fork implements it. The Fooocus
engine under `modules/` does not change; a crispz layer sits on top. Plan, feature matrix,
lots and open questions: `FORK.md`.

### Added
- `cz_core.py`: tool identity (`crispz-sdxl`, `0.1.0`), the `crispz` block of `config.txt`
  (`out_dir`, `tag`, `port`, `fake_engine`, `keep_fooocus_ui`) read without importing
  `modules.config`, `CRISPZ_OUT_DIR` / `CRISPZ_FAKE_ENGINE` / `CRISPZ_CONFIG` overrides.
- `cz_imageio.py`: family output layout `out/YYYY-MM-DD/{date}_{tag}_seed{seed}_{w}x{h}.png`
  (collision suffix `_2`, `_3`), `crispz` PNG chunk, A1111 `parameters` chunk, `.json` sidecar.
- `cz_pipeline.py`: `generate(spec, op)` in the family call convention, over
  `fooocus_protocol.run()` (custom-26) and the Fooocus worker. `FakeWorker` answers the same
  worker contract with a PIL placeholder renderer when `CRISPZ_FAKE_ENGINE=1`: the protocol
  is testable on a CPU-only machine, no torch, no model, no download. Every fake render is
  announced on the console and in the result warnings. `gen`, `upscale`, `inpaint` run;
  `edit` and `faces` answer code 3 with the lot that brings them.
- `cz_protocol.py`: the four family endpoints `cli_caps`, `cli_gen`, `cli_edit`, `cli_faces`
  as handlers (bound to Gradio in lot 3). `cli_caps` answers tool `crispz-sdxl`, the engine
  (`fooocus2026` and its version), `supports` computed from what `cz_pipeline` really runs
  (`edit` and `faces` false until lot 2, `max_refs` from `default_controlnet_image_count`),
  `models` and `loras` from the Fooocus lists.
- `tests/test_cz_protocol.py`: caps, a `cli_gen` round trip through the fake engine (file
  name, size, chunk, sidecar, LoRA tag, partial model name, `out_dir` copy, collision),
  upscale and inpaint on the same endpoint, refusals with their codes, config precedence.
  14 tests, CPU only, pytest or unittest.
- `config-sample.txt` with the `crispz` and `cli_protocol` blocks; `/out/` ignored by git.

### Notes
- Nothing in `modules/`, `webui.py` or `fooocus_protocol.py` changes in this lot. The
  custom-26 endpoints keep answering as `fooocus2026`; how the two identities share one
  port is an open question in `FORK.md`.

## [custom-40] — 2026-10-13 — Batch input lives in the Upscale tab, the list replaces the drop zone

### Changed
- The **📁 Batch** accordion moves into the **Upscale or Variation** tab, under the method
  radio and before the Documentation link (folder path with Enter or **Scan folder**, name
  filter, sub-folders, file picker, source-name option).
- As soon as a batch is selected, **the list of files takes the place of the drop zone**
  ("Drop Image Here") in the Upscale or Variation tab and in the Enhance tab, with a
  **Clear batch** button to go back to a single image. The list says which settings apply
  to each image (the method on the right, or the Enhance settings).
- **Queue the batch** (stack without starting, then ▶ Run queue) and **Generate** or
  **+ Queue** (same, Generate starts the queue) all stack one Job Queue job per image with
  the settings of the active tab. On the tabs that do not take a batch (Image Prompt,
  Inpaint, Describe) they behave as before.
- The accordion spans the full width of the tab (folder + Scan on one row, filter and the
  two options on the next, file picker, status, Queue the batch / Clear batch).
- `modules.batch_input.list_html()` renders the block; `summarize()` takes the selection
  entries (the first build raised on them, so the list never replaced the drop zone);
  tests added. The wiring is checked against a real Gradio 3.41.2 server (scan, upload,
  clear) in the session.

## [custom-39] — 2026-10-13 — Batch input: one queue job per image of a folder

### Added
- **📁 Batch accordion** under the Input Image tabs: a folder path on the machine running
  Fooocus (**Scan folder**, optional name filter, sub-folders) or a multi-file picker from
  the browser. **Queue the batch** stacks one Job Queue job per image with the settings of
  the active tab, **Upscale or Variation** or **Enhance**, so the series gets the queue's
  order, Pause, Stop, Skip, restart survival and a Generate button that stays clickable.
- **Source-named outputs** (default, box *Name outputs after the source file*):
  `photo_12.jpg` gives `photo_12_upscaled.png` (`_vary`, `_enhanced`) in the dated output
  folder, `_2`, `_3` on collision. `modules.util.generate_temp_filename(stem=)`,
  `private_logger.log(stem=)` and `AsyncTask.output_stem` carry the name; nothing changes
  for ordinary generations.
- **Lazy file references**: a folder image is stored in the job as `{'__file__': path}`
  and decoded by the queue runner when the job starts, so a 200-image batch costs no RAM
  until its turn and the saved queue holds the path, not a copy. Missing or unreadable file
  at that moment = job skipped with a console line, the series continues. Files picked from
  the browser are decoded at once (Gradio temp files do not survive a restart).
- Seeds: Random = one seed per image, fixed = the same for the batch. The
  `job_queue.max_jobs` guard applies, with a message saying how many slots are free.
- Config block `batch_input`: `enabled` (true), `allowed_roots` ([] = any folder of this
  machine; otherwise the batch folder must be under one of them, for `--listen` on a
  shared network), `recursive` (false), `keep_name` (true).
- New `modules/batch_input.py` (standard library at import; numpy/PIL when an image is
  decoded), tests in `tests/test_batch_input.py` (scan order, filters, allowed roots,
  job building, codec round trip of the references, materialisation, naming).

### Notes
- Inpaint (a mask per image) and Image Prompt are not batched; Describe and Metadata
  neither. The accordion says so when another tab is active.

## [custom-38] — 2026-09-18 — Colab: Python 3.11 venv, Python 3.13 warning at boot

### Fixed
- **`fooocus_colab.ipynb`** failed at "Installing requirements" on Colab's Python 3.13:
  the pinned stack has no wheels for it (`onnxruntime==1.18.1` has none, `scipy`,
  `safetensors`, `pyyaml` fall back to source builds), and the start then died on
  `No module named 'supervision'`. The notebook now installs `uv`, creates a Python 3.11
  venv in `/content/venv` (`uv venv --python 3.11 --seed`) and runs the launcher with it,
  so torch 2.1.0+cu121, xformers 0.0.23 and every pinned requirement install as binary
  wheels, like on Windows. Checked with a dry-run resolution on Python 3.11.
- **`launch.py`**: on Python 3.13 or newer (without `TORCH_COMMAND` / `REQS_FILE`
  overrides) a warning says up front that the pinned requirements have no wheels for this
  version and points to Python 3.10 or 3.11, instead of a confusing crash later.
- Readme Colab section: the venv is the third difference with the upstream notebook.

## [custom-37] — 2026-09-16 — Colab notebook for the fork, pygit2 dropped

### Fixed
- **`fooocus_colab.ipynb`** cloned the upstream `lllyasviel/Fooocus` and started with
  `pip install pygit2==1.15.1`, which fails to build on Colab's Python 3.13. The
  notebook now clones this fork into `/content/Fooocus2026`, sets
  `FOOOCUS_AUTO_UPDATE=1` (non-interactive console) and starts
  `entry_with_update.py --share --always-high-vram`.
- **`pygit2` removed from `requirements_versions.txt`**: unused since the safe update at
  boot (custom-19) replaced the pygit2 + `reset --hard` auto-update, and its build
  failure on Python 3.13 made the "Installing requirements" step fail too.
- **Readme Colab section** rewritten for the fork: badge to this repository's notebook,
  the presets shipped in `presets/`, the two differences with the upstream notebook.
- `build_launcher.py`: the Windows launcher template is a raw string (no more
  `SyntaxWarning: invalid escape sequence '\p'` on Python 3.12+).

### Added
- **Hugging Face Space files** in `huggingface/`: a two-line Dockerfile that pulls the
  public CI image `ghcr.io/mikecastrodemaria/fooocus2026:edge` on port 7860, and the
  Space README with its front matter (`sdk: docker`, `app_port: 7860`). Readme section
  "Hugging Face Space" with the steps: create on CPU basic, then a paid GPU (T4 small
  minimum; ZeroGPU does not apply to a Docker Space), sleep time, optional persistent
  storage with `DATADIR=/data`.
- **`hf-cli` skill for AI agents** (Hugging Face CLI for AI Agents), generated with
  `hf skills add --claude` from huggingface_hub 1.31.0, committed in
  `.claude/skills/hf-cli/` (Claude Code, a real copy rather than the symlink the command
  creates, so Windows checkouts work) and `.agents/skills/hf-cli/` (other agents).
  `.gitignore` now ignores `.claude/*` except `.claude/skills/`.

## [custom-36] — 2026-09-16 — Ollama default endpoint is 127.0.0.1, not localhost

### Fixed
- **"Ollama unreachable at http://localhost:11434 (timed out)" while Ollama runs fine**
  (seen on a Pinokio install, Windows): Python resolves `localhost` to IPv6 `::1` first,
  Ollama listens on IPv4 `127.0.0.1` only, and on some Windows network stacks the IPv6
  attempt hangs until the timeout instead of being refused. PowerShell falls back to
  IPv4 silently, which is why `curl` worked. Every Ollama default (`omost.endpoint`,
  the fallback host of `ollama_describe` and `ollama_improve`, the Omost UI default)
  now says `http://127.0.0.1:11434`. A `localhost` value written in `config.txt` is left
  as is: change it to `127.0.0.1` if you hit the symptom.

### Notes
- Confirmed on the affected machine by setting `omost.endpoint` to 127.0.0.1 in
  `config.txt` before the code change. Guard test in `tests/test_ollama_describe.py`.

## [custom-35] — 2026-09-16 — Ollama calls ignore HTTP proxies

### Fixed
- **"Ollama unreachable at http://localhost:11434 (timed out)"** on a machine where an
  HTTP proxy is set in the environment (Pinokio, corporate networks): the Ollama
  transport used urllib's default opener, which obeys `HTTP_PROXY` / `HTTPS_PROXY`, so
  the call to localhost went to the proxy and expired. Ollama is local or on the LAN by
  nature, so `modules.ollama_describe._http` now uses an opener with an empty
  `ProxyHandler`: no proxy, ever, for Describe, Improve and Layout/Omost through this
  transport. No config needed.

### Notes
- Test: `test_a_proxy_in_the_environment_is_ignored` in `tests/test_ollama_describe.py`
  (fails on the previous code, passes now).

## [custom-34] — 2026-09-16 — Improve prompt keeps the input format (tags or prose)

### Added
- **Format detection for Improve prompt**: the positive prompt's format is detected in
  code, then stated to the model as an `INPUT FORMAT` block: a comma-separated tag list
  gets "answer as tags, short phrases, no sentences", prose gets "answer as one flowing
  paragraph, no tag list". Small models guess this badly on their own, above all with
  `{a|b|c}` groups or `__wildcards__` in the text, so the detection blanks the dynamic
  syntax first. Rule: sentence punctuation inside the text = prose; otherwise fragments
  of up to 4 words on average = tags, longer = prose. The negative prompt is always a
  list and gets no note.
- Order in the instruction: format, then the custom-29 syntax note, then the custom-31
  directives (which win on conflict: "in prose" typed in the panel overrides), then the
  prompt label.
- Config `ollama_improve.format`: `auto` (default), `tags`, `prose`, or `off` for the
  previous behaviour. The default positive instruction now says "keep the format of the
  input" instead of "keep it comma-separated where that reads naturally".

### Notes
- Tests: `TestFormatDetection` and `TestFormatNote` in `tests/test_ollama_improve.py`,
  plus an over-the-wire case.

## [custom-33] — 2026-09-16 — Exact face swap on every output (crispz-studio)

### Added
- **Settings → Global FaceSwap → Exact face swap on every output**: with the same face
  reference as custom-32, the real face is pasted on each final image through the Face
  swap action of an installed Extra plugin (crispz-studio: inswapper, occlusion mask,
  colour match, CodeFormer). Options: *Also save the image before the swap* and *Free the
  SDXL VRAM before each swap* (for small cards). Saved immediately, no restart.
- New `modules/exact_faceswap.py`: `maybe_swap()` is called by
  `async_worker.save_and_log` on the final array, **before** `private_logger.log()`, so
  metadata, the AI provenance and the watermark are applied to the swapped image. One
  CLI call per image (the family server only serves `/upscale`), temp files cleaned.
  `availability()` explains what is missing (plugin, face, venv), once per cause in the
  console; a plugin failure ("no face detected", venv problem) keeps the image as is.
- Config block `exact_faceswap` (`enabled`, `keep_original`, `offload_host`, `timeout`).
  `global_faceswap.write_config_block()` is now shared by both blocks.

### Notes
- Needs crispz-studio installed from Extra → Manager, with insightface + onnxruntime-gpu
  in its venv and `faceswap/inswapper_128.onnx` (custom-24). The status line under the
  checkbox says whether a swap can run right now.
- Tests: `tests/test_exact_faceswap.py` against a stub plugin (settings, availability,
  swap, failure, temp cleanup).

## [custom-32] — 2026-09-16 — Global FaceSwap: one face on every generation

### Added
- **Settings → 🪞 Global FaceSwap (every generation)**: a face reference, an on/off
  checkbox and the usual Stop At / Weight sliders. When on, the face is applied to
  **every** generation: text-to-image, Vary, Upscale, Inpaint and Enhance, without going
  through Input Image → Image Prompt. Saved immediately (config.txt block
  `global_faceswap` + `global_faceswap_face.png` next to config.txt), no restart.
- New `modules/global_faceswap.py`: `AsyncTask` calls `inject()` right after its Image
  Prompt tasks are built. A FaceSwap task (IP-Adapter face) is appended and the gates
  the worker checks are opened for the current tab: Input Image off → on with the tab
  set to Image Prompt; Vary/Upscale → the matching mixing flag; Inpaint → the other one;
  Enhance and the rest → the Vary one, enough to reach the control-net goal. It never
  turns on a Vary or an Inpaint the user did not ask for, and stale Image Prompt images
  are not revived unless the user had a mixing flag on themselves.

### Notes
- Same IP-Adapter FaceSwap as the Image Prompt type: the identity is approximate and it
  acts during diffusion, so *Upscale Fast* (no diffusion) is unchanged. The exact face is
  the crispz-studio Face swap plugin (custom-24); custom-33 will apply it to every output.
- Works for the Job Queue and the X/Y/Z Grid too (they build the same task).
- Tests: `tests/test_global_faceswap.py` (settings, face file, and the injection rules
  per tab).

## [custom-31] — 2026-09-16 — Improve prompt: directives panel and standard negative

### Added
- **Directives panel**: a small `▾` button next to each Improve button unfolds a panel
  under the prompts with a two-line text area and **✨ Improve with these directives**.
  What you type there is added to the default instruction for that call only (a
  `USER DIRECTIVES` block, after the custom-29 syntax note, before the prompt), for
  example "more cinematic, under 60 words, in French". The plain Improve buttons keep
  their one-click behaviour. **Close** folds the panel; `▾` toggles it.
- **Empty negative**: **Improve negative** on an empty box starts from a standard SDXL
  negative (lowres, bad anatomy, bad hands, watermark, text...) and lets the model expand
  and tidy it, directives included. If Ollama is unreachable, the standard negative is
  inserted as is and a warning says why. Overridable with `ollama_improve.default_negative`
  in `config.txt`.
- `modules.ollama_improve.improve(..., directives=)` and `default_negative()`.

### Notes
- Directives are per click and not saved: the box keeps its text for the session only.
- Tests: directive placement and blank handling, over-the-wire cases in
  `tests/test_ollama_improve.py`.

## [custom-30] — 2026-09-16 — Extra plugins: interrupted torch install detected

### Added
- **Preflight check before a plugin run** (`extra_plugins/envcheck.py`, standard library
  only): for a plugin whose manifest installs torch, the venv is inspected first. A
  `torch/` folder without its `torch-*.dist-info` is the signature of an interrupted
  wheel install (window closed, Restart UI or lost download during the 3 GB cu128 step):
  pip does not list it and `import torch` dies on a DLL error (`WinError 127` on
  `cudnn_cnn64_9.dll`). The Status box now says so and prints the manifest's own torch
  command to paste in a terminal (placeholders rendered), instead of a raw traceback.
  Also covers a missing venv and a torch that never got installed; a `reuse_python`
  venv (system site-packages) is trusted.
- **Hint after a failed run**: when the CLI fallback or the server log shows a torch DLL
  load error or `No module named 'torch'`, the Status gets a one-paragraph explanation
  (interrupted install, or a second CUDA/cuDNN copy earlier in the DLL search path) with
  the same repair command.
- **Refresh models** reports the same preflight message in the Status instead of
  silently emptying the dropdown.

### Notes
- Plugin update (custom-20) never replays the torch step by design; the message is the
  way out, not an automatic reinstall.
- Tests: `tests/test_extra_envcheck.py` (venv layouts Windows and posix, states, manifest
  step detection, rendered command, failure hints).

## [custom-29] — 2026-09-16 — {a|b|c} variant groups in prompts

### Added
- **Dynamic-prompts brace syntax** in the positive prompt, the negative prompt and the
  extra prompts, next to the existing `__wildcards__`: `{shy|sad|smile}` picks one option
  per image, `{smile|}` may pick nothing, `{2$$a|b|c}` picks two distinct options joined
  with `, `, `{1-3$$a|b|c}` a range, `{2$$ and $$a|b|c}` a custom separator. Groups nest
  (`{a|{b|c}}`, innermost first) and can sit inside a wildcard file line.
- Same rules as wildcards: the pick is bound to the image seed (reproducible), and
  **Read wildcards in order** walks the options top to bottom, one per image.
- New `modules/prompt_variants.py` (standard library only), called from
  `modules.util.apply_wildcards` before the wildcard files, so a `__wildcard__` inside an
  option that is not picked is never expanded.
- **Improve prompt (custom-28)** still sends the raw text, but when it contains a variant
  group or a wildcard placeholder the instruction gains a note explaining the syntax and
  asking the model to keep every group and placeholder verbatim. If the model drops them
  anyway, a console line says so.

### Notes
- A group is only expanded when it contains `|` or a `N$$` prefix: `{prompt}` (style
  placeholder) and an unclosed `{a|b` stay as written. Plain prompts make no random call,
  so seeds of existing prompts are unchanged.
- Tests: `tests/test_prompt_variants.py`, plus syntax-note cases in
  `tests/test_ollama_improve.py`.

## [custom-28] — 2026-09-14 — Improve prompt (Ollama)

### Added
- Two **✨ Improve** buttons under the prompt column — one for the positive prompt, one
  for the negative. Each sends the current text to a local text LLM (Ollama) and replaces
  it with a better version: the positive prompt is made more vivid and detailed while
  keeping its subject and intent; the negative prompt is expanded and tidied into a fuller
  comma-separated list of defects to avoid, keeping every term already present.
- New `modules/ollama_improve.py`, reusing the Describe (custom-25) Ollama transport and
  endpoint (`_http`, `endpoint`, `OllamaError`, `strip_thinking`) so both features share
  one server. Text-only rewrite (no vision model needed); with no model set it picks the
  first installed Ollama model.
- Config block `ollama_improve` (`enabled`, `endpoint`, `model`, `timeout`, `temperature`,
  `keep_alive`) with getter `modules.config.ollama_improve_setting`. `enabled: false` hides
  the buttons; an empty `endpoint` reuses the Describe/Omost host.

### Notes
- Fails cleanly: if Ollama is down or has no model, a `gr.Warning` explains it and the
  prompt is left unchanged — never a crash, never an emptied box.
- Tests: `tests/test_ollama_improve.py` (fake Ollama server, standard library only).

## [custom-27] — 2026-09-14 — English UI strings

### Changed
- **Job Queue & X/Y/Z Grid panel**: help text, queue status ("Queue empty.",
  "N job(s) pending, queue processing. Job running."), "Pending jobs", the
  "X/Y/Z Grid" accordion ("X axis", "X values", "Z axis (one sheet per value)",
  "Build grid in queue") and the `[JobQueue]` / `[XYZ]` / `[xyz-cli]` console
  messages are now in English, as are the grid validation errors.
- **X/Y/Z axis choice**: the empty axis is now shown as `(none)`. `(aucun)` is
  still accepted as input (older saved values, LoRA name axis).
- **Extra plugins**: the Manager tab (Install, Environment, Base Python, Force,
  Install log, Updates, Check, Update, Update log), install / update logs,
  plugin update status, server and manifest error messages are in English.
- **Boot update check** (`[Update]` console): status report and the question,
  now `[Update] Update now? [y/N] (N in 20 s)`. `o` / `oui` are still accepted.
- Preset save messages, `[Boot]`, `[TagAC]` and `[Provenance]` console messages are in English.

### Notes
- Code comments, docstrings and older CHANGELOG entries remain in French for now.

## [custom-26] — 2026-09-14 — Protocole CLI de la famille crispz : Fooocus2026 moteur SDXL

### Added
- **`czp.bat` / `czp.sh`** : le protocole CLI v1 de la famille crispz
  (`comics2crispz/docs/CLI_PROTOCOL.md`). Une spec JSON en entree, **une ligne JSON**
  en sortie, codes 0 ok / 1 erreur / 2 spec invalide / 3 non supporte / 4 pas de
  route. Commandes `caps`, `gen`, `upscale`, `inpaint` ; `edit` repond 3 (Fooocus
  n'a pas de pipeline d'edition par instruction). Fooocus2026 devient un moteur de
  la famille : comics2crispz, un script de nuit ou un agent le pilotent comme
  crispz-studio, sans connaitre l'outil qui genere.
- **Routage** : `czp` sonde l'instance Fooocus qui tourne (`cli_protocol.instance_url`,
  defaut `http://127.0.0.1:7865`) par ses **endpoints caches** `cli_caps` / `cli_gen`
  et y execute la spec, dans le thread worker, derriere les rendus de l'utilisateur.
  Sans instance, execution dans le process `czp` (charge le backend comme
  `xyz_cli.py`). `--remote URL` force une instance (exit 4 si elle ne repond pas),
  `--local` force le process.
- **Correspondance** : `gen` = txt2img SDXL ; `width`/`height` -> resolution exacte ;
  `steps` -> overwrite ; `loras` et balises `<lora:...>` du prompt -> slots LoRA
  (resolution floue, comme la grille X/Y/Z ; introuvable = exit 2) ; `refs` -> Image
  Prompt (IP-Adapter), 4 au plus ; `detail_faces` / `detail_hands` -> Enhance
  (masques `face` / `hand`, reglages du mode Improve Detail). `upscale` : facteur 1 =
  Vary (force = `denoise`), 1.5 / 2 = Upscale Fooocus, `denoise` 0 en 2x = Upscale
  Fast ; tout autre facteur = exit 2. `inpaint` : masque blanc = a redessiner,
  `denoise` = force, prompt **local** a la zone.

### Changed
- `xyz_cli.py` delegue son snapshot de ctrls a **`modules/task_args.py`**, partage
  avec le protocole : l'ordre fragile des ctrls de `AsyncTask` n'est plus recopie
  qu'a un seul endroit. Verifie a l'identique sur les 162 ctrls avant / apres.

### Notes
- **L'identite de l'outil qui repond est verifiee** : une autre app sur le port
  (crispz-studio, Gradio 5) n'est jamais prise pour Fooocus.
- Sur la route distante, `model` est **refuse avec un avertissement** : on ne change
  jamais le checkpoint de l'instance de l'utilisateur sous ses pieds (protocole §7).
- `seed_used` est toujours la seed concrete ; `-1` est tire avant la generation.
- Chaque snapshot est valide par un `AsyncTask` a blanc avant d'etre enfile : une
  derive d'ordre des ctrls donne une erreur, jamais une image fausse.
- Les chemins relatifs d'une spec sont resolus depuis le dossier de l'appelant
  (`czp.bat` fait un `cd`). Specs avec BOM UTF-8 (PowerShell) acceptees.
- comics2crispz : declarer le moteur avec son chemin `czp` seulement
  (`"engines": {"fooocus2026": {"czp": "D:/Github/Fooocus2026/czp.bat"}}`) ; le czp
  route lui-meme vers l'instance chaude. Pas d'`url` : l'appel direct de
  comics2crispz vise l'API Gradio 4/5.
- `supports.faces` est faux : comics2crispz place alors les bulles sans detection
  de visage.

### Files
- `fooocus_protocol.py` : **nouveau** (validation, correspondance, routes, endpoints).
- `czp.bat`, `czp.sh` : **nouveaux**.
- `modules/task_args.py` : **nouveau** (snapshot + index memorises a la construction).
- `xyz_cli.py` : `build_base_args` delegue a `task_args`.
- `webui.py` : endpoints caches `cli_caps` / `cli_gen`.
- `modules/config.py` : bloc `cli_protocol` (`instance_url`).
- `tests/test_protocol.py` : **nouveau** (validation, route distante contre un faux
  Fooocus Gradio 3, outil usurpateur refuse, correspondance vers le snapshot).

## [custom-25] — 2026-09-14 — Describe via un modele vision Ollama

### Added
- **Methode `Ollama vision (prose)`** dans l'onglet Describe, a cote de
  *Photograph* (BLIP) et *Art/Anime* (WD14). Un modele vision local ecrit un
  **prompt redige** qui reconstruit l'image, dans le style choisi : *Prompt
  (prose)*, *Prompt (tags)*, *Photo (technical)*, *Art & style*, *Composition &
  layout*, *Character sheet*, *Text & typography*, *Dataset paragraph*, *Short
  caption* ; longueur *Short* a *Very long* (60 a 300 mots).
- Choix du modele vision avec **Detect** : la liste vient de la capacite `vision`
  que rapporte Ollama (`/api/show`), repli sur les noms clairement multimodaux ;
  vide = premier modele detecte.
- Nettoyage deterministe de la reponse : monologue des modeles de raisonnement
  retire (`<think>`), phrases qui enoncent une absence retirees ("No text is
  visible" peut faire *apparaitre* du texte), hesitations reecrites ("appears to
  be" -> "is").
- Bloc de config `ollama_describe` : `endpoint`, `model`, `style`, `length`,
  `timeout`, `temperature`, `keep_alive`.

### Notes
- Porte de crispz-klein 1.36. Mesure faite la-bas (Agents-A1-4B et muse-glimmer,
  trois images de prompt connu, chaque description regeneree a seed fixe) : sans le
  medium, un portrait au crayon revenait en photo ; demander l'epoque fait passer la
  fidelite du portrait de 0,54 a 0,65-0,66. Les consignes sont reprises telles
  quelles, en anglais.
- `endpoint` vide = l'hote de `omost.endpoint` : un Ollama deja configure pour
  Layout/Omost sert aussi Describe, sans rien regler.
- Aucun style Fooocus n'est ajoute par cette methode : les consignes demandent deja
  medium, eclairage et palette.
- Ollama arrete ou modele absent : erreur explicite (commande `ollama pull` a
  lancer) si c'etait la seule methode cochee ; avertissement sinon, les autres
  descriptions sont gardees. Un modele sans raisonnement qui refuse `think` est
  rappele sans ce champ.
- L'auto-describe (`--enable-auto-describe-image`) utilise le style, la longueur et
  le modele de `config.txt`.

### Files
- `modules/ollama_describe.py` : **nouveau** (styles, consigne, appel /api/generate,
  detection des modeles vision, nettoyage).
- `modules/flags.py` : `describe_type_ollama`.
- `modules/config.py` : bloc `ollama_describe` (endpoint derive de Omost).
- `webui.py` : panneau Ollama de l'onglet Describe (style, longueur, modele, Detect),
  `trigger_describe`.
- `tests/test_ollama_describe.py` : **nouveau** (faux serveur Ollama : consigne,
  image bornee a 1024 px, rejeu sans `think`, modele manquant, Ollama arrete,
  reponse faite uniquement de raisonnement).

## [custom-24] — 2026-09-14 — Plugins Extra : plusieurs actions par plugin (Face swap exact)

### Added
- **Bloc `actions` optionnel dans `fooocus_extra.json`** : un plugin peut exposer
  plusieurs operations. Chaque action a son libelle, ses `params` (sous-ensemble de
  ceux du manifeste), ses flags CLI (`args`) et ses **images supplementaires**
  (`image_params` : une image chargee dans l'onglet devient `--flag <chemin>`).
  L'onglet du plugin montre alors un sous-onglet par action.
- **Premier usage : Face swap exact** avec crispz-studio installe comme plugin.
  Action *Face swap* avec une entree *Source face*, qui appelle
  `app.py --faceswap-only --faceswap-src ...` : masque d'occlusion (XSeg), masque de
  regions du visage (BiSeNet), harmonisation couleur, restauration CodeFormer.
  C'est le **complement** du FaceSwap natif de Fooocus : l'IP-Adapter face injecte une
  identite *approximative* pendant la diffusion et ne s'applique pas a une image
  existante ; le swap exact reprend le *vrai* visage sur n'importe quelle image.

### Changed
- Le dossier ESRGAN et *Refresh models* n'apparaissent que pour une action qui
  utilise le parametre modele ; le mode serveur seulement pour une action qu'il sait
  servir (`/upscale`).
- Les reglages memorises sont fusionnes entre actions : lancer un Face swap n'efface
  plus les parametres d'Upscale sauvegardes.

### Notes
- **Retrocompatible** : un manifeste sans `actions` donne exactement l'onglet
  d'avant (une action Upscale, tous les params, mode serveur autorise).
- Une action avec `args` ou `image_params` ne passe pas par le serveur par defaut
  (`server: true` pour forcer).
- Validation a l'enregistrement du plugin : id unique, label, params connus,
  `image_params` avec `key` et `arg`.
- Le Face swap exige insightface + onnxruntime-gpu dans le venv du plugin et
  `faceswap/inswapper_128.onnx` ; sinon crispz-studio sort en code 1 avec la cause,
  affichee dans le statut.

### Files
- `extra_plugins/manifest.py` : `actions()`, validation du bloc.
- `extra_plugins/runner.py` : `build_upscale_command(extra_args=, image_args=)`.
- `extra_plugins/ui.py` : `_build_action` (un sous-onglet par action, images
  supplementaires, params filtres), reglages fusionnes.
- `extra_plugins/INTEGRATION.md` : schema des actions.
- `tests/test_extra_plugins_actions.py` : **nouveau** (normalisation, refus, commande,
  manifeste reel de crispz-studio, construction de l'onglet sous Gradio 3.41).
- Depot crispz-studio : `--faceswap-only` et le bloc `actions` de son manifeste.

## [custom-23] — 2026-09-14 — Provenance IA des images (EU AI Act, article 50)

### Added
- **Chaque image enregistree declare qu'elle est generee par IA**, dans un format
  lisible par machine : paquet XMP avec la propriete IPTC standard
  `Iptc4xmpExt:DigitalSourceType = trainedAlgorithmicMedia` et `xmp:CreatorTool`
  (`Fooocus2026 <version>`). PNG : chunk iTXt `XML:com.adobe.xmp` + un tEXt lisible
  `ai_provenance`. JPEG : segment APP1 XMP insere apres JFIF/EXIF (Pillow 10 ne sait
  pas l'ecrire lui-meme). WEBP : chunk XMP natif. Les planches X/Y/Z aussi.
- La declaration est ecrite **meme quand la sauvegarde des parametres est coupee**
  (`--disable-metadata`, case decochee) : elle ne contient **aucun prompt ni
  parametre**, seulement le fait qu'une IA a produit l'image et l'outil.
- **Filigrane invisible TrustMark** (Adobe, open source) en option :
  `provenance.watermark: true` + `pip install trustmark`, calcule sur CPU pour
  laisser le GPU a la generation, payload `provenance.watermark_id` (9 caracteres
  ASCII). Paquet absent : un message une fois, l'image est enregistree avec la
  declaration XMP, jamais d'echec de sauvegarde.
- **Onglet Metadata** : section `provenance` dans le JSON : declaration IPTC
  trouvee ou non, outil createur, manifeste C2PA (si `c2pa-python` est installe),
  filigrane TrustMark (si `trustmark` est installe).

### Notes
- Fooocus n'ecrivait aucune declaration IA : les parametres de generation
  (quand ils sont sauves) decrivent le *comment*, pas le fait qu'une IA a produit
  l'image. L'article 50(2) de l'AI Act vise precisement ce marquage lisible par
  machine.
- **L'absence de marque ne prouve rien** (image d'un autre outil, metadonnees
  retirees par un site, recompression) : l'onglet Metadata ne dit jamais
  "authentique" ni "pas IA", et le rappelle a chaque lecture.
- Porte de crispz-studio (`cz_provenance.py` : TrustMark + lecture C2PA),
  complete par l'ecriture de la declaration IPTC.
- `provenance.enabled: false` coupe tout (declaration et filigrane).

### Files
- `modules/provenance.py` : **nouveau** (xmp_packet, add_to_pnginfo, inject_jpeg_xmp,
  webp_save_kwargs, maybe_watermark, describe).
- `modules/private_logger.py` : declaration + filigrane a l'enregistrement.
- `modules/xyz_grid.py` : declaration sur les planches.
- `modules/config.py` : bloc `provenance` (enabled, watermark, watermark_id).
- `webui.py` : section `provenance` dans l'onglet Metadata.
- `tests/test_provenance.py` : **nouveau** (PNG avec parametres intacts, JPEG avec
  EXIF Fooocus intact et segment idempotent, WEBP, image non marquee jamais dite
  authentique, filigrane jamais bloquant).

## [custom-22] — 2026-09-14 — CivitAI : chercher et telecharger un modele

### Added
- **Recherche CivitAI par nom** (Advanced → CivitAI Model Settings → *Search &
  download from CivitAI*) : LoRA, checkpoint ou embedding, une entree par
  **version** (les versions d'une meme page visent souvent des bases
  differentes). La base choisie (SDXL 1.0 par defaut, Pony, Illustrious, NoobAI,
  SD 1.5) remonte en tete sans exclure le reste. NSFW exclu par defaut, y compris
  pour l'apercu.
- **Compatibilite annoncee avant le telechargement**, calee sur le filtre
  d'architecture du fork (custom-10) : ⛔ architecture que Fooocus masque de ses
  listes (Flux, SD3...), ⚠ SD 1.x (refiner ou LoRA SD 1.5 seulement). Sans ce
  marquage, un LoRA Flux se telechargeait puis n'apparaissait nulle part.
- **Telechargement verifie** dans le premier dossier de modeles du type
  (`path_loras`, `path_checkpoints`, `path_embeddings`) : stream vers un `.part`,
  SHA256 calcule pendant le telechargement et compare a celui publie par CivitAI
  (mismatch = fichier supprime, jamais de modele corrompu silencieux), renommage
  final, **jamais d'ecrasement** d'un fichier existant. Barre de progression.
- Apres le telechargement, les listes de modeles et de LoRA se rafraichissent
  (meme chemin que *Refresh All Files*), l'apercu est recupere pour l'Asset Browser
  quand il est actif, et les trigger words sont affiches.
- Le hash du fichier telecharge est mis en cache : *Fetch CivitAI Settings* ne
  relit pas plusieurs Go pour le recalculer.
- **Rangement dans la bibliotheque** : menu *Save into* pre-rempli avec un
  sous-dossier EXISTANT deduit de la base (`_SDXL_1_0`, `_Pony`, `_Illustrous`,
  `SD_1.5`... noms compares sans casse ni ponctuation, `sd` ne prend jamais `sdxl`)
  puis de la categorie d'apres les tags CivitAI (`style`, `actor`, `helper`,
  `accelerator`, `slider`...) ; un modele NSFW va dans `.nsfw` / `.nsfw_style`.
  Base sans dossier -> `Other` s'il existe, sinon la racine. On peut choisir un
  autre dossier ou en taper un nouveau (cree, jamais hors du dossier de modeles).
  Aucun dossier de categorie n'est cree d'office.
- Un fichier du meme nom deja range **ailleurs** dans l'arborescence n'est pas
  retelecharge (pas de doublon).
- **Compatible architectures only by default**: the search sends CivitAI a
  `baseModels` filter limited to what Fooocus can load (SD 1.4/1.5 incl.
  LCM/Hyper, SDXL 0.9/1.0 incl. Lightning/Turbo/Hyper/Distilled, Pony,
  Illustrious, NoobAI), and drops any other version client-side as well. An
  "ink style" search used to return 8 Flux versions out of 25. *Show other
  architectures* lists everything again, flagged ⛔.

### Fixed
- Pony V7 (AuraFlow, not SDXL) was reported as SDXL-compatible because its name
  contains "pony"; it is now flagged ⛔.
- La recuperation de l'apercu apres telechargement cherchait le modele par son
  seul nom : elle echouait des qu'il etait range dans un sous-dossier.

### Notes
- Porte de crispz (`cz_civitai.search_loras` / `download_model_file`).
- Fichier reserve aux comptes : HTTP 401/403 sans cle API -> message qui renvoie
  vers la cle a sauver dans le meme panneau.
- Un embedding telecharge apparait apres *Refresh* du panneau Embeddings.

### Files
- `modules/civitai_api.py` : `search_models`, `base_model_support`, `candidate_label`,
  `download_model_file`.
- `webui.py` : accordeon *Search & download from CivitAI* et son cablage.
- `tests/test_civitai_search.py` : **nouveau** (reponse /models factice, vrai serveur
  HTTP local pour le telechargement).

## [custom-21] — 2026-09-14 — File d'attente persistante + Pause douce

### Added
- **La file survit a un redemarrage et a un crash.** Elle est ecrite dans
  `cache/job_queue/queue.json` a chaque ajout / retrait / deplacement / vidage et
  apres chaque job. Au demarrage, elle est rechargee **en attente** : rien ne
  repart tout seul, `Run queue` reprend. Le README annoncait cette persistance
  pour une v2 ; une serie de nuit perdue a cause d'un Restart UI ou d'une coupure
  etait le pire scenario (porte de crispz-studio).
- Les **images d'entree** des snapshots (Upscale / Vary, inpaint image + masque,
  image prompts, Enhance) sont stockees a part dans `cache/job_queue/assets/`,
  PNG sans perte (uint8) ou `.npy` (le reste), **dedupliquees par empreinte** ;
  les fichiers qui ne sont plus references sont supprimes a la sauvegarde.
- Les **groupes X/Y/Z** en cours sont persistes avec leurs cases deja rendues : la
  planche s'assemble quand la serie reprend apres un redemarrage.
- **Bouton ⏸ Pause** : le job en cours se termine proprement, puis la file se
  suspend. Stop reste l'arret immediat.
- Au chargement de la page, le compteur `+ Queue (n)`, la liste et le statut
  refletent la file restauree.
- Cles `job_queue.persist` (defaut `true`) et `job_queue.persist_path` (defaut
  vide = `cache/job_queue`).

### Fixed
- **Un Stop perdait le job interrompu.** Le runner retirait le job de la file
  *avant* de l'executer : interrompu, il avait disparu, seuls les suivants
  attendaient. Il reste desormais en tete de file (marque `▶` pendant son
  execution) et repart **entier** a la reprise. Meme chose si l'onglet est ferme
  ou Reconnect clique en plein job. Un job retire par l'utilisateur pendant son
  execution n'est pas re-ajoute.
- **Statut fige apres le dernier job** (« 1 job(s) en attente, file en cours de
  traitement. Job en cours. » alors que tout etait fini) : le dernier etat pousse
  a l'UI datait d'avant la sortie du job de la file, et le runner en veille ne
  rafraichissait plus rien. Le panneau est mis a jour des la fin de chaque job.

### Notes
- **Garde-fou de version** : chaque snapshot est un vecteur de ctrls positionnel.
  Si Fooocus a change entre deux sessions (nombre de ctrls different), les jobs
  concernes ne sont **pas** rejoues avec des arguments decales : ils sont ecartes
  et copies dans `queue.json.rejected-<date>` avec la raison. Un fichier illisible
  est mis de cote en `queue.json.bad-<date>`, jamais efface.
- Un job interrompu puis rejoue entier peut regenerer des images deja ecrites par
  l'execution interrompue (batch de plusieurs images).
- Un ctrl sans representation sur disque laisse le job en memoire seulement, avec
  un avertissement console ; les autres jobs sont sauves.
- `job_queue.max_jobs` s'applique aussi a la restauration.

### Files
- `modules/job_queue.py` : `start_next` / `finish` (le job reste en file jusqu'a sa
  fin), `request_pause` / `consume_pause_request`, persistance (`configure_persistence`,
  `save`, `load`, codec ndarray / PIL / tuple / dict).
- `modules/xyz_grid.py` : `export_groups` / `import_groups`.
- `modules/config.py` : cles `persist`, `persist_path`.
- `webui.py` : `queue_runner` (start_next / finish / pause), bouton Pause, chargement
  de la file au demarrage, rafraichissement du panneau au chargement de la page.
- `tests/test_job_queue_persist.py` : **nouveau**.

## [custom-20] — 2026-09-14 — Plugins Extra : mise a jour et mode serveur

### Added
- **Mettre a jour un plugin installe** depuis le Gestionnaire (section *Mises a
  jour*) : **Verifier** liste les commits disponibles, **Mettre a jour** les
  applique en avance rapide. Jusqu'ici le Manager savait cloner, pas mettre a
  jour : le crispz installe etait reste a `d0f89f8`, 4 commits derriere
  `origin` (dont le correctif de lenteur Blackwell, VAE garde en bf16, et
  l'auto-tile du refine 4K).
- Meme garde que la mise a jour de Fooocus (custom-19) : refus si un commit
  touche un fichier modifie dans le plugin, s'il ajoute un chemin present hors
  de git, ou si la branche a diverge. Rien n'est touche dans ces cas.
- Les **dependances ne sont reinstallees que si leur fichier change** : seules les
  etapes `... -r <fichier>` de la strategie d'environnement sont rejouees (ni
  creation de venv, ni torch), et seulement quand le fichier a bouge. Case
  *Reinstaller les dependances* pour forcer.
- **Post-deps steps replayed on update**: a manifest step marked
  `"rerun_with_deps": true` runs right after the `-r` steps whenever they were
  replayed. It is the place for a fix applied after `pip -r` that dependency
  resolution undoes every time: crispz pins `pillow==12.3.0` with `--no-deps`,
  which gradio's `pillow<12` bound pulled back down to 10.4 on the first real
  plugin update.
- La strategie choisie a l'install (`fresh_venv` / `reuse_python` + Python de
  base) est memorisee pour etre rejouee a l'identique.
- **Mode serveur** : quand le manifeste declare un bloc `server` (crispz et toute
  la famille : `app.py --serve`), l'onglet du plugin propose *Server mode* (actif
  par defaut). Le serveur est lance au premier Upscale et garde le modele charge :
  plus de rechargement a chaque appel (66 s a froid contre 46 s a chaud mesures en
  2K sur RTX 5090, brief crispz tache D, jamais branchee jusqu'ici).
- **Liberation VRAM** : au debut de chaque generation Fooocus, les serveurs qui
  tiennent un modele recoivent `POST /unload`. Le process reste, la VRAM revient a
  SDXL. No-op instantane sans serveur.
- Bouton **Stop server** par plugin ; les serveurs sont arretes a la sortie de
  Fooocus, au Restart UI et avant la mise a jour du plugin.

### Changed
- Le statut d'un Upscale dit la voie prise : `via server ..., warm model` ou
  `model loaded on this call`, avec les temps ESRGAN / refine du serveur.
- Le Gestionnaire affiche le commit installe de chaque plugin.

### Notes
- **Degradation annoncee, jamais silencieuse** : si le serveur ne demarre pas
  (fastapi absent du venv, port pris, crash), le statut commence par
  `Server mode unavailable, CLI fallback: ...` avec la fin du journal serveur, et
  l'Upscale passe en CLI comme avant.
- Un serveur deja actif sur le port (lance a la main) est reutilise, jamais tue.
- Le `--esrgan-dir` est fige au lancement du serveur : changer de dossier ESRGAN
  relance le serveur.
- Journal serveur : `extra_plugins/outputs/<id>/<id>_server.log`.
- Famille crispz : les manifestes de crispz-studio, crispz-klein, crispz-krea,
  crispz-krea2 et crispz-qwen-edit portaient tous `id: "crispz"` et
  `repo: .../crispz` (copie non adaptee). Installes cote a cote, ils se seraient
  ecrases dans le registre et les reglages. Corriges dans chaque depot (id, nom,
  version, description, repo).

### Files
- `extra_plugins/server.py` : **nouveau** (ensure / upscale / release_vram_all / stop).
- `extra_plugins/installer.py` : `update_status`, `format_status`, `update_plugin`,
  `current_commit`.
- `extra_plugins/runner.py` : `build_server_payload`.
- `extra_plugins/settings.py` : `set_plugin(**extra)` (server_mode, install).
- `extra_plugins/ui.py` : case Server mode + Stop server, section Mises a jour,
  commit dans la liste des plugins, strategie d'install memorisee.
- `webui.py` : `execute_task_streaming` appelle `release_vram_all()`.
- `extra_plugins/INTEGRATION.md` : mise a jour, mode serveur, hook VRAM.
- `tests/test_extra_plugins.py` : **nouveau**, 14 tests (faux serveur HTTP ; vrais
  depots git en clone `--depth 1` comme a l'install).

## [custom-19] — 2026-09-14 — Mise a jour au demarrage : proposee, jamais par-dessus le travail local

### Fixed
- **L'auto-update du demarrage pouvait ecraser du travail local sans un mot.**
  `entry_with_update.py` (herite de Fooocus) faisait un fetch pygit2 puis, des
  qu'une avance rapide etait possible, `checkout_tree` + `reset --hard` sur la
  branche distante. Un fichier suivi modifie ici (webui.py retouche, un preset,
  un `.bat`) etait remis a l'etat GitHub au lancement suivant un push. Le seul
  cas refuse etait la branche divergente, et encore avec un message trompeur
  ("Update failed - Did you modify any file?") suivi de... "Update succeeded.".

### Changed
- La mise a jour est desormais **proposee** ([o/N], N par defaut au bout de 20 s)
  et seulement quand elle est **sure** : aucun commit a recuperer ne touche un
  fichier modifie ici, n'ajoute un chemin deja present hors de git (git
  l'ecraserait sans rien dire, ex. `run_quality_rtx5090_lan.bat` local), et la
  branche n'a pas diverge. Sinon la console dit pourquoi, fichier par fichier, et
  rien n'est touche.
- L'application passe par `git merge --ff-only @{u}`, **jamais par un reset** :
  git conserve les modifications locales des fichiers que la mise a jour ne
  touche pas.
- Les commits a recuperer sont listes avant la question (8 au plus).

### Added
- `update_check.py` : porte de crispz (`_update_check.py`, crispz-klein 1.35.0).
  Bibliotheque standard + git CLI seulement, tourne avant `launch.py`.
- Variables d'environnement : `FOOOCUS_NO_UPDATE_CHECK=1` (ne rien chercher),
  `FOOOCUS_AUTO_UPDATE=1` (appliquer sans demander une mise a jour **sure** :
  Colab, service), `FOOOCUS_UPDATE_TIMEOUT` (delai du fetch et de la question).
- `python update_check.py` (diagnostic, codes 0/10/11) et `--guard` (0 = avance
  rapide possible, 11 = bloquee) pour un script de mise a jour maison.

### Notes
- Console non interactive (sortie redirigee, Colab) : aucune question, aucune
  mise a jour, sauf `FOOOCUS_AUTO_UPDATE=1`.
- GitHub injoignable ou git absent : le demarrage continue tel quel, jamais bloque.
- `FOOOCUS_AUTO_UPDATE=1` n'applique jamais une mise a jour bloquee.

### Files
- `update_check.py` : **nouveau** (assess / apply / ask / boot).
- `entry_with_update.py` : appelle `update_check.boot()` a la place de pygit2.
- `tests/test_update_check.py` : **nouveau**, 16 tests sur de vrais depots git
  temporaires (un depot nu joue GitHub), dont l'avance rapide qui conserve un
  fichier modifie la ou l'ancien `reset --hard` l'aurait ecrase.

## [custom-18] — 2026-07-20 — Axes LoRA dans la grille X/Y/Z

### Added
- **Axe `LoRA 1 name`** : fait varier le *fichier* du slot LoRA 1 en gardant le
  poids regle dans le panneau. Cas d'usage vise : comparer les epochs d'un meme
  entrainement (`sickOllie_e000010, e000020, e000030`) ou plusieurs versions
  CivitAI du meme LoRA.
- **Axe `LoRA 1 name+weight`** : fait varier les deux ensemble, ecrit
  `nom:poids` (`monLora_e10:0.6, monLora_e20:0.8`), pour quand le poids optimal
  differe d'un epoch a l'autre.
- **Resolution floue des noms**, comme pour l'axe Checkpoint : n'importe quel
  fragment non ambigu suffit (`e000020` au lieu de
  `sous\dossier\monLora_v3_e000020.safetensors`). 2e passe sur le nom de base
  si le chemin complet ne donne rien. Un fragment inconnu ou ambigu leve une
  erreur **au clic sur Construire**, pas au milieu de la serie.
- Valeur `None` acceptee : desactive le slot, ce qui donne une case temoin sans
  LoRA dans la planche.

### Fixed
- Les etiquettes de cases sont tronquees **par la gauche** pour les axes LoRA.
  La troncature a droite existante (28 car.) aurait coupe le suffixe `_e000020`
  qui est justement ce qui distingue les LoRA compares : toutes les colonnes
  auraient porte le meme titre.
- **`xyz_cli.py` ne scannait jamais les modeles** (bug present depuis
  custom-15.3) : `import modules.config` laisse `model_filenames` et
  `lora_filenames` **vides**, c'est `launch.py` qui appelle `update_files()` et
  le CLI ne passe pas par la. Consequence : l'axe `Checkpoint` acceptait
  n'importe quelle valeur sans la resoudre, et la serie partait avec un nom de
  fichier inexistant. Le CLI appelle desormais `update_files()`.
- CLI : une valeur invalide sortait en traceback Python. Les `ValueError` de
  `parse_values` et de `expand` (l'axe Checkpoint resout dans `_apply`, donc
  pendant l'expansion) sont converties en message net `[xyz-cli] ...`.

### Notes
- Le slot vise est **LoRA 1**, par coherence avec l'axe `LoRA 1 weight` existant.
- Un slot decoche ne serait pas charge : l'axe active le slot 1 automatiquement
  (sauf pour `None`, ou il le desactive franchement).
- Les valeurs passent par un parseur CSV : un nom de fichier contenant une
  virgule fonctionne s'il est entre guillemets.
- `xyz_cli.py` fonctionne sans modification : il decoupe l'axe sur le *premier*
  `:` (`--x "LoRA 1 name+weight:a:0.6, b:0.8"`), le poids est lu sur le dernier.

### Files
- `modules/xyz_grid.py` : axes `lora1_name` / `lora1_name_weight`, `_resolve_lora`,
  parsing CSV + couple nom:poids, `_apply` (3 indices du slot), `_fmt`.
- `xyz_cli.py` : `update_files()` au demarrage, erreurs de valeur en message net.

## [custom-17] — 2026-07-18 — File d'attente vivante : enfiler pendant qu'un job tourne

### Changed
- **Generate reste cliquable pendant une generation.** Chaque clic empile un
  job de plus, qui part automatiquement des que le precedent se termine. Le
  bouton n'est plus masque au profit de Skip/Stop, il cohabite avec eux.
- **Chemin d'execution unique** : quand `job_queue.enabled` est vrai, Generate
  n'appelle plus `execute_task_streaming` en direct — il enfile dans la file
  puis reveille le runner, exactement comme `+ Queue` + `Run queue`. Une seule
  logique a maintenir au lieu de deux. Le comportement solo est identique quand
  la file est vide (le job part immediatement). Le chemin historique
  (`generate_clicked`) est conserve intact pour `job_queue.enabled = false`.
- `run_queue_clicked` devient **`queue_runner`** : il ne sort plus quand la file
  est vide, il idle (poll 10 Hz) et ramasse les jobs ajoutes a chaud. Sortie sur
  Stop (pause de la file) ou apres `idle_timeout` (60 s) sans job, pour ne pas
  garder une connexion Gradio ouverte indefiniment. Un nouveau clic Generate le
  redemarre.
- Le panneau de file se rafraichit **pendant** l'execution : `queue_runner`
  yield 7 valeurs au lieu de 4 (les 4 historiques + `queue_display`,
  `queue_status`, `queue_add_button`). Gradio 3.41 n'a pas `gr.Timer` et `every=`
  a deja pose souci sur ce fork, les yields du runner sont plus surs.
- `JobQueue.status_text()` distingue desormais file en pause / en cours de
  traitement / runner en veille.

### Fixed
- `+ Queue` et `Construire la grille` restaient **pendus** quand on cliquait
  pendant une generation : leur callback partait dans la queue Gradio, saturee
  par le generateur de streaming. Ajout de `queue=False` (meme levier que Stop /
  Skip et les autres actions de file).
- `.queue()` passe a `concurrency_count=4` : un seul slot ne suffisait pas pour
  que les actions de file passent pendant un stream. (Gradio 3.41 : c'est
  `concurrency_count`, `concurrency_limit` est l'API 4.x.)
- Un 2e clic sur Generate pendant un job ne joue plus la notification sonore ni
  ne masque Skip/Stop : `after_run` verifie `runner_active` avant de restaurer
  l'UI, et le nouveau `playNotificationIfIdle` ne sonne que si Stop est masque.

### Added
- `JobQueue.try_acquire_runner()` / `release_runner()` : verrou garantissant un
  seul runner a la fois. Sans lui, deux generateurs se disputeraient la GPU et
  le flag global `interrupt_processing`. Libere dans un `finally`, donc tenu
  meme sur `GeneratorExit` (onglet ferme, Reconnect).

### Notes
- Stop garde sa semantique : interrompt le job courant **et** met la file en
  pause, les jobs restants attendent un `Run queue`. Rien n'est perdu.
- L'execution reste **sequentielle** — un seul thread worker, une seule GPU.
  custom-17 leve la contrainte d'*enfilement*, pas celle d'execution parallele.

### Files
- `webui.py` : `queue_runner`, `queue_state_updates`, `purge_vram_if_model_changed`,
  `generate_enqueue`, `after_run`, cablage Generate / Run queue, `concurrency_count`.
- `modules/job_queue.py` : verrou runner, `idle_timeout`, `status_text`.
- `javascript/script.js` : `playNotificationIfIdle`.

## [custom-14.2] — 2026-07-04 — Purge VRAM au changement de checkpoint dans la queue

### Fixed
- Avec `--disable-offload-from-vram` (profil RTX 5090), l'ancien checkpoint
  restait en VRAM quand un job de la file en chargeait un autre (grille XYZ
  axe Checkpoint, presets varies) : deux SDXL + clones LoRA + refiner
  debordaient les 32 Go, le driver NVIDIA basculait en sysmem fallback et
  les iterations passaient de ~1 s/it a 80+ s/it avec des "Moving model(s)"
  de 30 s. La queue purge desormais la VRAM (`unload_all_models` +
  `soft_empty_cache`) uniquement quand le job suivant change de modele :
  zero cout pour les files mono-checkpoint.
- Rappel utile hors queue : pour les changements de modele manuels, le
  reglage NVIDIA "CUDA - Sysmem Fallback Policy = Prefer No Sysmem Fallback"
  transforme ces lenteurs sournoises en erreurs franches.

## [custom-13.4] — 2026-07-04 — Progression visible au chargement

### Changed
- Telechargement des CSV par blocs de 64 Ko avec progression sur une ligne
  du terminal (`[TagAC]   danbooru.csv: 1.2/3.4 Mo (35%)`), rafraichie par
  tranche de 10 % (ou 512 Ko si taille inconnue). Fini le faux freeze au
  premier boot sur les grosses sources.
- Console navigateur : `[TagAC] pret en N ms` apres chargement + indexation,
  en plus du detail par source et de la ligne d'index.

## [custom-13.3] — 2026-07-04 — Recherche indexee (500k tags sans latence)

### Changed
- L'autocomplete construit desormais un index au chargement : tri global par
  popularite (une seule fois), deduplication par nom entre sources (le
  meilleur count gagne, ce qui neutralise aussi le chevauchement
  danbooru/e621), buckets par prefixe de 2 caracteres pour les noms et les
  alias, fallback substring avec sortie anticipee des que le dropdown est
  plein. Mesure : ~0.5 ms par frappe sur 500 000 tags (contre un scan trie
  complet auparavant). Construction de l'index : ~150 ms, une fois.

## [custom-13.2] — 2026-07-04 — Catalogue de sources etendu

### Added
- Trois sources telechargeables de plus dans TAG_SOURCES :
  `EnglishDictionary` (mots anglais avec frequences), `derpibooru`
  (tags MLP/cartoon) et `danbooru_e621_merged`. A activer via
  `tag_autocomplete.sources` dans config.txt. Attention :
  `danbooru_e621_merged` remplace `danbooru` + `e621`, ne pas cumuler
  sous peine de suggestions en double.

## [custom-13.1] — 2026-07-04 — Sources de tags personnalisees

### Added
- Tout fichier `.csv` depose dans `tags/` est decouvert au boot et charge
  comme source d'autocomplete supplementaire. Format complet
  `nom,categorie,count,"alias1,alias2"` ou simplement un mot par ligne
  (le parseur JS tolere desormais les lignes a une colonne).

## [custom-16] — 2026-07-04 — Boot bavard (fin des silences inquietants)

### Changed
- **Scan Asset Browser** : chaque categorie annonce son total au demarrage
  (`[asset-browser]   loras: 58 fichiers a indexer...`) puis loggue tous les
  25 fichiers. Le thread de boot n'est plus un trou noir.
- **Chargement des checkpoints** : ligne `[Boot] Chargement du checkpoint
  X (6.6 Go) depuis le disque, cela peut prendre un moment...` avant la
  lecture du safetensors (le plus long silence du boot), et duree affichee
  a la fin (`Base model loaded in 12.3s`). Idem pour le refiner.

### Why
- Sur un boot a froid (cache disque vide), lire 7 Go + indexer des
  centaines de modeles prend du temps sans aucune sortie terminal : on
  croyait Fooocus gele. Chaque etape longue a maintenant un debut, une
  progression et une fin visibles.

## [custom-15.3] — 2026-07-04 — xyz_cli.py : la grille en ligne de commande

### Added
- **`xyz_cli.py`** a la racine : lance une grille X/Y/Z sans navigateur.
  `--prompt`, `--x "CFG:3,5,7"`, `--y`/`--z` optionnels, `--preset`,
  `--seed`, `--performance`, `--aspect`, `--output-format`, et `--dry-run`
  qui construit et valide tous les jobs sans rien generer. Les flags
  Fooocus (--always-gpu, etc.) passent a travers. Purge VRAM au changement
  de checkpoint comme dans la queue UI, Ctrl+C propre, planche dans
  outputs/xyz_grids/.
- **Garde-fou anti-derive** : chaque snapshot est valide en construisant un
  AsyncTask a blanc; si l'ordre des ctrls change dans async_worker.py, le
  script refuse de demarrer au lieu de generer avec des parametres decales.
  Teste : builder de 162 ctrls aligne sur la consommation exacte de
  AsyncTask.__init__ (comptage derive de la source).

## [custom-15.2] — 2026-07-04 — Axe Prompt S/R (search & replace)

### Added
- **Axe Prompt S/R** dans la grille X/Y/Z, comme dans a1111 : la premiere
  valeur est le terme a chercher dans le prompt, les suivantes sont ses
  remplacements. `dawn, dusk, "stormy night, lightning"` sur le prompt
  `a castle at dawn` donne 3 cases : temoin, dusk, stormy night. Guillemets
  pour proteger une virgule dans un remplacement, validation au build si le
  terme est absent du prompt, croisable avec n'importe quel autre axe.

## [custom-15.1] — 2026-07-04 — Axe Preset + autosuggest contextuel des valeurs XYZ

### Added
- **Axe Preset** dans la grille X/Y/Z : chaque valeur applique le contenu du
  preset (modele, refiner, LoRAs, CFG, sampler, scheduler, sharpness, steps,
  styles, negatif, performance) sur la case. Le prompt et l'aspect ratio de
  l'utilisateur sont conserves : c'est le sujet qui reste constant. Noms
  partiels acceptes (`pulp` suffit si unique), comme pour Checkpoint.
- **Autosuggest contextuel** des champs de valeurs (javascript/xyz_autocomplete.js) :
  la suggestion depend de l'axe choisi. Samplers et schedulers depuis flags,
  checkpoints et presets installes, valeurs de calibrage classiques pour les
  axes numeriques. Focus ou frappe = dropdown, fleches + Tab/Entree, valeurs
  deja saisies exclues.

### Files
- `javascript/xyz_autocomplete.js` (nouveau), `modules/xyz_grid.py`
  (_load_preset/_apply_preset), `modules/ui_gradio_extensions.py` (meta
  xyz-ac + injection), `webui.py` (elem_id des champs XYZ).

## [custom-15] — 2026-07-04 — Grille X/Y/Z (planches de comparaison)

### Added
- **Grille X/Y/Z** dans le panneau Job Queue : 1 a 3 axes parmi CFG, Steps,
  Sampler, Scheduler, Sharpness, Checkpoint, LoRA 1 weight. Valeurs en liste
  separee par virgules. Chaque combo devient un job de la queue (custom-14)
  avec etiquette `[XYZ i/n] CFG=5 | Steps=30`, image_number force a 1 et
  seed fige pour une comparaison honnete.
- **Assemblage automatique** : quand tous les jobs d'un groupe sont finis,
  la planche annotee (vignettes 512px, libelles X en colonnes, Y en lignes,
  une planche par valeur de Z) est sauvee dans `outputs/xyz_grids/` et
  affichee dans la galerie. Les images individuelles restent dans outputs
  et l'Asset Browser.
- Stop pendant une grille = pause queue standard (custom-14) : la planche
  s'assemblera si la serie est relancee et terminee.

### Files
- `modules/xyz_grid.py` (nouveau) : registre des axes (index dans le
  snapshot ctrls, cale sur AsyncTask.__init__), expansion des combos,
  suivi des groupes, assemblage Pillow.
- `modules/job_queue.py` : champ `meta` sur Job.
- `webui.py` : section Grille X/Y/Z dans le panneau Job Queue, bouton
  Construire, hook d'assemblage dans run_queue_clicked.

### Why
- Troisieme et derniere feature de la roadmap 2026 : outil de calibrage.
  Batie sur la queue, zero code de generation nouveau : la grille ne fait
  qu'empiler des jobs et coller des images. Aucune dependance ajoutee
  (Pillow est deja la).

## [custom-14.1] — 2026-07-04 — Tag Autocomplete + Job Queue actives par defaut

### Changed
- `tag_autocomplete.enabled` et `job_queue.enabled` passent a `true` par
  defaut (meme trajectoire que l'Asset Browser et Omost : livres opt-in,
  puis actives par defaut une fois valides). Opt-out en une ligne dans
  config.txt, et le contrat "zero cout quand off" reste inchange.

### Why
- Une installation fraiche (Pinokio notamment) generait un config.txt neuf
  sans ces cles : les features etaient invisibles et l'install semblait
  etre une vieille version. Les nouveautes doivent se voir sans edition
  manuelle de config.txt.

## [custom-14] — 2026-07-04 — Job Queue (file d'attente de generations)

### Added
- **File d'attente de jobs**, optionnelle et OFF par defaut (`job_queue.enabled`
  dans config.txt). Bouton **+ Queue** sous Generate : fige un snapshot complet
  des reglages courants (prompt, negatif, modele, LoRAs, seed resolu, tout) et
  l'empile — utilisable meme pendant une generation en cours.
- **Panneau 📋 Job Queue** : case a cocher a cote de Input Image / Enhance /
  Advanced qui deplie le panneau en ligne. Liste des jobs avec etiquette lisible
  (prompt tronque | modele | perf | seed | nb images), selection puis
  Up / Down / Remove, Clear, et **▶ Run queue** qui enchaine les jobs dans la
  meme fenetre de progression que Generate.
- **Stop = pause** : interrompt le job courant et met la file en pause, les
  jobs restants attendent un nouveau Run queue. Skip saute l'image courante
  du job en cours, la serie continue. Rien n'est jamais perdu.
- `job_queue.max_jobs` (50) : garde-fou memoire, les snapshots avec images
  d'entree (inpaint/upscale) vivent en RAM.

### Files
- `modules/job_queue.py` (nouveau) : file thread-safe + labels, stdlib pur.
- `modules/config.py` : bloc `job_queue` (pattern asset_browser).
- `webui.py` : `generate_clicked` refactore en `execute_task_streaming`
  (comportement Generate inchange), `run_queue_clicked`, bouton + Queue,
  accordeon, cablage; `stop_clicked`/`skip_clicked` visent le job de la
  queue quand elle tourne.

### Why
- Deuxieme feature de la roadmap 2026. Le worker de Fooocus depile deja
  `async_tasks` sequentiellement : la queue ne touche pas au moteur, elle
  ne fait que soumettre les jobs un par un. Zero cout quand desactivee
  (aucun panneau, aucun import).

## [custom-13] — 2026-07-04 — Tag Autocomplete (booru tags + assets locaux)

### Added
- **Autocomplete de tags dans les prompts** (positif et negatif), optionnel et
  OFF par defaut (`tag_autocomplete.enabled` dans config.txt). Dropdown sous le
  caret, navigation fleches, insertion Tab/Entree, fermeture Echap.
- **Sources booru** : danbooru.csv + e621.csv (projet a1111-sd-webui-tagcomplete),
  telecharges une seule fois au premier lancement dans `tags/` (~7 Mo). Tri par
  popularite, alias supportes (`1girls` suggere `1girl`), couleur par categorie
  (general/artiste/copyright/personnage/meta), compteur formate (4.4M).
- **Assets locaux fusionnes** : trigger words des LoRAs et embeddings depuis
  `civitai_cache/*.civitai.json` (inseres tels quels, badge `[nom-du-lora]`),
  embeddings inseres en `(embedding:nom:1.0)`, wildcards suggeres en tapant
  `__` et inseres en `__nom__`. Regenere a chaque boot dans
  `tags/local_assets.json` (scan < 100 ms).
- Options config : `sources`, `min_chars` (2), `max_results` (12),
  `replace_underscores` (true : `long_hair` devient `long hair`, mettre false
  pour les modeles Pony), `insert_comma` (true), `suggest_lora_triggers`,
  `suggest_embeddings`, `suggest_wildcards`.

### Files
- `modules/tag_autocomplete.py` (nouveau) : download CSV + build local_assets.json.
- `javascript/tag_autocomplete.js` (nouveau) : toute l'UX, zero dependance.
- `modules/config.py` : bloc `tag_autocomplete` (pattern asset_browser).
- `modules/ui_gradio_extensions.py` : injection conditionnelle meta + script.

### Why
- Premiere des 3 features de la roadmap 2026 (autocomplete, queue, grille XYZ).
  Zero cout quand desactive : rien n'est telecharge, rien n'est injecte.
  Les parentheses sont echappees `\( \)` pour ne pas fausser l'attention.

## [custom-11.1] — 2026-05-16 — Resilient sha256_from_cache (no more crash on missing LoRA/checkpoint)

### Fixed
- `modules/hash_cache.py::sha256_from_cache` used to call `sha256(filepath)`
  directly. If the file had been moved/deleted/reorganized after Fooocus
  indexed it (very common when the user shares `path_loras` with an A1111
  install that gets reshuffled), `open(filename, "rb")` raised
  `FileNotFoundError` and **the whole save_and_log path crashed AFTER the
  image was already saved**, leaving the user with a generated PNG but no
  metadata, no upscale, no continuation of the pipeline.
- The cache function now checks `os.path.isfile(filepath)` first; if absent
  or unreadable, it logs `[Cache] WARNING: file not found, skipping sha256`
  and caches an empty string. Downstream metadata gets a blank hash for that
  one file but everything else continues normally — upscale, enhance, save,
  log.html, all fine.

### Why
- Defensive metadata writing should never block a successful generation
  from completing. Image saving + post-processing must be more robust than
  the hash bookkeeping that decorates them.

## [custom-10.4] — 2026-05-16 — Surface "Upscale Denoising Strength" out of Developer Debug

### Changed
- The slider previously labelled **"Forced Overwrite of Denoising Strength of
  Upscale"** in the Developer Debug Mode section is now visible to every user,
  inside the custom-10 block (Enhance > Upscale or Variation, between the
  Upscaler Model dropdown and the Face Restoration dropdown). Renamed to a
  clearer **"🎚 Upscale Denoising Strength"** with a friendly info text.
- Same Python variable name (`overwrite_upscale_strength`) and same default
  (`-1` = auto / `0.382`) — no change to `ctrls` or `AsyncTask`. The widget
  just lives in a more discoverable place.

### Why
- The "denoising strength" value controls how aggressively the SDXL refinement
  pass redraws after the ESRGAN upscale. It's a major creative knob (low =
  preserve detail, high = creative redraw), yet it was buried under
  "developer debugging" and most users never found it.

## [custom-10.3] — 2026-05-16 — Substring match for residual_block_ + robust upscaler fallbacks

### Critical fix
- **`residual_block_` detection was wrong.** Original Fooocus keys look like
  `model.1.sub.N.residual_block_X.convY` — substring, not prefix. The
  `k.startswith('residual_block_')` check from custom-10 returned False for
  all keys of the bundled Fooocus default upscaler, sending it to the
  auto-detector which doesn't recognize that layer naming. Result: even the
  default upscaler was broken since custom-10. Fixed by switching to
  `'residual_block_' in k` (substring), mirroring the original `.replace()`
  call's behaviour.

### Added
- **Double fallback** in `_load_upscale_model`: legacy `residual_block_*` path
  first, then auto-detector, then legacy ESRGAN constructor as last resort.
  Recovers community ESRGAN variants whose keys confuse the auto-detector
  but still parse with a forced ESRGAN.
- **Safe-guard** around the bundled-default load: clear `RuntimeError` with
  actionable message ("file likely replaced — delete it, Fooocus will
  re-download the official one") instead of the cryptic `UnsupportedModel`.

## [custom-10.2] — 2026-05-16 — UX move + graceful upscaler fallback

### Changed
- **Moved the 4 custom-10 controls** (Upscaler Model, Face Restoration,
  Visibility, Apply Face Restoration order) **from the standalone Upscale
  or Variation tab into the Enhance > Upscale or Variation section**,
  inserted between "Order of Processing" and "Prompt". The controls are
  now wrapped in a `gr.Group` whose visibility is bound to
  `enhance_uov_method` — shown only when the user picks an Upscale mode
  there (`Upscale (1.5x)` / `Upscale (2x)` / `Upscale (Fast 2x)`).
- The wiring is unchanged: `apply_upscale()` in `modules/async_worker.py`
  is the **single shared upscale entry point** for both the standalone
  Input Image path AND the Enhance pipeline, so these controls govern
  both paths through one set of widgets. No duplicate UI required.

### Added
- **Graceful upscaler fallback** in `modules/upscaler.py::perform_upscale`.
  When a `.pth` / `.safetensors` doesn't match any architecture the bundled
  loader knows (e.g., a community ESRGAN variant with non-standard layer
  keys like `4x-ClearRealityV1`), we now log a clear `[Upscaler] WARNING`
  and fall back to the Fooocus bundled ESRGAN for that run, instead of
  crashing the whole Enhance/Upscale pipeline with `UnsupportedModel`.

### Removed
- The custom-10.1 visibility binding on `uov_method` (top tab) was rolled
  into the move; the standalone tab no longer hosts these controls.

## [custom-11] — 2026-05-16 — Security: dep cleanup + Gradio pin documented

### Removed
- **`pytorch_lightning==2.3.3`** dropped from `requirements_versions.txt`. The
  only reference in the codebase was a commented-out import in
  `ldm_patched/ldm/models/autoencoder.py` — pure dead dep. Closes Dependabot
  alerts #104 (Critical path traversal) and #40 (Direct).

### Changed
- **`tokenizers`** `0.19.1` → `0.21.0` (forced by the transformers bump — `transformers 4.50.0` requires `tokenizers>=0.21,<0.22`). Same upstream API for BertTokenizer, no breaking change for BLIP.
- **`transformers`** `4.42.4` → `4.50.0`. Fixes 4 deserialization CVEs
  (#97, #96, #95, #33, #32, #31). Only usage in the fork is BLIP loading
  `BertTokenizer` — API stable since transformers 4.x.
- **`torch`** `2.1.0` → `2.5.1` and **`torchvision`** `0.16.0` → `0.20.1`
  in `requirements_docker.txt`. Fixes the `torch.load(weights_only=True)`
  RCE (#52).
- **`gradio==3.41.2`** pin in `requirements_versions.txt` is now flagged with
  an explicit DO-NOT-BUMP comment. Every JS/DOM injection in this fork
  (Asset Browser icons, custom accordion headers, header reindex polling,
  custom-10 paths accordion) relies on the Gradio 3.x DOM layout. A bump to
  Gradio 4.x would break all custom-8 / custom-9 / custom-10 features and
  is not on the roadmap.

### Documentation
- New **🔒 Security note** section in `readme.md` (just above "Fork-specific
  config.txt keys") explaining the local-use threat model, why the remaining
  Gradio 3.41.x CVEs aren't exploitable in the intended deployment, and the
  rules to follow if exposing Fooocus on a LAN (no `--share`, no public bind,
  use a real reverse proxy with auth).

### Notes
- After this commit, the Dependabot dashboard drops from 127 to ~116 alerts.
  The remaining alerts are Gradio 3.x server CVEs that are knowingly accepted
  for compatibility — see the Security note for the threat model.
- After installing the new requirements, regenerate the venv or run
  `pip install -r requirements_versions.txt --upgrade` to apply the bumps.

## [custom-10] — 2026-05-16 — Multi-upscaler + face restoration (CodeFormer / GFPGAN)

### Added
- **Pluggable upscale models.** `modules/upscaler.py` refactored to use `ldm_patched.pfn.model_loading.load_state_dict()` instead of the hardcoded ESRGAN loader. ESRGAN, RealESRGAN (SRVGG), SwinIR, Swin2SR, HAT, DAT, SCUNet, OmniSR, SwiftSRGAN, SPSR are auto-detected from the state dict — drop a `.pth` / `.safetensors` in any configured folder and it shows up in the dropdown. LRU cache (`maxsize=4`) avoids re-loading 30+ MB per call when the user switches models in a session. `perform_upscale(img)` keeps its legacy signature (None → bundled Fooocus default) for back-compat.
- **Face restoration pipeline (CodeFormer / GFPGAN v1.4).** New `_apply_face_restoration()` inside `worker()`, blended with a visibility slider (0–1). Same auto-detecting loader handles the face restoration archs (CodeFormer / GFPGAN clean / RestoreFormer all recognized by `model_loading.load_state_dict`). Models auto-download on first use into `path_face_restore_models`.
- **UI controls in the Upscale or Variation tab** (4 new):
  - 🔍 **Upscaler Model** dropdown (populated from `list_upscale_models()`)
  - 👤 **Face Restoration** dropdown (Off / CodeFormer / GFPGAN v1.4)
  - **Visibility** slider (0.0–1.0, default 0.8)
  - **Apply Face Restoration** radio (Before / After upscale — After = A1111 default)
- **A1111-compatible paths.** Six new optional `config.txt` keys lets you point Fooocus at an existing Stable Diffusion WebUI install instead of duplicating models on disk:
  - `path_esrgan`, `path_realesrgan`, `path_swinir`, `path_dat`
  - `path_gfpgan`, `path_codeformer`
  - `path_face_restore_models` (default for auto-downloaded face models)
- **Accordion "🔍 Upscale & Face Restoration Paths"** in Advanced > Models. Edit the 6 paths directly from the WebUI and Save (writes to `config.txt`). Restart UI to refresh the dropdowns.

### Changed
- `modules/upscaler.py` — full rewrite (98 lines). Bundled Fooocus upscaler key naming `residual_block_*` is translated to `RDB*` on the fly so the same code path handles it.
- `modules/async_worker.py::AsyncTask` consumes 4 new args after `enhance_ctrls` (`upscaler_model_name`, `face_restore_model`, `face_restore_visibility`, `face_restore_order`). `apply_upscale()` now resolves the chosen model and wraps the call with optional pre/post face restoration.
- `modules/config.py` — `+116 lines`: 7 new path declarations (`_opt_path` helper writes empty default to `config_dict` so the serializer doesn't raise `KeyError`), `list_upscale_models()` / `list_face_restore_models()` helpers (dedupe across folders, `[folder] basename` prefix on collision), and two downloaders pulling CodeFormer (~376 MB) and GFPGAN v1.4 (~333 MB) from their official GitHub releases.

### Documentation
- `readme.md` — extended the Fork-specific `config.txt` keys table with the 7 new keys (`custom-10` row); example fragment shows pointing the three most common folders at an A1111 install.

### Notes
- The dropdown content is a snapshot taken at UI build time — Restart UI required after dropping new files in any of the configured folders.
- Empty path = silently ignored (no warning, no crash). Missing folder = silently ignored too.
- The Fooocus bundled upscaler remains the default; selecting "Fooocus Default (ESRGAN)" in the dropdown is identical to the pre-custom-10 behaviour.

## [custom-9] — 2026-05-16 — Architecture filtering + Asset Browser shortcut icons

### Added
- **Architecture-based model filtering** — checkpoints, LoRAs, and embeddings dropdowns now hide incompatible models automatically. Reads safetensors headers (~1 ms/file, no weight loading) to detect architecture:
  - **Checkpoints:** keeps SD 1.x and SDXL only; hides Flux, SD3, SVD, LLMs, and unrecognised formats.
  - **LoRAs:** blacklist approach — blocks Flux LoRAs, SD3 LoRAs, and full models misplaced in the LoRA folder; keeps everything else (kohya, diffusers, LyCORIS, LoHa, LoKr, Pony).
  - **Embeddings:** file-size guard (< 10 MB = always compatible) prevents false positives on small specialised embeddings (e.g. `badhands.safetensors`); larger files are checked for full-model signatures.
  - JSON cache (`model_arch_cache.json`) with mtime-based invalidation — delete the file to force a full rescan.
- **Asset Browser shortcut icons** — small clickable icons next to **Base Model**, **Refiner**, **LoRA**, and **Textual Inversion** headers in the Advanced tab. Each icon opens the corresponding Asset Browser tab (`#checkpoints`, `#loras`, `#embeddings`) in a new browser tab. Implemented as `javascript/ab_icons.js` injected via `<head>` (same pattern as all other Fooocus JS files).

### Changed
- **`modules/config.py`** — new functions: `_read_safetensors_keys()`, `_detect_checkpoint_arch()`, `_detect_lora_arch()`, `_detect_embedding_arch()`, `_filter_by_arch()`. `update_files()` now applies architecture filtering to checkpoints, LoRAs, and embeddings before populating dropdowns.
- **`modules/ui_gradio_extensions.py`** — injects `<meta name="ab-base-url">` tag and loads `ab_icons.js` via the standard `<head>` injection pipeline.
- **`webui.py`** — removed ~60 lines of inline JS icon injection code (replaced by `ab_icons.js`); removed the descriptive HTML block ("Outputs gallery + LoRAs / Checkpoints / Embeddings tabs…") from the Asset Browser accordion.
- **`.gitignore`** — comprehensive rewrite: organised by category (Python, model weights, models directory, outputs, runtime caches, user config, IDE/OS, environments, legacy, Claude artifacts). Now covers `model_arch_cache.json`, `hash_cache.txt`, `sorted_styles.json`, `civitai_cache/`, and all model weight formats.

### Fixed
- LoRA dropdown no longer shows full checkpoint models accidentally placed in the LoRA folder (e.g. `z-image`, `wan`).
- Pony-style LoRAs (LyCORIS/LoHa/LoKr) are no longer falsely filtered — the blacklist approach only rejects known-incompatible patterns.
- `badhands.safetensors` (small specialised embedding) is no longer falsely hidden thanks to the 10 MB size guard.

## [custom-8.6] — 2026-05-03 — Backfill PNG metadata during reindex (Copy All Params no longer empty)
### Fixed
- **`📋 All params (JSON)` button in the Outputs lightbox returned `{}` for all images that were backfilled by Reindex.** Root cause: `_build_image_entry()` was only populating `metadata` when called by the live `on_image_logged()` hook (which Fooocus passes the metadata tuple list to). The reindex path called it with `metadata=None` → empty dict → `JSON.stringify({})` → `{}`. Affected every image generated before the user enabled Asset Browser.
### Changed
- **`modules/gallery_writer.py::_extract_metadata_from_image_file(path)`** new helper that opens the PNG/JPEG/WebP via Pillow and calls Fooocus's existing `meta_parser.read_info_from_image()` to extract the metadata. Two cases:
  - Fooocus JSON scheme → returns the parsed dict directly (structured: `sampler`, `cfg_scale`, `steps`, `seed`, `prompt`, etc.).
  - A1111 string scheme → returns `{'parameters': '<the raw multiline string>'}` so the Copy All Params button has something to copy AND the lightbox can render it as a Parameters code block.
- **`_build_image_entry(metadata=None)`** now falls back to `_extract_metadata_from_image_file(image_path)` when no metadata was passed in. Existing call sites are unchanged: the live hook still passes its tuple list, the reindex passes nothing → backfill kicks in.
- **`captionImage()` in the SPA** now handles 3 metadata shapes:
  - Structured Fooocus dict → renders the existing `Sampler / CFG / Steps / Seed / …` rows.
  - Raw A1111 string → renders a `Parameters` row with a scrollable `<code>` block showing the full A1111 line; Copy button copies the raw A1111 string instead of `{}`.
  - Empty (image predates the hook AND has no PNG `parameters` chunk) → shows a hint pointing to the Reindex button.
- **`_build_image_entry(metadata=...)`** also now accepts a flat dict (in addition to the tuple list it already accepted), so callers that already have a dict don't need to convert.

## [custom-8.5] — 2026-05-03 — Drop eager preview-dimension probing (perf fix)
### Fixed
- **Model tabs no longer fetch every full-resolution preview just to read its dimensions.** The previous SPA `renderGrid` did `await Promise.all(filtered.map(it => probeDimensions(it.preview_full)))` to feed PhotoSwipe correct widths/heights. On a tab with thousands of items (5234 LoRAs in the user's case), this triggered thousands of HTTP fetches of preview files (10 KB placeholders to multi-MB sidecars) on every tab open / subfolder change. Could blow up to several GB of unnecessary downloads.
### Changed
- **`modules/model_indexer.py`** now probes preview dimensions once at index time via Pillow's lazy header read (`Image.open(...).size`) and stores `preview_width` / `preview_height` in each manifest item. Placeholders skip the probe entirely (always `PLACEHOLDER_FULL_SIZE` square = 1024×1024).
- **`gallery_template/index.html`**: model tabs read `it.preview_width` / `it.preview_height` directly from the manifest. Default 1024×1024 if missing (manifests built before this change won't have the fields — `Reindex everything now` rebuilds them). The eager `probeDimensions` call is removed; the function itself is kept because the Outputs tab still uses it as a fallback for old PNGs whose manifest lacks dimensions.
### Notes
- Grid thumbnails ARE still lazy-loaded via the browser-native `<img loading="lazy">` (unchanged).
- Lightbox slides are loaded on-demand by PhotoSwipe (unchanged).
- The fix only removes the EAGER probe per item at tab-open time.

## [custom-8.4] — 2026-05-03 — Fetch CivitAI preview from the lightbox
### Added
- **🌐 Fetch from CivitAI** button inside the PhotoSwipe lightbox caption sidebar. Visible only on models whose preview is a placeholder (no sidecar yet). One click → downloads the top-rated CivitAI image for that model and saves it as `<stem>.preview.png` next to the model file (A1111 / ComfyUI sidecar convention — visible in those tools too). After save, the model's manifest is rebuilt so the SPA reloads with the real preview.
- **`modules/model_indexer.py::fetch_civitai_preview_for(kind, rel_filename, api_key=None)`** — backend function. Resolves the model path, hashes it via the existing `civitai_api._get_full_sha256`, calls `civitai_api.get_model_version_by_hash` then `get_top_images`, downloads the first image via `urllib.request`, normalises to PNG via Pillow, writes the sidecar. Refuses to overwrite an existing sidecar (would silently destroy a hand-curated preview — user must delete first). Invalidates the cached thumbnail / placeholder for that model id so the next manifest rebuild picks up the new sidecar.
- **Hidden Gradio API endpoint** in `webui.py` — `gr.Button(visible=False).click(api_name='ab_fetch_preview')` exposes `_ab_fetch_civitai_preview(kind, rel_filename)` at `/run/ab_fetch_preview` (and `/api/ab_fetch_preview` as fallback). Pure backend bridge, zero UI.
- **SPA-side JS handler** `fetchCivitaiPreview(kind, relPath, btn)` — POSTs to the endpoint, shows live state on the button (`⏳ Fetching from CivitAI…` → `✓ Preview fetched — reloading…` → `location.reload()`, or `✗ Not found on CivitAI` / `✗ Network error` on failure). Delegated click handler so PhotoSwipe rebuilding the caption DOM between slides keeps it working.
- **Standalone-mode awareness**: the Fetch button is hidden when the SPA is opened via `file://` (no Fooocus to call). `HAS_FOOOCUS` constant set from `window.location.protocol`.
### Larger placeholders (companion fix)
- Placeholder PNGs are now generated at fixed **1024×1024** (`PLACEHOLDER_FULL_SIZE`) instead of the same 256×256 used for the grid thumbnail. This fixes the visual misalignment in the lightbox — image and caption now have comparable footprints. The 256×256 grid thumb is still derived from this PNG via `_make_preview_thumb`. Gradient is generated via numpy broadcasting (~245 ms per placeholder vs ~5-10 s with putpixel).
### Notes
- Refusing overwrite is intentional (data-loss avoidance). v2 idea: a "Force overwrite" toggle near the button or a "Delete current preview" button.
- Disk overhead per fetched preview: same as a typical CivitAI image, ~200-500 KB per model. For 100 missing models = ~20-50 MB max.

## [custom-8.3] — 2026-05-03 — Async reindex worker (no more browser timeouts)
### Changed
- **Reindex now runs in a daemon thread** — the click handler returns immediately so the browser never blocks waiting for the multi-minute job (previously caused `ConnectionResetError WinError 10054` when the HTTP request timed out around 5+ minutes for ~25k images).
- **Live status polling**: the Asset Browser accordion's status line is now refreshed every 2 s by `shared.gradio_root.load(every=2)`. While a reindex is running it shows `🔄 Outputs: [42/135] · current: 2024-06-08 · 8124 image(s) processed so far`, then `🔄 Outputs done: 135 days · scanning models…`, then `✓ Reindex complete: 135 day(s), 24831 image(s). · models: 5234 LoRAs, 153 ckpts, 603 embeds`.
- **Re-click protection**: clicking Reindex while one is already running shows `A reindex is already running. Watch its progress below.` instead of stacking workers.
### Added
- New API in `modules/gallery_writer.py`:
  - `reindex_outputs_async()` — spawns the worker, returns `(started, message)` immediately.
  - `reindex_status()` — pollable snapshot dict (`{ phase, days_total, days_done, days_seen, current_date, images_total, last_summary, ... }`).
  - `_reindex_worker()` — the body of the previous synchronous `reindex_outputs()`, refactored to update the state dict as it iterates.
  - The synchronous `reindex_outputs()` is kept as a thin wrapper for any external callers / tests (busy-waits with light sleep until the worker finishes).
### Notes
- The boot-time `model_indexer.maybe_start_boot_scan()` and the user-triggered async reindex use **separate locks** — that's why the previous console showed `[asset-browser] scan complete: {...}` interleaved between date dirs. Cosmetic only; both finish correctly.
- Polling cost: a single dict copy under a lightweight lock every 2 s. Negligible.

## [custom-8.2] — 2026-05-03 — Lightbox readability: full-res model previews + wider caption
### Changed
- **Lightbox now shows the full-resolution sidecar preview** (was the 256×256 thumbnail). On open, model_indexer now also caches a copy of the original sidecar to `outputs/_previews/<kind>/<hash>_full.<ext>` (PNG/JPG kept as-is). Manifest entries gain a `preview_full` field; the SPA prefers it over `preview` for the lightbox slide src and probes its real dimensions for correct PhotoSwipe centring/zoom. For models with no sidecar, `preview_full` falls back to the 256×256 placeholder PNG.
- **Wider Dynamic Caption sidebar**: width 320px → 440px, max-width 360px → 520px, font 13px → 14px, h2 16px (was 14px), padding 14/16 → 18/20, line-height 1.45 → 1.5. Long filenames like `Anime Summer Days Style SDXL_LoRA_Pony Diffusion V6 XL.safetensors` now wrap on word boundaries instead of mid-character, the metadata label column is wider (90→100px) for better alignment.
- **Generous lightbox padding**: switched from `padding: { left: 320, ... }` (which was reserving room on the wrong side) to a uniform `padding: 30px` all around. Dynamic Caption auto-positions next to the image and switches to 'below' mode when there isn't enough horizontal room — the previous left-bias was forcing the image off-centre.
- **Disk overhead notice**: the full-sidecar copy roughly doubles disk usage of `_previews/`. For typical setups (sidecar PNGs 0.5-2 MB each, ~100 LoRAs) that's ~50-200 MB max — acceptable. Cached by source mtime so re-indexing is idempotent.

## [custom-8.1] — 2026-05-03 — Blur NSFW + Hide days/subfolders
### Added
- **NSFW thumbnail blur** — new `asset_browser.blur_thumbnails` config (default `false`) + UI checkbox in the Advanced > 🖼️ Asset Browser accordion. When ON, the SPA blurs every thumbnail (`filter: blur(20px) saturate(0.7)`); hover or click reveals individually. The Browser header has a 🌫️ Blur toggle that lets each user override the config default temporarily (sticky in browser localStorage). Useful on shared screens / NSFW-adjacent collections.
- **Hide / show days and model subfolders** — pure SPA / localStorage feature (no Fooocus changes for the per-item state, keeps autonomy intact). Hovering on any sidebar item reveals a small `🚫 hide` button; clicking it removes the item from the list. The header has a `👁️ Hidden` badge with the count of hidden items; clicking the badge toggles "show hidden" mode where they reappear greyed-out with a `↩ unhide` button. Storage scope is per-tab (`outputs:days` / `loras:subfolders` / `checkpoints:subfolders` / `embeddings:subfolders`) — hiding e.g. a Flux subfolder in the LoRAs tab doesn't affect the same folder anywhere else. Hidden items are also filtered out of the grid in `__all__` view of model tabs unless show-hidden is on.
- **`outputs/_index/spa_settings.json`** — new JSON written by `gallery_writer.ensure_gallery_assets()` mirroring the SPA-relevant subset of `asset_browser` config (`blur_thumbnails`, `thumbnail_size`, `generated_at`). Keeps the SPA fully autonomous (no Gradio endpoint) while letting Fooocus push defaults to it.
### Changed
- `modules/config.py` — `_asset_browser_defaults` extended with `blur_thumbnails: false`; `write_asset_browser_settings()` validator includes it in `_bool_keys`.
- `webui.py` — Asset Browser accordion gains the 🌫️ Blur checkbox; `_ab_save_and_status` now persists 5 keys instead of 4 and refreshes `spa_settings.json` automatically when saving.
- `gallery_template/index.html` — header gains a right-side toggle cluster (🌫️ Blur, 👁️ Hidden); CSS adds `.blur-active` body class + per-item hide button + greyed `.hidden-row` style; new vanilla-JS `State` module (~80 lines) handles localStorage round-trip + delegated hide/unhide click handler + boot-time spa_settings.json fetch.

## [config extension] — 2026-05-03 (post-custom-8)
### Added
- **`path_civitai_cache`** in `config.txt` — was hardcoded `./civitai_cache`, now configurable. Default value preserves the historical behaviour, so existing installs see no change. Useful when the user wants the CivitAI response cache on a different drive (large LoRA collections + checkpoints can produce hundreds of MB of cache).
- **Extended `asset_browser` block** with 4 new tunable sub-keys:
  - `thumbnail_size` (default 256, clamp 64..1024) — square JPEG thumbnail dimension. Setting 128 cuts disk usage and grid load time by ~75%.
  - `thumbnail_quality` (default 85, clamp 40..100) — JPEG quality. 70 ~halves thumbnail file size at minor visual cost.
  - `dzi_threshold_mp` (default 4.0, clamp 0.5..64.0) — megapixel threshold for `generate_dzi_tiles='auto'` mode. (DZI generation itself still deferred.)
  - `placeholder_label_max` (default 24, clamp 8..64) — character limit for the filename overlay on auto-generated placeholder previews.
### Changed
- `modules/civitai_api.py::CIVITAI_CACHE_DIR` is now computed lazily from `modules.config.path_civitai_cache` (with `./civitai_cache` fallback for back-compat). The legacy module-level constant is kept for any external code that imports it.
- `modules/gallery_writer.py` and `modules/model_indexer.py` no longer hardcode 256/85 — they read `thumbnail_size` and `thumbnail_quality` from the config block via `asset_browser_setting()`. `model_indexer.py` also reads `placeholder_label_max` for the placeholder overlay truncation logic.
- `write_asset_browser_settings()` validator extended with per-key clamp ranges so a malformed UI value can never poison `config.txt`.

## [custom-8] — 2026-05-03 — Asset Browser (autonomous module)
### Added
- **🖼️ Asset Browser** — a standalone HTML/JSON gallery served from `outputs/index.html`, opened in a new browser tab from the **🖼️ Asset Browser** link next to **📚 History Log**. Built on **PhotoSwipe v5** + **Dynamic Caption plugin** + **Deep Zoom plugin** (all MIT, ESM modules bundled in `outputs/_assets/`, no CDN). Vanilla JS SPA — no React/Vue, ~50 KB gzip total payload.
- **4 tabs**, all with PhotoSwipe lightbox + per-type metadata sidebar (Dynamic Caption):
  - **📅 Outputs** — timeline sidebar (days, anti-chrono, "today" highlighted) + grid of thumbnails + lightbox with prompt / negative / sampler / cfg / steps / seed / resolution / model + 📋 Copy buttons (Prompt / Negative / All params JSON).
  - **🎨 LoRAs** — sidebar = subfolder facets, lightbox with triggers + size + 📋 Copy triggers / Copy filename + 🔗 Open on CivitAI link.
  - **📦 Models (Checkpoints)** — same UX + base_model + CivitAI consensus settings (sampler / cfg / steps / clip_skip / top_resolution) read from the existing `civitai_cache/` (no fresh API calls).
  - **🧩 Embeddings** — sidebar = subfolder facets, lightbox with trigger + negative-hint flag + 📋 Copy `(embedding:name:1.0)` token / Copy trigger only.
- **Toggle infrastructure (OFF by default — non-negotiable):** the feature is disabled by default. When `asset_browser.enabled = false` in `config.txt`, the per-image hook in `private_logger.py` returns in <1µs (single dict access) and the model indexer thread is never spawned. Indistinguable from not having the feature installed. UI accordion in **Advanced** with master enable + sub-toggles (`generate_thumbnails`, `generate_dzi_tiles` auto/always/never, `index_models_on_boot`) + 💾 Save Settings (writes config.txt) + 🔄 Reindex Now button.
- **New module `modules/gallery_writer.py`:**
  - `on_image_logged()` — silent hook called from `private_logger.log()`. Generates 256×256 JPEG centre-cropped thumbnail, appends entry to `outputs/<DATE>/manifest.json` (idempotent on retries), refreshes `outputs/_index/days.json`. Process-locked.
  - `reindex_outputs()` — walks every existing date subdir and rebuilds manifests + thumbs + bundled model scan. Wired to the Reindex Now button.
  - `ensure_gallery_assets()` — copies `gallery_template/index.html` + `_assets/*` to `outputs/`. Idempotent, runs on every image log so template upgrades land for free.
- **New module `modules/model_indexer.py`:**
  - `scan_loras()` / `scan_checkpoints()` / `scan_embeddings()` — walk the lists already populated by `config.update_files()`.
  - **Sidecar preview lookup in 5 patterns** (A1111/ComfyUI compatible): `<stem>.preview.png` → `.preview.jpg` → `.png` → `.jpg` → `_preview.png` → **placeholder** (hash-derived gradient PNG with filename overlay, cached by sha1 of rel_path).
  - **256×256 JPEG preview thumbnails** in `outputs/_previews/<kind>/<hash>.jpg`, invalidated by source mtime so model swaps are picked up.
  - **Cache-only CivitAI reads** via `load_cached_triggers` / `load_cached_settings` — never makes fresh API calls (would rate-limit on bulk scans). Triggers come from local safetensors metadata (existing `lora_metadata` module) merged with cached CivitAI trainedWords. Checkpoints get `base_model` + consensus settings from the cache.
  - `maybe_start_boot_scan()` — daemon thread spawned at startup only when toggle + `index_models_on_boot` are both true.
- **New `gallery_template/`** packaged in the repo:
  - `index.html` — the SPA (~25 KB).
  - `_assets/photoswipe.{esm.js,css}` (5.4.4)
  - `_assets/photoswipe-lightbox.esm.js`
  - `_assets/photoswipe-dynamic-caption-plugin.{esm.js,css}` (1.2.7)
  - `_assets/photoswipe-deep-zoom-plugin.esm.js` (1.1.2)
- **Cross-app communication = clipboard only.** All Copy buttons in the lightbox put data on the clipboard; user pastes into Fooocus by hand. No Gradio endpoint added — keeps the SPA fully autonomous (consultable via `file://` even when Fooocus is not running). Future v2 can add an iframe/postMessage bridge for direct picker integration with the LoRA/Checkpoint dropdowns.
- **URL hash navigation** — `#outputs` / `#loras` / `#checkpoints` / `#embeddings` for bookmarkable / shareable tab state.
### Changed
- `modules/private_logger.py` — +9 lines: silent try/except hook into `gallery_writer.on_image_logged()` after the final `print()`. Wrapped so any bug in the gallery writer can never break image generation.
- `launch.py` — +8 lines: `model_indexer.maybe_start_boot_scan()` before `from webui import *`, also wrapped in try/except.
- `webui.py` — new accordion in Advanced (right after the Documentation link); second link button next to History Log in the prompt area (greyed out when disabled).
- `modules/config.py` — new `asset_browser` config block (dict) + `asset_browser_enabled()` / `asset_browser_setting()` / `write_asset_browser_settings()` helpers.
### Deferred to follow-up
- **DZI tile generation** for very large images — toggle exists (`generate_dzi_tiles`) and Deep Zoom plugin is wired, but the Python-side tile generation is not in this commit. Without DZI tiles, the Deep Zoom plugin falls back to PhotoSwipe's normal pinch/scroll zoom on the full image — fine for outputs (typically <2 MP) and model preview thumbs.
- **Full-resolution model previews** in the lightbox — currently shows the 256×256 thumb. Sidecars > 256×256 will get pass-through in a follow-up.

## [version bump] — 2026-05-03
### Changed
- **Version bumped to `2026.2.0`** (`fooocus_version.py`) for the custom-8 feature ship.

## [version bump] — 2026-05-02
### Changed
- **Version bumped from `2.5.5` to `2026.1.0`** (`fooocus_version.py`). The fork has diverged enough from upstream v2.5.5 that the inherited version string was confusing users into thinking the fork was unmaintained. Switched to CalVer (`YYYY.MINOR.PATCH`). PNG metadata `Version` field and the WebUI title both now read `Fooocus v2026.1.0`.

## [custom-7] — 2026-05-02
### Added
- **Aspect Ratios switched from Radio block to Dropdown**, with **`Custom`** as the first entry. Selecting any preset behaves exactly like before; selecting `Custom` reveals the Custom Resolution panel and routes generation through it. Choices use `(display_label, value)` tuples so the dropdown shows clean text (`1152×896 ∣ 9:7`) while the value passed to downstream code keeps the original HTML-formatted form for back-compat with `meta_parser` and preset round-trip.
- **Custom Resolution panel** under the Aspect Ratios accordion (revealed by selecting `Custom` in the dropdown). Lets users pick any aspect ratio + size on the fly without editing `config.txt` or restarting Fooocus.
  - **Toggle**: driven by the dropdown — selecting any preset other than `Custom` hides the panel and disables the override (visible-only checkbox is gone; an internal hidden flag still flows to the worker).
  - **Inputs**: ratio `W`/`H` (integers) + a **mode selector** (`Max edge` / `~1 MP target` / `Min edge`) + a **size slider** (512–2048, step 64).
  - **Quick ratio chips**: `1:1` `3:2` `4:3` `16:9` `21:9` `√2 (A4)` populate the ratio fields in one click. **🔄 Swap** flips W ↔ H for landscape/portrait.
  - **Live computed display**: `→ 1344 × 768 · 1.03 MP · 7:4` updates on every input change. Warns when total pixels fall below 0.25 MP or above 2 MP (non-blocking).
  - **Auto-snap to /64**: results are always rounded to multiples of 64 on both axes (SDXL hard requirement).
  - **💾 Save as preset entry**: one-click button that appends the computed `W*H` to `available_aspect_ratios` in `config.txt`, so the resolution shows up in the standard radio block on next restart.
- **Preset round-trip**: `save_preset_to_file` now writes a `custom_resolution` block (`{enabled, ratio_w, ratio_h, mode, size}`) into preset JSONs. Old presets without the block default to `enabled: false` (full back-compat). The block is invisible to vanilla Fooocus (not in `possible_preset_keys` allowlist), so cross-loading is safe.
### Added — utility
- New helper `compute_custom_wh(ratio_w, ratio_h, mode, size)` in `modules/util.py` — single source of truth for the snapping math, used by both the WebUI display and the worker override.
### Changed
- `modules/async_worker.py::AsyncTask` consumes 5 new flags after `use_aspect_for_vary`. When `custom_res_enabled` is true (or the dropdown sentinel value `'Custom'` arrives, as a safety net), the computed `W×H` is stuffed back into `self.aspect_ratios_selection` so the existing parsers (main path at line 1135, Vary path at line 458) pick up the override transparently — no downstream changes needed. Vary + custom-7 + custom-6 stack: selecting `Custom` plus turning on `Use Aspect for Vary` forces Vary outputs to the custom W×H.

### Fixed
- **Embeddings: duplicate trigger words from Windows-suffixed filenames.** When an embedding file like `neg_realism512 (1).safetensors` was selected, clicking *Prompt* / *Negative* inserted both `(embedding:neg_realism512 (1):1.0)` AND a redundant `neg_realism512` extra trigger (the canonical name returned by CivitAI, which differed from the local stem only by the Windows-duplicate ` (N)` suffix). Fixed by normalising stems and CivitAI candidates with `\s*\(\d+\)\s*$` stripped before the dedup check (`webui.py::_normalize_emb_token`). Now only the embedding tag itself is inserted; the redundant canonical name is correctly recognised as a duplicate of the local stem.

## [custom-6] — 2026-04-18
### Added
- **"Use selected Aspect Ratio for Vary" checkbox** under the Aspect Ratios accordion in the Advanced tab. When enabled, Vary (Subtle) and Vary (Strong) resize the input image to the selected aspect ratio's dimensions (centre-crop, `resize_mode=1`) before encoding, instead of following the input image's native shape-ceil. Unchecked = original upstream behavior. Does not affect Upscale (which keeps its fixed 1.5x/2x factor).

### Changed
- `modules/async_worker.py::AsyncTask` now consumes a new `use_aspect_for_vary` flag. The control is appended to `ctrls` right after `mixing_image_prompt_and_inpaint` and popped in the matching order.

## [custom-5] — 2026-04-18
### Added
- **Checkpoint trigger words** in the CivitAI panel. The fetch result now also surfaces the checkpoint's `trainedWords` (score_9 for Pony, NSFW-style activation tokens for some merges, etc.) in a highlighted block above the settings table. A **📋 Copy checkpoint triggers to prompt** button appears under the panel when triggers are available.
- **💾 Save CivitAI consensus as preset** — button under the CivitAI Apply control that writes a new preset `.json` combining:
  - The current base model, refiner, styles, aspect ratio, prompts, LoRAs, and embeddings.
  - The CivitAI consensus sampler / scheduler / CFG / steps / clip-skip, overriding whatever was in the UI.
  - Default preset name auto-suggested as `civitai_<ModelName>`; editable.
  - Calls the existing `save_preset_to_file()` so new presets appear in the preset dropdown and can be re-loaded normally.

## [custom-4] — 2026-04-18
### Added
- **Textual Inversion / Embeddings panel** in the Advanced tab (5 slots, matching the LoRA count).
  - Each slot: dropdown of available embeddings from `models/embeddings/`, weight slider, enable checkbox.
  - Mirrors the LoRA trigger-words UX: activation token is auto-detected (filename + any extra tokens from safetensors metadata or CivitAI), shown in a read-only field below the row.
  - **📋 To prompt** / **📋 To negative** buttons per slot insert `(embedding:<name>:<weight>)` into the corresponding textbox.
  - **Insert ALL active to prompt / negative** buttons below the rows insert every enabled embedding's activation token at once.
### Changed
- **Negative prompt moved** to the main prompt area, directly below the positive prompt. Previously buried in the Advanced tab; now visible without enabling Advanced. Styled to match the positive prompt (shared CSS on `#positive_prompt`, `#negative_prompt` — same rounded corners and background). Small spacer between the two textboxes.
- **Preset Manager moved** out of the Developer → Debug Tools tab and into the Advanced → main aspect section (where the negative prompt used to be). Wrapped in its own `gr.Accordion` labelled "💾 Preset Manager" (collapsed by default).
- **Preset Manager now saves embeddings** alongside LoRAs. Saved as `default_embeddings` in the preset JSON with the same `[enabled, name, weight]` shape as `default_loras`. (Loading embeddings from a preset on preset-switch is not yet wired — follow-up.)
- **Collapsible sections** in the Advanced tab — CivitAI, LoRA, and Embeddings are now `gr.Accordion` panels. LoRA starts open (most-used), CivitAI and Embeddings start collapsed to reduce visual clutter.
### Added (continued)
- **Wildcards panel** in the Advanced tab (below Embeddings) with full editor:
  - Dropdown of all `.txt` files in the wildcards folder.
  - **Editable scrollable text area** with the file's full contents (not just a preview — edit in place).
  - **💾 Save** writes the edited contents back to the selected file.
  - **➕ Create new** — type a name (letters/digits/_/- only) and save the current contents as a new `.txt` in the wildcards folder; name is sanitised and collisions are rejected.
  - **📋 Insert __token__ to prompt** inserts the `__filename__` token into the positive prompt, deduped.
  - Filesystem changes trigger `update_files()` so the dropdown refreshes immediately.
- **⚠️ Restart UI button** next to Refresh All Files — re-execs the Python process (`os.execv`) so edits to `config.txt`, custom Python modules, or external model additions are picked up cleanly. User must refresh the browser tab after ~30 s (SDXL reload on RTX 5090). Clearly labelled as secondary to "Refresh All Files", which already handles new-file discovery without restart.
### Refactored
- Generalised `fetch_lora_triggers_combined` → `fetch_model_triggers_combined(filename, paths, kind, api_key)` in `modules/civitai_api.py`; `kind='lora'` and `kind='embedding'` share the same pipeline with separate cache namespaces (`<name>.lora.civitai.json` / `<name>.embedding.civitai.json`). Legacy `fetch_lora_triggers_combined` kept as a shim for back-compat.
- `modules/lora_metadata.py` extended with `extract_embedding_triggers_from_metadata()` and `get_embedding_triggers_from_file()` — for embeddings the filename stem is always the primary trigger; extra tokens from `sd_embedding_tokens` / `modelspec.trigger_phrase` are appended when present.
- `modules/config.py`: new `embedding_filenames` list, populated by `update_files()` scanning `path_embeddings` for `.safetensors`/`.pt`/`.bin`.

## [custom-3] — 2026-04-18
### Added
- **LoRA trigger words — local metadata + CivitAI, merged**
  - Each LoRA slot now shows a read-only field with the LoRA's trigger words, auto-fetched on selection.
  - **Two sources, combined for coverage:**
    1. **Local safetensors metadata** (new `modules/lora_metadata.py`) — reads the `__metadata__` header of the `.safetensors` file to extract `modelspec.trigger_phrase`, top tags from `ss_tag_frequency` (filtered by frequency), and `ss_output_name`. Instant, offline, works for LoRAs never uploaded to CivitAI.
    2. **CivitAI `trainedWords`** — hash-based lookup as before, cached to disk per LoRA.
  - Merged list is deduped, local-first (ground truth from training), CivitAI-only extras appended.
  - **📋 Copy to prompt** button per slot appends that LoRA's triggers to the positive prompt, de-duplicated against what's already there.
  - **📋 Copy ALL active LoRA triggers to prompt** button below the LoRA rows gathers triggers from every *enabled* LoRA at once.
  - New helpers: `fetch_lora_triggers()`, `fetch_lora_triggers_combined()`, `format_lora_triggers_display()` in `modules/civitai_api.py`; `read_safetensors_metadata()`, `extract_triggers_from_metadata()`, `get_lora_triggers_from_file()` in `modules/lora_metadata.py`. Miss results are cached so LoRAs not on CivitAI don't keep hitting the API.

## [custom-2] — 2026-04-11
### Added
- **CivitAI Model Settings integration**
  - New module `modules/civitai_api.py` — CivitAI client with response caching.
  - Fetches community-recommended generation settings (sampler, CFG, steps, clip skip) for the currently selected model, aggregated from top-rated images on CivitAI.
  - New panel in the UI shows the consensus analysis.
  - **Apply** button injects recommended settings into the Fooocus UI.
  - CivitAI API key configurable via UI; persisted to `config.txt`.
  - API responses cached locally in `civitai_cache/` (git-ignored).

## [custom-1] — 2026-04-11
### Added
- **Save Preset button** in the Advanced → Developer tab.
  - Located in Developer Debug Tools, after the Metadata Scheme.
  - Saves the current Advanced settings as a new preset `.json`, or overwrites an existing preset, directly from the UI.

## Base
- Upstream Fooocus **v2.5.5** (commit `ae05379`).
