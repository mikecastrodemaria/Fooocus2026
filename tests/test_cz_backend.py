"""crispz-sdxl: cz_backend on CPU. RemoteBackend against a fake Fooocus HTTP
server, LocalBackend with the fake engine, choose() between the two.

Run:  python -m pytest tests/test_cz_backend.py -q
"""
import json
import os
import shutil
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest import mock

sys.argv = sys.argv[:1]

import cz_backend  # noqa: E402
import modules.config as cfg  # noqa: E402


class FakeApp(BaseHTTPRequestHandler):
    calls = []

    def log_message(self, *a):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get('Content-Length') or 0)))
        name = self.path.rsplit('/', 1)[1]
        spec = json.loads(body['data'][0]) if body['data'][0] else {}
        FakeApp.calls.append((name, spec))
        if name == 'cli_caps':
            out = {'ok': True, 'tool': 'crispz-sdxl', 'version': '0.1.0', 'engine': {'tool': 'fooocus2026'},
                   'models': ['a.safetensors'], 'loras': [], 'supports': {'max_refs': 4, 'faces': True}, 'options': {}}
        elif name in ('cli_gen', 'cli_edit', 'cli_faces'):
            out = {'ok': True, 'tool': 'crispz-sdxl', 'images': ['/x/1.png'], 'seed_used': spec.get('seed', 1), 'op': spec['op']}
        else:
            self.send_response(404)
            self.end_headers()
            return
        b = json.dumps({'data': [json.dumps(out)]}).encode()
        self.send_response(200)
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)


class TestRemote(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(('127.0.0.1', 0), FakeApp)
        cls.url = f'http://127.0.0.1:{cls.httpd.server_address[1]}'
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()

    def test_ops_go_to_their_endpoints(self):
        b = cz_backend.RemoteBackend(self.url)
        self.assertEqual(b.caps()['tool'], 'crispz-sdxl')
        FakeApp.calls.clear()
        for op, endpoint in (('gen', 'cli_gen'), ('upscale', 'cli_gen'), ('inpaint', 'cli_gen'), ('edit', 'cli_edit'),
                             ('faces', 'cli_faces')):
            res = b.run(op, {'protocol': 1, 'prompt': 'x'})
            self.assertEqual((res['ok'], res['op']), (True, op))
            self.assertEqual(FakeApp.calls[-1][0], endpoint)
        self.assertEqual(b.run('bidule', {})['code'], 3)
        self.assertIn('instance at', b.describe())

    def test_a_dead_url_answers_an_error_dict(self):
        b = cz_backend.RemoteBackend('http://127.0.0.1:9')
        self.assertFalse(b.caps()['ok'])
        res = b.run('gen', {'protocol': 1, 'prompt': 'x'})
        self.assertEqual((res['ok'], res['code']), (False, 1))

    def test_choose_prefers_a_running_instance_and_falls_back(self):
        self.assertIsInstance(cz_backend.choose(url=self.url), cz_backend.RemoteBackend)
        with mock.patch.dict(os.environ, {'CRISPZ_FAKE_ENGINE': '1'}):
            self.assertIsInstance(cz_backend.choose(url='http://127.0.0.1:9'), cz_backend.LocalBackend)
            self.assertIsInstance(cz_backend.choose(url=self.url, local=True), cz_backend.LocalBackend)
        with self.assertRaises(SystemExit):
            cz_backend.choose(remote='http://127.0.0.1:9')


class TestLocal(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix='czb_')
        self.env = mock.patch.dict(os.environ, {'CRISPZ_FAKE_ENGINE': '1', 'CRISPZ_OUT_DIR': self.dir,
                                                'CRISPZ_CONFIG': os.path.join(self.dir, 'none.txt')})
        self.env.start()
        self.lists = mock.patch.multiple(cfg, model_filenames=['sdxl/a.safetensors'], lora_filenames=[])
        self.lists.start()
        self.scan = mock.patch.object(cfg, 'update_files', lambda: None)
        self.scan.start()

    def tearDown(self):
        self.scan.stop()
        self.lists.stop()
        self.env.stop()
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_caps_gen_and_faces_in_process(self):
        b = cz_backend.LocalBackend()
        caps = b.caps()
        self.assertEqual((caps['tool'], caps['route'], caps['engine']['fake']), ('crispz-sdxl', 'local', True))
        self.assertIn('styles', caps['options'])
        res = b.run('gen', {'protocol': 1, 'prompt': 'a cat', 'width': 256, 'height': 256, 'seed': 1})
        self.assertTrue(res['ok'], res)
        self.assertTrue(os.path.isfile(res['images'][0]))
        res = b.run('faces', {'protocol': 1, 'input': res['images'][0]})
        self.assertEqual(res['count'], 1)
        self.assertEqual(b.run('gen', {'protocol': 1, 'prompt': ''})['code'], 2)
        self.assertIn('FAKE', b.describe())
        self.assertTrue(any(r.endswith(os.path.basename(self.dir)) for r in cz_backend.output_roots(b)))


if __name__ == '__main__':
    unittest.main()
