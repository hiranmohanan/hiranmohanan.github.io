"""Offline checks for the portfolio's public build and hosting configuration."""
import json
from pathlib import Path
from shutil import copy2
import subprocess
import sys
import tempfile
import unittest


class HostingChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / 'source').mkdir()
        for name in ('build.py', 'firebase.json', 'projects.json', 'app.js', 'style.css', 'favicon.svg'):
            copy2(name, self.root)
        for template in Path('source').glob('*.html'):
            copy2(template, self.root / 'source')
        self.content = self.root / 'projects.json'
        self.groups = json.loads(self.content.read_text())

    def build(self, expected_error=None):
        self.content.write_text(json.dumps(self.groups))
        result = subprocess.run([sys.executable, 'build.py'], cwd=self.root,
                                capture_output=True, text=True)
        if expected_error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(expected_error, result.stderr)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_public_output(self):
        group = self.groups[0]
        group['apps'][0].update(hidden=True, name='PRIVATE_SAMPLE')
        group['title'] = 'Calls & <video>'
        self.build()
        dist = self.root / 'dist'
        self.assertEqual({item.name for item in dist.iterdir()},
                         {'index.html', 'style.css', 'app.js', 'favicon.svg'})
        page = (dist / 'index.html').read_text()
        self.assertNotIn('PRIVATE_SAMPLE', page)
        self.assertIn('Calls &amp; &lt;video&gt;', page)

    def test_visibility_is_explicit(self):
        self.groups[0]['apps'][0]['hidden'] = None
        self.build('visibility flag')

    def test_unapproved_store_destinations(self):
        app = self.groups[0]['apps'][0]
        for key, url in [('play', 'https://example.org/'), ('apple', 'http://apps.apple.com/in/app/demo/id123')]:
            with self.subTest(key=key):
                self.groups[0]['apps'][0] = dict(app, **{key: url})
                self.build('direct HTTPS')

    def test_unexpected_files_and_links(self):
        self.build()
        extra = self.root / 'dist' / 'notes.txt'
        extra.touch()
        self.build('Unexpected files')
        extra.unlink()
        asset = self.root / 'dist' / 'app.js'
        asset.unlink()
        asset.symlink_to(self.content)
        self.build('Unexpected files')

    def test_theme_policy_sync(self):
        layout = self.root / 'source' / 'layout.html'
        layout.write_text(layout.read_text().replace('<script>', '<script>\n'))
        self.build('Review the theme script')

    def test_hosting_policy(self):
        hosting = json.loads((self.root / 'firebase.json').read_text())['hosting']
        self.assertEqual(hosting['public'], 'dist')
        self.assertIn('python3 build.py', hosting['predeploy'])
        headers = {h['key']: h['value'] for rule in hosting['headers']
                   if rule['source'] == '**' for h in rule['headers']}
        self.assertEqual(headers['X-Content-Type-Options'], 'nosniff')
        self.assertEqual(headers['X-Frame-Options'], 'DENY')
        self.assertEqual(headers['Referrer-Policy'], 'no-referrer')
        self.assertIn('geolocation=()', headers['Permissions-Policy'])
        policy = headers['Content-Security-Policy']
        self.assertNotIn('unsafe-', policy)
        for directive in ('default-src', 'frame-ancestors', 'form-action', 'base-uri'):
            self.assertIn(f"{directive} 'none'", policy.split('; '))


if __name__ == '__main__':
    unittest.main()
