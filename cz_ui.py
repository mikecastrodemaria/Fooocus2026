"""crispz-sdxl: the family UI over the Fooocus SDXL engine (lot 3).

Tabs, as in the other crispz studios: Text to Image / Edit or Image Prompt /
Image to Image (refine, upscale) / Inpaint, Outpaint / Faces, plus Settings.
A shared right column holds the checkpoint, five LoRA slots and the Fooocus
advanced knobs (styles, performance, guidance, sharpness, sampler, scheduler,
refiner): they apply to every tab.

Every callback is a plain function over values, tested without Gradio; build()
only lays the widgets out and wires them, through the `gr` module it is given,
so the layout is tested with a recording fake and the real Gradio 3.41 (pinned
by Fooocus, not installable on the CPU test machines) only at runtime. The
work itself goes to a cz_backend (the running Fooocus app, or this process).

Gradio 3.41 notes: gr.Image(type='filepath') gives a temp path; with
tool='sketch' it gives {'image', 'mask'}; gr.Tab is the tab class.
"""
import json
import os
import tempfile

from PIL import Image, ImageDraw

import cz_core
import cz_face

KEEP_LOADED = '(keep the loaded checkpoint)'
NO_REFINER = 'None'
LORA_SLOTS = 5
I2I_METHODS = {
    # label: (factor, default denoise). Fooocus Vary subtle / strong differ by the
    # denoise (0.5 / 0.85), both overridable, so one op upscale factor 1 serves both.
    'Vary (Subtle)': (1.0, 0.5),
    'Vary (Strong)': (1.0, 0.85),
    'Upscale (1.5x)': (1.5, 0.0),
    'Upscale (2x)': (2.0, 0.0),
    'Upscale (Fast 2x)': (2.0, 0.0),
}
RATIO_CUSTOM = 'Custom'


# ----------------------------------------------------------------- helpers

def parse_ratio(text):
    """'1152x896' or '1152*896' -> (1152, 896); None when not a ratio."""
    for sep in ('x', '*', '\u00d7'):
        if sep in str(text):
            a, b = str(text).split(sep, 1)
            try:
                return int(a), int(b)
            except ValueError:
                return None
    return None


def lora_entries(names, weights):
    """Dropdown names + sliders -> protocol 'loras' entries, empty slots skipped."""
    out = []
    for name, weight in zip(names, weights):
        if name and name != 'None':
            out.append(f'{name}:{float(weight):g}')
    return out


def shared_fields(model, lora_names, lora_weights, styles, performance, guidance, sharpness, sampler,
                  scheduler, refiner, refiner_switch, defaults):
    """The right column -> spec fields. A knob left at the Fooocus default is not
    sent, so the engine's own config applies and the spec stays short."""
    spec = {}
    if model and model != KEEP_LOADED:
        spec['model'] = model
    loras = lora_entries(lora_names, lora_weights)
    if loras:
        spec['loras'] = loras
    d = defaults or {}
    if styles is not None and list(styles) != list(d.get('styles', [])):
        spec['styles'] = list(styles)
    for key, value in (('performance', performance), ('sampler', sampler), ('scheduler', scheduler)):
        if value and value != d.get(key):
            spec[key] = value
    for key, value in (('guidance', guidance), ('sharpness', sharpness), ('refiner_switch', refiner_switch)):
        if value is not None and d.get(key) is not None and abs(float(value) - float(d[key])) > 1e-9:
            spec[key] = float(value)
    if refiner and refiner != NO_REFINER and refiner != d.get('refiner'):
        spec['refiner'] = refiner
    return spec


def seed_value(seed):
    try:
        seed = int(seed)
    except (TypeError, ValueError):
        return -1
    return seed if seed >= 0 else -1


def steps_value(steps):
    try:
        steps = int(steps)
    except (TypeError, ValueError):
        return None
    return steps if steps > 0 else None


