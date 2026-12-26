"""crispz-sdxl: the family UI on CPU. The callbacks as plain functions over a
LocalBackend with the fake engine, and the layout through a recording fake of
the gradio module (the pinned Gradio 3.41.2 does not install on Python 3.13).

Run:  python -m pytest tests/test_cz_ui.py -q
"""
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np
from PIL import Image

sys.argv = sys.argv[:1]

import cz_backend  # noqa: E402
import cz_pipeline  # noqa: E402
import cz_protocol  # noqa: E402
import cz_ui  # noqa: E402
import modules.config as cfg  # noqa: E402

DEFAULTS = {'styles': ['Fooocus V2'], 'performance': 'Quality', 'guidance': 4.0, 'sharpness': 2.0,
            'sampler': 'dpmpp_2m_sde_gpu', 'scheduler': 'karras', 'refiner': 'None', 'refiner_switch': 0.5}


class FakeComponent:
    def __init__(self, kind, *args, **kwargs):
        self.kind, self.args, self.kwargs = kind, args, kwargs
        self.events = []

    def __enter__(self):
        FakeGr.stack.append(self)
        return self

    def __exit__(self, *a):
        FakeGr.stack.pop()
        return False

    def _bind(self, name, fn, inputs=None, outputs=None, **kw):
        self.events.append((name, fn, inputs, outputs))
        FakeGr.events.append((self.kind, self.kwargs.get('label') or (self.args[0] if self.args else ''), name, fn))

    def click(self, fn, **kw):
        self._bind('click', fn, **kw)

    def change(self, fn, **kw):
        self._bind('change', fn, **kw)

    def queue(self, **kw):
        return self


class FakeGr:
    """gr.X(...) records a component; `with` nests; update() is a dict."""
    stack = []
    components = []
    events = []

    def __getattr__(self, name):
        def make(*args, **kwargs):
            c = FakeComponent(name, *args, **kwargs)
            FakeGr.components.append(c)
            return c
        return make

    @staticmethod
    def update(**kw):
        return kw


class UICase(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix='czui_')
        self.env = mock.patch.dict(os.environ, {'CRISPZ_FAKE_ENGINE': '1', 'CRISPZ_OUT_DIR': self.dir,
                                                'CRISPZ_CONFIG': os.path.join(self.dir, 'none.txt')})
        self.env.start()
        self.lists = mock.patch.multiple(cfg, model_filenames=['sdxl/juggernautXL.safetensors'],
                                         lora_filenames=['styles/ink.safetensors'])
        self.lists.start()
        # fooocus_protocol._load_config() rescans the model folders: keep the patched lists
        self.scan = mock.patch.object(cfg, 'update_files', lambda: None)
        self.scan.start()
        self.backend = cz_backend.LocalBackend()
        self.src = os.path.join(self.dir, 'in.png')
        Image.new('RGB', (64, 48), (10, 20, 30)).save(self.src)

    def tearDown(self):
        self.scan.stop()
        self.lists.stop()
        self.env.stop()
        shutil.rmtree(self.dir, ignore_errors=True)


class TestSpecs(UICase):
    def test_shared_fields_send_only_what_differs_from_the_defaults(self):
        shared = cz_ui.shared_fields(cz_ui.KEEP_LOADED, ['None'] * 5, [1.0] * 5, ['Fooocus V2'], 'Quality', 4.0, 2.0,
                                     'dpmpp_2m_sde_gpu', 'karras', 'None', 0.5, DEFAULTS)
        self.assertEqual(shared, {})
        shared = cz_ui.shared_fields('sdxl/juggernautXL.safetensors', ['styles/ink.safetensors', 'None', 'None', 'None', 'None'],
                                     [0.7, 1, 1, 1, 1], ['Fooocus V2', 'Fooocus Cinematic'], 'Speed', 7.0, 2.0,
                                     'euler', 'karras', 'sdxl/juggernautXL.safetensors', 0.8, DEFAULTS)
        self.assertEqual(shared, {'model': 'sdxl/juggernautXL.safetensors', 'loras': ['styles/ink.safetensors:0.7'],
                                  'styles': ['Fooocus V2', 'Fooocus Cinematic'], 'performance': 'Speed', 'guidance': 7.0,
                                  'sampler': 'euler', 'refiner': 'sdxl/juggernautXL.safetensors', 'refiner_switch': 0.8})

    def test_gen_spec_ratio_seed_and_steps(self):
        spec = cz_ui.spec_gen('a cat', 'blurry', '1152x896', 1024, 1024, -1, 0, True, False, {'styles': ['Fooocus V2']})
        self.assertEqual((spec['width'], spec['height'], spec['seed'], spec['detail_faces']), (1152, 896, -1, True))
        self.assertNotIn('steps', spec)
        spec = cz_ui.spec_gen('a cat', '', cz_ui.RATIO_CUSTOM, 640, 1024, 7, 20, False, False, {})
        self.assertEqual((spec['width'], spec['height'], spec['seed'], spec['steps']), (640, 1024, 7, 20))

    def test_i2i_methods_map_to_factor_and_denoise(self):
        self.assertEqual(cz_ui.spec_i2i(self.src, 'Vary (Strong)', 0.85, '', -1, 0, {})['factor'], 1.0)
        self.assertEqual(cz_ui.spec_i2i(self.src, 'Upscale (1.5x)', 0.3, '', -1, 0, {})['factor'], 1.5)
        self.assertEqual(cz_ui.spec_i2i(self.src, 'Upscale (Fast 2x)', 0.7, '', -1, 0, {})['denoise'], 0.0)

    def test_sketch_values_are_split_and_an_unpainted_mask_is_dropped(self):
        black = np.zeros((48, 64, 3), dtype=np.uint8)
        painted = black.copy()
        painted[0:10, 0:10] = 255
        image, mask = cz_ui.split_sketch({'image': self.src, 'mask': black})
        self.assertEqual((image, mask), (self.src, None))
        image, mask = cz_ui.split_sketch({'image': np.array(Image.open(self.src)), 'mask': painted})
        self.assertTrue(os.path.isfile(image) and os.path.isfile(mask))
        self.assertEqual(cz_ui.split_sketch(self.src), (self.src, None))
        self.assertEqual(cz_ui.split_sketch(None), (None, None))
        spec = cz_ui.spec_inpaint({'image': self.src, 'mask': black}, ['Left', 'Right'], 'sky', 1.0, -1, 0, {})
        self.assertEqual((spec['outpaint'], 'mask' in spec), (['Left', 'Right'], False))


