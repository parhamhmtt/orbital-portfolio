"""Preview or apply Orbital Archive's two local Pages builds. Python 3.10+."""
import argparse
import difflib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urljoin, urlsplit, unquote

BASE = '/orbital-portfolio/'
STATIC = ('app.js', 'universe.js', 'style.css')
# Restrict rewriting to the URL contexts used in this portfolio.
TOKEN = re.compile(r"""(?P<lead>(?:\b(?:src|href)\s*=\s*["']|url\(\s*["']?|(?:from|import)\s*["']))(?:\./)?assets/""", re.I)


def publish(content):
    return TOKEN.sub(lambda m: m['lead'] + BASE + 'assets/', content)


class Page(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.ids, self.links, self.planets = set(), [], []
        self.feed(content)
        self.close()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == 'id':
                self.ids.add(value)
            elif key in ('href', 'src', 'data-src', 'poster') and value:
                self.links.append(value)
            elif key == 'data-id' and value:
                self.planets.append(value)


def validate(files, source, main):
    pages = {k: Page(v) for k, v in files.items() if k.endswith('.html')}
    mount = '/' if main else BASE
    asset_prefix = BASE if main else ''
    errors = set()
    for name, content in files.items():
        if name in pages:
            page = pages[name]
            links = page.links + [asset_prefix + 'assets/' + key + '.webp'
                                  for key in page.planets]
        elif name.endswith('.css'):
            links = re.findall(r"""url\(\s*['"]?([^'"\s)]+)""", content)
        else:
            links = re.findall(r"""(?:\bsrc\s*=|\bfrom|\bimport\s*\(?)\s*['"]([^'"]+)""", content)
            links = [s for s in links if not s.endswith('assets/')]
            if 'dataset.id' in content and asset_prefix + 'assets/' not in content:
                errors.add(f'{name} has an unexpected planet asset prefix')
        for link in links:
            if urlsplit(link).scheme or link.startswith('//'):
                continue
            url = urlsplit(urljoin('https://local' + mount + name, link))
            path = unquote(url.path)
            valid = False
            if '..' not in path.split('/') and '\\' not in path:
                if path.startswith(BASE + 'assets/') and not path.endswith('/'):
                    asset = source / path[len(BASE):]
                    valid = asset.is_file() and asset.resolve().is_relative_to(source)
                elif path.startswith(mount):
                    target = path[len(mount):] or 'index.html'
                    valid = target in files
                    if valid and url.fragment and target in pages:
                        valid = unquote(url.fragment) in pages[target].ids.union(pages[target].planets)
            if not valid:
                errors.add(f'{mount}{name} -> {link}')
    if errors:
        raise ValueError('Broken internal links\n' + '\n'.join(sorted(errors)))


def build(source):
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        for name in ('build.py', 'projects.json'):
            shutil.copyfile(source / name, stage / name)
        keys = json.loads((stage / 'projects.json').read_bytes())
        if not isinstance(keys, dict) or any(not re.fullmatch(r'[\w.-]+', k) for k in keys):
            raise ValueError('Unexpected project slug or projects.json structure')
        subprocess.run([sys.executable, '-B', 'build.py'], cwd=stage, check=True)
        files = {p.name: p.read_bytes().decode() for p in stage.glob('*.html')}
        expected = set(keys) | {'index', 'about', 'resume', 'projects', 'research'}
        if set(files) != {k + '.html' for k in expected}:
            raise ValueError('Unexpected generated page set')
        files.update({name: (source / name).read_bytes().decode() for name in STATIC})
        return files


def sync(source, main, apply=False, diff=False):
    source, main = source.resolve(), main.resolve()
    if (source.is_relative_to(main) or main.is_relative_to(source)
            or not (main / 'index.html').is_file() or (main / 'build.py').exists()
            or b'/orbital-portfolio/assets/' not in (main / 'index.html').read_bytes()):
        raise ValueError('Choose separate directories and an existing Orbital Archive main site')
    files = build(source)
    mirror = {k: publish(v) for k, v in files.items()}
    validate(files, source, False)
    validate(mirror, source, True)
    changes = []
    for root, site in ((source, files), (main, mirror)):
        for name, content in sorted(site.items()):
            if root == source and name in STATIC:
                continue
            path = root / name
            if path.is_symlink():
                raise ValueError(f'Refusing symlink {path}')
            old = path.read_bytes() if path.exists() else None
            if old != content.encode():
                changes.append((path, old, content))
                print('ADD' if old is None else 'UPDATE', path)
                if diff:
                    print(''.join(difflib.unified_diff(
                        (old or b'').decode().splitlines(True), content.splitlines(True),
                        fromfile=str(path), tofile=str(path) + ' (new)')))
        for path in sorted(root.glob('*.html')):
            if path.name not in site:
                print('KEEP extra page', path)
    print(f'Validated both sites. {len(changes)} proposed file changes.')
    if apply and changes:
        if input('Type APPLY to write these files locally: ') != 'APPLY':
            return
        for path, old, content in changes:
            if path.is_symlink() or (path.read_bytes() if path.exists() else None) != old:
                raise ValueError(f'File changed during review: {path}')
        for path, old, content in changes:
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
                temp = Path(out.name)
                out.write(content.encode())
            try:
                temp.chmod(path.stat().st_mode & 0o777 if old is not None else 0o644)
                os.replace(temp, path)
            finally:
                temp.unlink(missing_ok=True)
        print('Local writes complete.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('main', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--dry-run', action='store_true', help='preview only (default)')
    mode.add_argument('--apply', action='store_true', help='prompt before local writes')
    parser.add_argument('--diff', action='store_true')
    args = parser.parse_args()
    try:
        sync(args.source, args.main, args.apply, args.diff)
    except (ValueError, OSError, subprocess.CalledProcessError, EOFError) as error:
        parser.exit(1, f'Sync stopped: {error}\n')
