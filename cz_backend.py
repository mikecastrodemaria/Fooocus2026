"""crispz-sdxl: where the UI sends its work.

Two backends answer the same four calls (caps, gen, edit, faces; upscale and
inpaint ride gen as in the protocol):

  RemoteBackend(url)  the running Fooocus2026 app, through its hidden endpoints
                      (POST /run/cli_*, Gradio 3.41). One GPU, one queue: the
                      family UI waits behind the user's own renders, and the
                      checkpoint stays the one loaded there unless
                      crispz.allow_model_switch is set.
  LocalBackend()      this process: cz_pipeline over the Fooocus worker, loaded
                      on first use (torch), or the fake engine when
                      CRISPZ_FAKE_ENGINE=1. Standalone use, without run.bat.

choose() probes the instance first and falls back to the local engine, saying
which one it picked on the console: two engines on one GPU is the thing to
avoid, and a silent fallback would hide it (lot 2 lesson, 2026-10-31).
"""
import json
import os

import cz_core
import fooocus_protocol as fp

ENDPOINT = {'gen': 'cli_gen', 'upscale': 'cli_gen', 'inpaint': 'cli_gen', 'edit': 'cli_edit', 'faces': 'cli_faces'}


def _error(e):
    if isinstance(e, fp.ProtocolError):
        return {'ok': False, 'error': str(e), 'code': e.code}
    return {'ok': False, 'error': f'{type(e).__name__}: {e}', 'code': 1}


class RemoteBackend:
    name = 'remote'

    def __init__(self, url, timeout=3600):
        self.url = url.rstrip('/')
        self.timeout = timeout

    def describe(self):
        return f'Fooocus2026 instance at {self.url}'

    def caps(self):
        try:
            caps = fp.gradio_call(self.url, 'cli_caps', '{}', 10)
        except Exception as e:
            return _error(e)
        return caps if isinstance(caps, dict) else {'ok': False, 'error': 'cli_caps did not answer an object', 'code': 1}

    def run(self, op, spec):
        if op not in ENDPOINT:
            return {'ok': False, 'error': f'unknown op {op!r}', 'code': 3}
        try:
            res = fp.gradio_call(self.url, ENDPOINT[op], json.dumps(dict(spec, op=op)), self.timeout)
        except Exception as e:
            return {'ok': False, 'error': f'remote call to {self.url}/run/{ENDPOINT[op]} failed: {e}', 'code': 1}
        return res if isinstance(res, dict) else {'ok': False, 'error': f'unexpected reply: {str(res)[:200]}', 'code': 1}


class LocalBackend:
    name = 'local'

    def __init__(self, timeout=3600):
        self.timeout = timeout
        self._ready = False

    def describe(self):
        fake = cz_core.fake_engine_enabled()
        return 'FAKE engine in this process (placeholder images)' if fake else 'SDXL engine in this process'

    def _prepare(self):
        """Config and model lists once; the worker thread (torch) on the first op
        that needs it, never for caps or faces."""
        if not self._ready:
            fp._load_config()
            self._ready = True

    def caps(self):
        import cz_protocol
        try:
            self._prepare()
            caps = cz_protocol.caps_dict()
            caps['route'] = 'local'
            return caps
        except Exception as e:
            return _error(e)

    def run(self, op, spec):
        import cz_pipeline
        try:
            self._prepare()
            if op != 'faces' and not cz_core.fake_engine_enabled():
                fp._load_backend()
            res = cz_pipeline.generate(dict(spec), op, route='local', timeout=self.timeout)
            res['route'] = 'local'
            return res
        except Exception as e:
            return _error(e)


def choose(remote=None, local=False, url=None):
    """RemoteBackend when an instance answers (or --remote forces one),
    LocalBackend otherwise (or with --local). Announces the choice."""
    url = (remote or url or fp.instance_url()).rstrip('/')
    if not local:
        caps = fp.probe_instance(url)
        if caps:
            cz_core.log(f'UI drives the running instance at {url} ({caps.get("tool")} {caps.get("version")})')
            return RemoteBackend(url)
        if remote:
            raise SystemExit(f'[crispz] no crispz-sdxl / Fooocus2026 instance answers at {url} (czp doctor says why)')
        cz_core.log(f'no running instance at {url}: the UI loads the engine in this process. Start run.bat first '
                    'if you want to share the GPU with the Fooocus UI.')
    backend = LocalBackend()
    cz_core.log(f'UI backend: {backend.describe()}')
    return backend


def output_roots(backend):
    """Folders Gradio may serve images from: the family out/ and the Fooocus outputs."""
    roots = [cz_core.out_dir()]
    try:
        import modules.config as cfg
        roots.append(os.path.abspath(cfg.path_outputs))
    except Exception:
        pass
    return roots
