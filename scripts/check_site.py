"""Check static output structure, relative links, and public content."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
try:
    from scripts.catalog.render import PRIVATE
except ModuleNotFoundError:
    from catalog.render import PRIVATE


# Only publish screenshots reviewed for private content. Recheck each replacement.
SCREENSHOTS = {
    'assets/agy-installed.png': '199d5dcb6be160a483016314814688d4afe31489b6bd2f9b72124329e1fb841c',
    'assets/agy-nightly.png': '4426af941599d68101506a0acaed7995500e8cb9aef550d41cd8840ec0786511',
    'assets/claude-catalog.png': '23d677cbb51e496ee675ba6e485fa083d4336c323862830fe7c13a1f5a10ea8c',
    'assets/claude-sync.png': '0c6fba83048f05bbd6031654e61f3c2e2f60cc4984087bd1c2717df28c4b53b5',
}


def check_site(output,catalog):
    output=Path(output);errors=[]
    for path in output.rglob('*'):
        if not path.is_file(): continue
        relative=path.relative_to(output).as_posix()
        if path.suffix == '.png':
            if hashlib.sha256(path.read_bytes()).hexdigest() != SCREENSHOTS.get(relative):
                errors.append(f'Unreviewed screenshot: {relative}')
            continue
        if path.suffix not in ('.html','.json','.css','.js','.svg','.xml') and path.name not in ('CNAME','.nojekyll'):
            errors.append(f'Unexpected public file: {relative}')
        text=path.read_text()
        if path.suffix=='.json':
            try: value=json.loads(text)
            except json.JSONDecodeError:
                errors.append(f'Invalid JSON: {relative}');continue
            def private_json(item):
                if isinstance(item,str): return bool(PRIVATE.search(item))
                if isinstance(item,list): return any(private_json(v) for v in item)
                if isinstance(item,dict): return any(private_json(k) or private_json(v) for k,v in item.items())
                return False
            private=private_json(value)
        else: private=bool(PRIVATE.search(text))
        if private: errors.append(f'Private data pattern: {relative}')
        if path.suffix!='.html':continue
        soup=BeautifulSoup(text,'html.parser')
        if not soup.select_one('html[lang=en]') or not soup.select_one('main') or len(soup.select('h1'))!=1: errors.append(f'Invalid landmarks: {relative}')
        ids=[tag['id'] for tag in soup.select('[id]')]
        if len(ids)!=len(set(ids)):errors.append(f'duplicate ID: {relative}')
        for tag in soup.select('a[href],link[href],script[src],img[src]'):
            value=tag.get('href',tag.get('src'));parts=urlsplit(value)
            if parts.scheme:
                if parts.scheme not in ('https','http'):errors.append(f'Unsafe URL: {relative}')
                if re.search(r'github.com/swack-tools/(vale-ai-plugin|trakt-ai-plugin|token-max-ai-plugin|colab-pilot-ai-plugin|agent-relay-ai-plugin|crw-build-aio-mcp)/(blob|tree)/',value) and not re.search(r'/(blob|tree)/[0-9a-f]{40}(?:/|$)',value):errors.append(f'Unpinned source: {relative}')
                continue
            if value.startswith('/') or '\\' in value:errors.append(f'Nonrelative site URL: {relative}');continue
            target=(path.parent/unquote(parts.path)).resolve() if parts.path else path.resolve()
            if not target.is_relative_to(output.resolve()) or not target.is_file():errors.append(f'Broken local link: {relative} -> {parts.path}');continue
            if parts.fragment and target.suffix=='.html':
                linked=BeautifulSoup(target.read_text(),'html.parser')
                if linked.find(id=unquote(parts.fragment)) is None:errors.append(f'Broken anchor: {relative} -> {parts.fragment}')
    for p in catalog['projects']:
        page=output/'plugins'/p['id']/'index.html'
        if not page.is_file():errors.append(f'Missing plugin page: {p["id"]}');continue
        text=page.read_text()
        for cap in p['capabilities']:
            if not cap['examples']:errors.append(f'Missing example: {cap["id"]}')
            for example in cap['examples']:
                if not example['input_or_trigger']:errors.append(f'Empty example: {cap["id"]}')
        if p['release']:
            for asset in p['release']['assets'].values():
                if asset['url'] not in text:errors.append(f'Missing release link: {p["id"]}')
    return errors


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--site',type=Path,required=True);parser.add_argument('--catalog',type=Path,required=True);args=parser.parse_args()
    errors=check_site(args.site,json.loads(args.catalog.read_text()))
    for error in errors: print(error)
    print(f'Site checks: {len(errors)} errors')
    raise SystemExit(bool(errors))
