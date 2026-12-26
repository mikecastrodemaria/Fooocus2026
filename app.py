"""crispz-sdxl: the family UI launcher (lot 3).

  python app.py                 drives the running Fooocus2026 app when one answers
                                at cli_protocol.instance_url (default 127.0.0.1:7865),
                                else loads the SDXL engine in this process
  python app.py --remote URL    that instance only (exit 4 when none answers)
  python app.py --local         this process, whatever runs elsewhere
  python app.py --fake          CPU dry run: placeholder images, no torch
  --port N (crispz.ui_port, 7866), --listen, --share, --no-browser

The Fooocus UI stays what run.bat starts (Mike, 2026-10-31: both UIs kept).
Flags Fooocus knows (--always-high-vram, --preset ...) pass through to
args_manager when the engine loads here; args_manager parses sys.argv at
import, so ours are taken out first, like xyz_cli.py does.
"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
os.chdir(ROOT)


def parse_cli(argv=None):
    p = argparse.ArgumentParser(add_help=True, description='crispz-sdxl family UI over the Fooocus SDXL engine')
    p.add_argument('--remote', default=None, help='URL of the Fooocus2026 instance to drive (forces the remote route)')
    p.add_argument('--local', action='store_true', help='load the engine in this process even if an instance answers')
    p.add_argument('--fake', action='store_true', help='fake engine: placeholder images, no torch (tests, CPU)')
    p.add_argument('--port', type=int, default=None, help='UI port (config crispz.ui_port, default 7866)')
    p.add_argument('--listen', nargs='?', const='0.0.0.0', default=None, help='bind address (default localhost only)')
    p.add_argument('--share', action='store_true', help='Gradio share link')
    p.add_argument('--no-browser', action='store_true', help='do not open the browser')
    ours, passthrough = p.parse_known_args(argv)
    return ours, passthrough


def main(argv=None):
    ours, passthrough = parse_cli(argv)
    sys.argv = [sys.argv[0]] + passthrough  # args_manager must only see Fooocus flags
    if ours.fake:
        os.environ['CRISPZ_FAKE_ENGINE'] = '1'
    if 'GRADIO_SERVER_PORT' not in os.environ:
        os.environ['GRADIO_SERVER_PORT'] = str(ours.port or 7866)

    import cz_backend
    import cz_core
    import cz_ui
    cfg = cz_core.load_config()
    port = ours.port or cfg['ui_port']
    backend = cz_backend.choose(remote=ours.remote, local=ours.local)
    if backend.name == 'remote' and port == int(backend.url.rsplit(':', 1)[-1] or 0):
        cz_core.log(f'UI port {port} is the instance port: the UI takes {port + 1}')
        port += 1

    import gradio as gr
    blocks = cz_ui.build(gr, backend, cfg)
    cz_core.log(f'{cz_core.TOOL} {cz_core.VERSION} UI on http://{ours.listen or "127.0.0.1"}:{port}')
    blocks.queue(concurrency_count=1).launch(
        server_name=ours.listen, server_port=port, share=ours.share, inbrowser=not ours.no_browser,
        allowed_paths=cz_backend.output_roots(backend))
    return 0


if __name__ == '__main__':
    sys.exit(main())