def spec_gen(prompt, negative, ratio, width, height, seed, steps, detail_faces, detail_hands, shared):
    spec = {'protocol': 1, 'op': 'gen', 'prompt': prompt or ''}
    if negative:
        spec['negative'] = negative
    wh = parse_ratio(ratio) if ratio and ratio != RATIO_CUSTOM else None
    if wh is None and width and height:
        wh = (int(width), int(height))
    if wh:
        spec['width'], spec['height'] = wh
    spec['seed'] = seed_value(seed)
    if steps_value(steps):
        spec['steps'] = steps_value(steps)
    if detail_faces:
        spec['detail_faces'] = True
    if detail_hands:
        spec['detail_hands'] = True
    spec.update(shared)
    return spec


def spec_edit(image, mask, prompt, denoise, refs, seed, steps, shared):
    spec = {'protocol': 1, 'op': 'edit', 'prompt': prompt or '', 'input': image or '', 'denoise': float(denoise),
            'seed': seed_value(seed)}
    if mask:
        spec['mask'] = mask
    refs = [r for r in (refs or []) if r]
    if refs:
        spec['refs'] = refs
    if steps_value(steps):
        spec['steps'] = steps_value(steps)
    spec.update(shared)
    return spec


def spec_i2i(image, method, denoise, prompt, seed, steps, shared):
    factor, _ = I2I_METHODS.get(method, (2.0, 0.0))
    spec = {'protocol': 1, 'op': 'upscale', 'input': image or '', 'factor': factor, 'seed': seed_value(seed)}
    if method == 'Upscale (Fast 2x)':
        spec['denoise'] = 0.0
    elif denoise is not None:
        spec['denoise'] = float(denoise)
    if prompt:
        spec['prompt'] = prompt
    if steps_value(steps):
        spec['steps'] = steps_value(steps)
    spec.update(shared)
    return spec


def split_sketch(value):
    """gr.Image(tool='sketch') value -> (image path, mask path or None). Accepts the
    3.41 dict (paths or arrays) and a plain path."""
    if value is None:
        return None, None
    if isinstance(value, dict):
        image, mask = value.get('image'), value.get('mask')
    else:
        image, mask = value, None

    def as_path(x, suffix):
        if x is None or isinstance(x, str):
            return x
        path = os.path.join(tempfile.gettempdir(), f'crispz_sketch_{os.getpid()}_{id(x)}{suffix}.png')
        Image.fromarray(x).save(path)
        return path

    image, mask = as_path(image, '_image'), as_path(mask, '_mask')
    if mask:
        try:
            with Image.open(mask) as m:
                if m.convert('L').getextrema()[1] == 0:
                    mask = None  # nothing painted: an outpaint-only or a no-op, the pipeline decides
        except OSError:
            mask = None
    return image, mask


def spec_inpaint(sketch, outpaint, prompt, denoise, seed, steps, shared):
    image, mask = split_sketch(sketch)
    spec = {'protocol': 1, 'op': 'inpaint', 'input': image or '', 'prompt': prompt or '', 'seed': seed_value(seed)}
    if mask:
        spec['mask'] = mask
    if outpaint:
        spec['outpaint'] = list(outpaint)
    if denoise is not None:
        spec['denoise'] = float(denoise)
    if steps_value(steps):
        spec['steps'] = steps_value(steps)
    spec.update(shared)
    return spec


# -------------------------------------------------------------- execution

def run_batch(backend, op, spec, count):
    """count images through the backend, one call each (the protocol is one image
    per call). A fixed seed gives seed, seed+1, ... like the family studios; -1
    gives a fresh random seed every time. Stops at the first error."""
    count = max(1, int(count or 1))
    images, results = [], []
    seed = spec.get('seed', -1)
    for i in range(count):
        one = dict(spec)
        if seed is not None and seed >= 0:
            one['seed'] = seed + i
        res = backend.run(op, one)
        results.append(res)
        if not res.get('ok'):
            break
        images.extend(res.get('images', []))
    return images, status_text(results, op), results


def status_text(results, op):
    lines = []
    for res in results:
        if res.get('ok'):
            extra = f", {res['edit_mode']}" if res.get('edit_mode') else ''
            t = res.get('timings', {}).get('total_s')
            lines.append(f'{op} ok: seed {res.get("seed_used")}{extra}, {t} s, {os.path.basename(res["images"][0])}')
        else:
            lines.append(f'{op} FAILED (code {res.get("code")}): {res.get("error")}')
        for w in res.get('warnings') or []:
            lines.append(f'  warning: {w}')
    return '\n'.join(f'- {ln}' if not ln.startswith('  ') else ln for ln in lines) or '- nothing ran'


