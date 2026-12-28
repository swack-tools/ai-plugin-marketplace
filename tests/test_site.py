import json
import tempfile
import unittest
from pathlib import Path

class SiteTests(unittest.TestCase):
    def test_json_privacy_scans_decoded_values_and_keys(self):
        from scripts.check_site import check_site
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);path=root/'catalog.json'
            path.write_text(json.dumps({'notes':'command '+chr(92)+'\n  --flag'}))
            self.assertEqual(check_site(root,{'projects':[]}),[])
            for value in [{'notes':chr(92)*2+'server/share'}, {chr(47)+'Users/example/private.txt':'value'}, {'nested':[{'token':'github_pat_'+'x'*20}]}]:
                path.write_text(json.dumps(value))
                self.assertEqual(check_site(root,{'projects':[]}),['Private data pattern: catalog.json'])

    def test_broken_links_and_duplicate_ids_are_errors(self):
        from scripts.check_site import check_site
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'index.html').write_text('<html lang="en"><main><h1>Title</h1><a href="missing.html">Missing</a><p id="a"></p><p id="a"></p></main></html>')
            errors=check_site(root,{'projects':[]})
            self.assertTrue(any('missing.html' in e for e in errors));self.assertTrue(any('duplicate' in e for e in errors))

    def test_render_is_deterministic_and_complete(self):
        from scripts.catalog.render import render_site
        catalog=json.loads(Path('tests/fixtures/catalog/expected.json').read_text())
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            for path in (a,b):render_site(catalog,Path('site/templates'),Path('site/assets'),Path('content'),Path(path))
            files=lambda root:{p.relative_to(root).as_posix():p.read_bytes() for p in Path(root).rglob('*') if p.is_file()}
            self.assertEqual(files(a),files(b))
            self.assertEqual(len(list(Path(a).rglob('*.html'))),8)

    def test_only_reviewed_screenshots_can_ship(self):
        from scripts.check_site import check_site
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / 'assets/claude-sync.png'
            path.parent.mkdir()
            path.write_bytes(Path('site/assets/claude-sync.png').read_bytes())
            self.assertEqual(check_site(root, {'projects': []}), [])
            path.write_bytes(path.read_bytes() + b'changed')
            self.assertEqual(check_site(root, {'projects': []}),
                             ['Unreviewed screenshot: assets/claude-sync.png'])