class TestCallbacks(UICase):
    def test_a_batch_increments_a_fixed_seed(self):
        spec = cz_ui.spec_gen('a cat', '', '256x256', 0, 0, 5, 0, False, False, {})
        images, status, results = cz_ui.run_batch(self.backend, 'gen', spec, 3)
        self.assertEqual([r['seed_used'] for r in results], [5, 6, 7])
        self.assertEqual(len(images), 3)
        self.assertIn('gen ok: seed 5', status)
        self.assertIn('FAKE', status)

    def test_a_failure_stops_the_batch_and_is_reported(self):
        images, status, results = cz_ui.run_batch(self.backend, 'gen', {'protocol': 1, 'prompt': ''}, 3)
        self.assertEqual((images, len(results)), ([], 1))
        self.assertIn('FAILED (code 2)', status)

    def test_extras_reach_the_engine_and_bad_ones_are_refused(self):
        spec = cz_ui.spec_gen('a cat', '', '256x256', 0, 0, 1, 0, False, False,
                              {'styles': ['Fooocus V2', 'Fooocus Cinematic'], 'performance': 'Speed', 'guidance': 7.0})
        images, status, results = cz_ui.run_batch(self.backend, 'gen', spec, 1)
        self.assertTrue(results[0]['ok'], status)
        self.assertEqual(results[0]['extras']['performance'], 'Speed')
        import cz_imageio
        meta = cz_imageio.read_meta(images[0])
        self.assertEqual((meta['styles'], meta['performance'], meta['guidance']),
                         (['Fooocus V2', 'Fooocus Cinematic'], 'Speed', 7.0))
        res = self.backend.run('gen', dict(spec, styles=['Nope Style']))
        self.assertEqual(res['code'], 2)
        self.assertIn('unknown style', res['error'])
        self.assertEqual(self.backend.run('gen', dict(spec, guidance=99))['code'], 2)

    def test_outpaint_without_a_mask_grows_the_canvas(self):
        spec = cz_ui.spec_inpaint({'image': self.src, 'mask': None}, ['Left', 'Bottom'], 'sky', 1.0, 3, 0, {})
        images, status, results = cz_ui.run_batch(self.backend, 'inpaint', spec, 1)
        self.assertTrue(results[0]['ok'], status)
        with Image.open(images[0]) as im:
            self.assertEqual(im.size, (64 + 19, 48 + 14))
        self.assertEqual(results[0]['extras']['outpaint'], ['Left', 'Bottom'])

    def test_edit_through_the_ui_spec(self):
        spec = cz_ui.spec_edit(self.src, None, 'night', 0.4, [self.src, None, None, None], 2, 0, {})
        images, status, results = cz_ui.run_batch(self.backend, 'edit', spec, 1)
        self.assertTrue(results[0]['ok'], status)
        self.assertEqual((results[0]['edit_mode'], results[0]['refs_used']), ('img2img', 1))

    def test_faces_annotates_and_compares(self):
        other = os.path.join(self.dir, 'b.png')
        Image.new('RGB', (64, 48), (200, 20, 30)).save(other)
        annotated, res, text = cz_ui.run_faces(self.backend, self.src, other)
        self.assertTrue(os.path.isfile(annotated) and annotated != self.src)
        self.assertEqual(res['count'], 1)
        self.assertIn('similarity with B', text)
        self.assertIn('floats (hidden here)', res['faces'][0]['embedding'])
        self.assertEqual(cz_ui.run_faces(self.backend, None, None)[2], '')