def annotate_faces(path, faces):
    """A copy of the image with the boxes and mouth points drawn."""
    with Image.open(path) as im:
        image = im.convert('RGB')
    draw = ImageDraw.Draw(image)
    for n, f in enumerate(faces):
        x1, y1, x2, y2 = f['box']
        draw.rectangle([x1, y1, x2, y2], outline=(0, 255, 128), width=max(2, image.width // 300))
        mx, my = f['mouth']
        draw.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill=(255, 64, 64))
        draw.text((x1 + 3, y1 + 3), f'{n + 1} ({f["score"]:.2f})', fill=(0, 255, 128))
    out = os.path.join(tempfile.gettempdir(), f'crispz_faces_{os.getpid()}_{abs(hash(path))}.png')
    image.save(out)
    return out


def run_faces(backend, image_a, image_b):
    """Detect on A (annotated image + JSON); with B, the cosine similarity of the
    biggest faces: the family's identity check between two renders."""
    if not image_a:
        return None, {'ok': False, 'error': 'drop an image first'}, ''
    res = backend.run('faces', {'protocol': 1, 'op': 'faces', 'input': image_a})
    if not res.get('ok'):
        return None, res, f'FAILED (code {res.get("code")}): {res.get("error")}'
    annotated = annotate_faces(image_a, res['faces']) if res['faces'] else image_a
    for f in res['faces']:
        f['embedding'] = f'{len(f["embedding"])} floats (hidden here)'
    text = f'{res["count"]} face(s) found'
    if image_b:
        other = backend.run('faces', {'protocol': 1, 'op': 'faces', 'input': image_b})
        if other.get('ok') and other['faces'] and res['count']:
            raw = backend.run('faces', {'protocol': 1, 'op': 'faces', 'input': image_a})
            sim = cz_face.similarity(raw['faces'][0]['embedding'], other['faces'][0]['embedding'])
            verdict = 'same person' if sim >= 0.5 else 'different' if sim < 0.3 else 'unsure'
            text += f'; similarity with B: {sim:.3f} ({verdict}, ArcFace cosine, 0.5 is the usual bar)'
        elif other.get('ok'):
            text += '; no face in B'
        else:
            text += f'; B failed: {other.get("error")}'
    if res.get('warnings'):
        text += '. ' + '; '.join(res['warnings'])
    return annotated, res, text


# ------------------------------------------------------------------ layout

def build(gr, backend, cfg=None):
    """The Blocks. backend: a cz_backend; cfg: cz_core.load_config()."""
    cfg = cfg or cz_core.load_config()
    caps = backend.caps()
    if not caps.get('ok'):
        cz_core.log(f'caps unavailable at start ({caps.get("error")}): empty lists until Refresh')
    options = caps.get('options') or {}
    defaults = options.get('defaults') or {}
    models = [KEEP_LOADED] + list(caps.get('models') or [])
    loras = ['None'] + list(caps.get('loras') or [])
    ratios = list(options.get('aspect_ratios') or []) + [RATIO_CUSTOM]
    default_ratio = defaults.get('aspect_ratio') if defaults.get('aspect_ratio') in ratios else ratios[0]
    max_refs = int((caps.get('supports') or {}).get('max_refs') or 4)
    faces_ok = bool((caps.get('supports') or {}).get('faces'))

    def tab(label):
        return gr.Tab(label)

    with gr.Blocks(title=f'{cz_core.TOOL} {cz_core.VERSION}', analytics_enabled=False) as blocks:
        gr.Markdown(f'## crispz-sdxl {cz_core.VERSION}  ·  {backend.describe()}  ·  outputs in `{cz_core.out_dir(cfg)}`')
        with gr.Row():
            with gr.Column(scale=3):
                with gr.Tabs():
                    # ---- Text to Image
                    with tab('Text to Image'):
                        t2i_prompt = gr.Textbox(label='Prompt', lines=3,
                                                placeholder='what to render; <lora:name:0.8> tags are accepted')
                        t2i_negative = gr.Textbox(label='Negative', lines=1, value=defaults.get('negative', ''))
                        with gr.Row():
                            t2i_ratio = gr.Dropdown(choices=ratios, value=default_ratio, label='Aspect ratio')
                            t2i_width = gr.Slider(256, 2048, value=1024, step=8, label='Width (Custom)')
                            t2i_height = gr.Slider(256, 2048, value=1024, step=8, label='Height (Custom)')
                        with gr.Row():
                            t2i_seed = gr.Number(value=-1, label='Seed (-1 random)', precision=0)
                            t2i_steps = gr.Number(value=0, label='Steps (0 = performance preset)', precision=0)
                            t2i_count = gr.Slider(1, 8, value=1, step=1, label='Images')
                        with gr.Row():
                            t2i_faces = gr.Checkbox(label='Detail faces (Enhance)', value=False)
                            t2i_hands = gr.Checkbox(label='Detail hands (Enhance)', value=False)
                        t2i_button = gr.Button('Generate', variant='primary')
                        t2i_gallery = gr.Gallery(label='Results', columns=4, height=420)
                        t2i_status = gr.Markdown('')
                        t2i_json = gr.JSON(label='Result', visible=True)
                    # ---- Edit or Image Prompt
                    with tab('Edit or Image Prompt'):
                        gr.Markdown('SDXL has no instruction editing: the prompt describes the result. Without a mask: '
                                    'Vary (Strong) on the input at the chosen denoise, the refs guide as Image Prompt. '
                                    'With a mask: inpaint of the white area.')
                        with gr.Row():
                            ed_image = gr.Image(label='Input image', type='filepath')
                            ed_mask = gr.Image(label='Mask (optional, white = edit)', type='filepath')
                        ed_prompt = gr.Textbox(label='Prompt (the result)', lines=2)
                        with gr.Row():
                            ed_denoise = gr.Slider(0.05, 1.0, value=0.6, step=0.05, label='Denoise (how far from the input)')
                            ed_seed = gr.Number(value=-1, label='Seed (-1 random)', precision=0)
                            ed_steps = gr.Number(value=0, label='Steps (0 = preset)', precision=0)
                            ed_count = gr.Slider(1, 8, value=1, step=1, label='Images')
                        with gr.Row():
                            ed_refs = [gr.Image(label=f'Ref {i + 1} (Image Prompt)', type='filepath') for i in range(max_refs)]
                        ed_button = gr.Button('Edit', variant='primary')
                        ed_gallery = gr.Gallery(label='Results', columns=4, height=420)
                        ed_status = gr.Markdown('')
                        ed_json = gr.JSON(label='Result')
                    # ---- Image to Image
                    with tab('Image to Image, refine, upscale'):
                        i2i_image = gr.Image(label='Input image', type='filepath')
                        with gr.Row():
                            i2i_method = gr.Radio(choices=list(I2I_METHODS), value='Upscale (2x)', label='Method')
                            i2i_denoise = gr.Slider(0.0, 1.0, value=0.0, step=0.05,
                                                    label='Denoise (Vary: 0.5 subtle, 0.85 strong; Upscale: 0 = fast)')
                        i2i_prompt = gr.Textbox(label='Prompt (optional, guides Vary)', lines=2)
                        with gr.Row():
                            i2i_seed = gr.Number(value=-1, label='Seed (-1 random)', precision=0)
                            i2i_steps = gr.Number(value=0, label='Steps (0 = preset)', precision=0)
                            i2i_count = gr.Slider(1, 8, value=1, step=1, label='Images')
                        i2i_button = gr.Button('Run', variant='primary')
                        i2i_gallery = gr.Gallery(label='Results', columns=4, height=420)
                        i2i_status = gr.Markdown('')
                        i2i_json = gr.JSON(label='Result')
                    # ---- Inpaint, Outpaint
                    with tab('Inpaint, Outpaint'):
                        gr.Markdown('Paint the area to redraw (white), or tick outpaint directions, or both.')
                        inp_sketch = gr.Image(label='Image and mask', type='filepath', tool='sketch', height=480)
                        with gr.Row():
                            directions = list(options.get('outpaint') or ['Left', 'Right', 'Top', 'Bottom'])
                            inp_outpaint = gr.CheckboxGroup(choices=directions, label='Outpaint')
                            inp_denoise = gr.Slider(0.1, 1.0, value=1.0, step=0.05, label='Inpaint strength')
                        inp_prompt = gr.Textbox(label='Prompt (what goes in the area)', lines=2)
                        with gr.Row():
                            inp_seed = gr.Number(value=-1, label='Seed (-1 random)', precision=0)
                            inp_steps = gr.Number(value=0, label='Steps (0 = preset)', precision=0)
                            inp_count = gr.Slider(1, 8, value=1, step=1, label='Images')
                        inp_button = gr.Button('Inpaint', variant='primary')
                        inp_gallery = gr.Gallery(label='Results', columns=4, height=420)
                        inp_status = gr.Markdown('')
                        inp_json = gr.JSON(label='Result')
                    # ---- Faces
                    with tab('Faces'):
                        gr.Markdown('insightface detection and ArcFace embeddings, as in the family. B is optional: '
                                    'the similarity between the biggest faces of A and B.'
                                    + ('' if faces_ok else '  **No detector on this backend: install insightface.**'))
                        with gr.Row():
                            fc_a = gr.Image(label='Image A', type='filepath')
                            fc_b = gr.Image(label='Image B (optional)', type='filepath')
                        fc_button = gr.Button('Detect', variant='primary')
                        fc_out = gr.Image(label='Faces found', type='filepath')
                        fc_text = gr.Markdown('')
                        fc_json = gr.JSON(label='Faces')
                    # ---- Settings
                    with tab('Settings'):
                        gr.Markdown(f'Backend: **{backend.describe()}**. Output root: `{cz_core.out_dir(cfg)}` '
                                    '(crispz.out_dir in config.txt). Protocol endpoints: cli_caps, cli_gen, '
                                    'cli_edit, cli_faces.')
                        st_refresh = gr.Button('Refresh capabilities')
                        st_caps = gr.JSON(label='caps', value=_caps_for_display(caps))
            # ---- shared right column
            with gr.Column(scale=1):
                gr.Markdown('### Model')
                sh_model = gr.Dropdown(choices=models, value=KEEP_LOADED, label='Checkpoint (SDXL only)')
                sh_lora_names, sh_lora_weights = [], []
                for i in range(LORA_SLOTS):
                    with gr.Row():
                        sh_lora_names.append(gr.Dropdown(choices=loras, value='None', label=f'LoRA {i + 1}', scale=3))
                        sh_lora_weights.append(gr.Slider(-2.0, 2.0, value=1.0, step=0.05, label='weight', scale=1))
                with gr.Accordion('Advanced (Fooocus)', open=False):
                    sh_styles = gr.Dropdown(choices=list(options.get('styles') or []),
                                            value=list(defaults.get('styles') or []), multiselect=True, label='Styles')
                    sh_performance = gr.Dropdown(choices=list(options.get('performances') or []),
                                                 value=defaults.get('performance'), label='Performance')
                    sh_guidance = gr.Slider(1.0, 30.0, value=float(defaults.get('guidance', 4.0)), step=0.1,
                                            label='Guidance (CFG)')
                    sh_sharpness = gr.Slider(0.0, 30.0, value=float(defaults.get('sharpness', 2.0)), step=0.1,
                                             label='Sharpness')
                    sh_sampler = gr.Dropdown(choices=list(options.get('samplers') or []), value=defaults.get('sampler'),
                                             label='Sampler')
                    sh_scheduler = gr.Dropdown(choices=list(options.get('schedulers') or []), value=defaults.get('scheduler'),
                                               label='Scheduler')
                    sh_refiner = gr.Dropdown(choices=[NO_REFINER] + list(caps.get('models') or []),
                                             value=defaults.get('refiner') or NO_REFINER, label='Refiner')
                    sh_refiner_switch = gr.Slider(0.1, 1.0, value=float(defaults.get('refiner_switch', 0.5)), step=0.05,
                                                  label='Refiner switch')

        shared_inputs = [sh_model] + sh_lora_names + sh_lora_weights
        shared_inputs += [sh_styles, sh_performance, sh_guidance, sh_sharpness, sh_sampler, sh_scheduler, sh_refiner,
                          sh_refiner_switch]

        def unpack_shared(values):
            model = values[0]
            names = values[1:1 + LORA_SLOTS]
            weights = values[1 + LORA_SLOTS:1 + 2 * LORA_SLOTS]
            rest = values[1 + 2 * LORA_SLOTS:]
            return shared_fields(model, names, weights, *rest, defaults)

        def on_t2i(prompt, negative, ratio, width, height, seed, steps, count, faces, hands, *shared):
            spec = spec_gen(prompt, negative, ratio, width, height, seed, steps, faces, hands, unpack_shared(shared))
            return run_batch(backend, 'gen', spec, count)

        def on_edit(image, mask, prompt, denoise, seed, steps, count, *rest):
            refs, shared = list(rest[:max_refs]), rest[max_refs:]
            spec = spec_edit(image, mask, prompt, denoise, refs, seed, steps, unpack_shared(shared))
            return run_batch(backend, 'edit', spec, count)

        def on_i2i(image, method, denoise, prompt, seed, steps, count, *shared):
            spec = spec_i2i(image, method, denoise, prompt, seed, steps, unpack_shared(shared))
            return run_batch(backend, 'upscale', spec, count)

        def on_inpaint(sketch, outpaint, prompt, denoise, seed, steps, count, *shared):
            spec = spec_inpaint(sketch, outpaint, prompt, denoise, seed, steps, unpack_shared(shared))
            return run_batch(backend, 'inpaint', spec, count)

        def on_faces(a, b):
            return run_faces(backend, a, b)

        def on_refresh():
            return _caps_for_display(backend.caps())

        def sync_denoise(method):
            return gr.update(value=I2I_METHODS.get(method, (2.0, 0.0))[1])

        t2i_button.click(on_t2i, inputs=[t2i_prompt, t2i_negative, t2i_ratio, t2i_width, t2i_height, t2i_seed, t2i_steps,
                                         t2i_count, t2i_faces, t2i_hands] + shared_inputs,
                         outputs=[t2i_gallery, t2i_status, t2i_json])
        ed_button.click(on_edit, inputs=[ed_image, ed_mask, ed_prompt, ed_denoise, ed_seed, ed_steps, ed_count] + ed_refs
                        + shared_inputs, outputs=[ed_gallery, ed_status, ed_json])
        i2i_method.change(sync_denoise, inputs=i2i_method, outputs=i2i_denoise)
        i2i_button.click(on_i2i, inputs=[i2i_image, i2i_method, i2i_denoise, i2i_prompt, i2i_seed, i2i_steps, i2i_count]
                         + shared_inputs, outputs=[i2i_gallery, i2i_status, i2i_json])
        inp_button.click(on_inpaint, inputs=[inp_sketch, inp_outpaint, inp_prompt, inp_denoise, inp_seed, inp_steps, inp_count]
                         + shared_inputs, outputs=[inp_gallery, inp_status, inp_json])
        fc_button.click(on_faces, inputs=[fc_a, fc_b], outputs=[fc_out, fc_json, fc_text])
        st_refresh.click(on_refresh, inputs=[], outputs=[st_caps])

        if getattr(backend, 'name', '') == 'local':
            # Standalone: this process owns the engine, so the family endpoints live
            # here too (crispz-dataset-studio, czp). As a client of the Fooocus app
            # they are already there, one hop away; binding them again would loop.
            import cz_protocol
            cz_protocol.bind_gradio(gr)
    blocks.cz_handlers = {'t2i': on_t2i, 'edit': on_edit, 'i2i': on_i2i, 'inpaint': on_inpaint, 'faces': on_faces,
                          'refresh': on_refresh, 'sync_denoise': sync_denoise}
    return blocks


def _caps_for_display(caps):
    """caps without the long lists, for the Settings tab."""
    if not isinstance(caps, dict):
        return caps
    shown = dict(caps)
    for key in ('models', 'loras'):
        if isinstance(shown.get(key), list):
            shown[key] = f'{len(shown[key])} entries'
    if isinstance(shown.get('options'), dict):
        shown['options'] = {k: (f'{len(v)} entries' if isinstance(v, list) else v) for k, v in shown['options'].items()}
    return json.loads(json.dumps(shown))
