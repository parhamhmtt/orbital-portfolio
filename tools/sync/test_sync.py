import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import sync


class Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.s = Path(tmp.name) / 'source'
        self.m = Path(tmp.name) / 'main'
        self.m.mkdir()
        (self.s / 'assets').mkdir(parents=True)
        for name in ['star.webp', 'three.js']:
            (self.s / 'assets' / name).touch()
        (self.s / 'projects.json').write_text('{"star":{}}')
        (self.s / 'build.py').write_text("""from pathlib import Path
for page in 'index about projects resume research star'.split():
    Path(page+'.html').write_text('<button data-id="star"></button><a href="projects.html#star">Star</a><img data-src="assets/star.webp?v=1">')
""")
        (self.s / 'app.js').write_text("art.src = 'assets/' + node.dataset.id + '.webp'")
        (self.s / 'universe.js').write_text("import * as T from './assets/three.js'")
        (self.s / 'style.css').write_text('a{background:url(assets/star.webp)}')
        (self.m / 'index.html').write_text('<img src="/orbital-portfolio/assets/star.webp">')
        (self.m / 'CNAME').write_text('keep')

    def snapshot(self):
        return {p:p.read_bytes() for p in self.s.parent.rglob('*') if p.is_file()}

    def test_preview_and_cancel(self):
        before = self.snapshot()
        sync.sync(self.s, self.m)
        with patch('builtins.input', return_value='no'):
            sync.sync(self.s, self.m, True)
        self.assertEqual(before, self.snapshot())

    def test_apply_twice(self):
        with patch('builtins.input', return_value='APPLY') as prompt:
            sync.sync(self.s, self.m, True)
            sync.sync(self.s, self.m, True)
            prompt.assert_called_once()
        for name in (*sync.STATIC, 'index.html'):
            self.assertIn('/orbital-portfolio/assets/', (self.m / name).read_text())
            self.assertNotIn('/orbital-portfolio/', (self.s / name).read_text())
        self.assertEqual((self.m / 'CNAME').read_text(), 'keep')
        self.assertFalse((self.m / 'projects.json').exists())

    def test_missing_asset(self):
        (self.s / 'assets/three.js').unlink()
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, 'three.js'):
            sync.sync(self.s, self.m, True)
        self.assertEqual(before, self.snapshot())

    def test_links(self):
        for link in ['projects.html#bad', 'missing.html', 'assets/missing.webp']:
            with self.assertRaisesRegex(ValueError, 'Broken'):
                sync.validate({'projects.html':f'<a href="{link}">Go</a>'}, self.s, False)

    def test_build_failure(self):
        (self.s / 'build.py').write_text('raise SystemExit(2)')
        before = self.snapshot()
        with self.assertRaises(sync.subprocess.CalledProcessError):
            sync.sync(self.s, self.m, True)
        self.assertEqual(before, self.snapshot())

    def test_rewrite(self):
        s = """import x from './assets/three.js'; art.src = 'assets/'"""
        expected = """import x from '/orbital-portfolio/assets/three.js'; art.src = '/orbital-portfolio/assets/'"""
        self.assertEqual(sync.publish(s), expected)
        self.assertEqual(sync.publish(expected), expected)
        external = '<a href="https://example.org/assets/x">assets/x</a>'
        self.assertEqual(sync.publish(external), external)

    def test_same_directory(self):
        with self.assertRaises(ValueError):
            sync.sync(self.s, self.s, True)

    def test_unrelated_destination(self):
        (self.m / 'index.html').write_text('<title>Another site</title>')
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, 'Orbital Archive'):
            sync.sync(self.s, self.m, True)
        self.assertEqual(self.snapshot(), before)

    def test_asset_paths(self):
        for path in ['/assets/star.webp', '/orbital-portfolio/assets/star.webp/']:
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'Broken'):
                sync.validate({'index.html': f'<img src="{path}">'}, self.s, False)