class TestLayout(UICase):
    def setUp(self):
        super().setUp()
        # bind_gradio() switches cz_protocol.ROUTE to 'remote' for the process: undo it after
        self.route = mock.patch.object(cz_protocol, 'ROUTE', cz_protocol.ROUTE)
        self.route.start()
        FakeGr.components.clear()
        FakeGr.events.clear()

    def tearDown(self):
        self.route.stop()
        super().tearDown()

    def test_build_lays_out_the_family_tabs_and_wires_every_button(self):
        blocks = cz_ui.build(FakeGr(), self.backend)
        tabs = [c.args[0] for c in FakeGr.components if c.kind == 'Tab']
        self.assertEqual(tabs, ['Text to Image', 'Edit or Image Prompt', 'Image to Image, refine, upscale',
                                'Inpaint, Outpaint', 'Faces', 'Settings'])
        clicks = [(kind, label) for kind, label, name, fn in FakeGr.events if name == 'click']
        self.assertEqual([lbl for kind, lbl in clicks if kind == 'Button'],
                         ['Generate', 'Edit', 'Run', 'Inpaint', 'Detect', 'Refresh capabilities', '', '', '', ''])
        lora_boxes = [c for c in FakeGr.components if c.kind == 'Dropdown' and str(c.kwargs.get('label', '')).startswith('LoRA')]
        self.assertEqual(len(lora_boxes), cz_ui.LORA_SLOTS)
        model = next(c for c in FakeGr.components if c.kwargs.get('label', '').startswith('Checkpoint'))
        self.assertEqual(model.kwargs['choices'], [cz_ui.KEEP_LOADED, 'sdxl/juggernautXL.safetensors'])
        sketch = next(c for c in FakeGr.components if c.kwargs.get('tool') == 'sketch')
        self.assertEqual(sketch.kwargs['type'], 'filepath')
        # the hidden protocol endpoints are bound in standalone mode (4 unlabeled buttons above)
        self.assertEqual([lbl for kind, lbl in clicks if kind == 'Button'].count(''), 4)
        # the handlers run end to end with the fake engine
        shared = [cz_ui.KEEP_LOADED] + ['None'] * 5 + [1.0] * 5
        shared += [['Fooocus V2'], 'Quality', 4.0, 2.0, 'dpmpp_2m_sde_gpu', 'karras', 'None', 0.5]
        images, status, results = blocks.cz_handlers['t2i']('a cat', '', '256x256', 0, 0, 1, 0, 1, False, False, *shared)
        self.assertEqual(len(images), 1, status)
        self.assertEqual(blocks.cz_handlers['sync_denoise']('Vary (Strong)'), {'value': 0.85})
        refreshed = blocks.cz_handlers['refresh']()
        self.assertEqual((refreshed['tool'], refreshed['models']), ('crispz-sdxl', '1 entries'))

    def test_a_remote_backend_does_not_bind_the_endpoints_again(self):
        class Remote:
            name = 'remote'

            def describe(self):
                return 'remote'

            def caps(self):
                return {'ok': True, 'models': [], 'loras': [], 'options': {}, 'supports': {}}
        cz_ui.build(FakeGr(), Remote())
        self.assertEqual([lbl for kind, lbl, name, fn in FakeGr.events if kind == 'Button' and name == 'click'].count(''), 0)


class TestExtrasMapping(UICase):
    def test_extras_land_on_the_snapshot_by_name(self):
        import modules.task_args as task_args
        args, idx = task_args.build(prompt='x', seed=1)
        extras = cz_pipeline.validate_extras({'styles': ['Fooocus V2'], 'performance': 'Speed', 'guidance': 7, 'sharpness': 3,
                                              'sampler': 'euler', 'scheduler': 'karras', 'refiner_switch': 0.7,
                                              'outpaint': 'Left, Top', 'refiner': 'juggernaut'})
        warnings = []
        cz_pipeline.apply_extras(args, extras, warnings)
        self.assertEqual((args[idx['styles']], args[idx['performance']], args[idx['cfg']], args[idx['sharpness']]),
                         (['Fooocus V2'], 'Speed', 7.0, 3.0))
        self.assertEqual((args[idx['sampler']], args[idx['refiner_switch']], args[idx['outpaint_selections']]),
                         ('euler', 0.7, ['Left', 'Top']))
        self.assertEqual(args[idx['refiner']], 'sdxl/juggernautXL.safetensors')
        with self.assertRaises(cz_pipeline.ProtocolError):
            cz_pipeline.validate_extras({'outpaint': ['Up']})
        with self.assertRaises(cz_pipeline.ProtocolError):
            cz_pipeline.validate_extras({'refiner': 'juggernaut'}, route='remote')


if __name__ == '__main__':
    unittest.main()
