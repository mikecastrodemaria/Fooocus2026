"""crispz-sdxl lot 4: the family scripts exist, parse, and point at the right files.
Shell scripts are checked with bash -n; .bat files by content (no cmd.exe here).

Run:  python -m pytest tests/test_cz_scripts.py -q
"""
import os
import shutil
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SH = ['install.sh', 'update.sh', 'boot_check.sh', 'run_crispz.sh', 'czp.sh']
BAT = ['install.bat', 'update.bat', 'boot_check.bat', 'run_crispz.bat', 'czp.bat']


def read(name):
    with open(os.path.join(ROOT, name), encoding='utf-8') as f:
        return f.read()


class TestScripts(unittest.TestCase):
    @unittest.skipIf(shutil.which('bash') is None, 'no bash')
    def test_shell_scripts_parse(self):
        for name in SH:
            p = subprocess.run(['bash', '-n', os.path.join(ROOT, name)], capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, f'{name}: {p.stderr}')

    def test_scripts_use_the_crispz_entry_points(self):
        for name in ('install', 'update', 'boot_check'):
            for ext in ('.bat', '.sh'):
                text = read(name + ext)
                self.assertIn('fooocus_protocol.py doctor', text, f'{name}{ext} must end with the doctor')
        for ext in ('.bat', '.sh'):
            self.assertIn('requirements_crispz.txt', read('install' + ext))
            self.assertIn('TORCH_COMMAND', read('install' + ext))
            self.assertIn('config-sample.txt', read('install' + ext))
            self.assertIn('update_check.py --guard', read('update' + ext))
            self.assertIn('--ff-only', read('update' + ext))
            self.assertIn('run_crispz', read('boot_check' + ext))
            self.assertIn('app.py', read('run_crispz' + ext))

    def test_bat_files_use_crlf_safe_ascii(self):
        for name in BAT:
            raw = open(os.path.join(ROOT, name), 'rb').read()
            self.assertTrue(all(b < 128 for b in raw), f'{name}: cmd.exe wants plain ASCII')
            self.assertIn(b'@echo off', raw)

    def test_requirements_crispz_pins_insightface(self):
        lines = [ln.strip() for ln in read('requirements_crispz.txt').splitlines() if ln.strip() and not ln.startswith('#')]
        self.assertEqual(lines, ['insightface==0.7.3'])

    def test_dockerfile_installs_the_crispz_requirements_and_exposes_the_ui_port(self):
        text = read('Dockerfile')
        self.assertIn('requirements_crispz.txt', text)
        self.assertIn('EXPOSE 7865 7866', text)


if __name__ == '__main__':
    unittest.main()
