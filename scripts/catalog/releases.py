"""Select complete stable releases and validate client packages."""
import hashlib
import json
import re
from urllib.parse import quote
from .fetch import archive_files, approved_url
from .models import CatalogError, VerifiedRelease


def verify_package(data, digest, plugin_id, tag, client):
    if hashlib.sha256(data).hexdigest()!=digest:
        raise CatalogError('Release checksum mismatch')
    files=archive_files(data)
    paths=['.claude-plugin/plugin.json'] if client=='claude' else ['plugin.json','.codex-plugin/plugin.json']
    if client=='antigravity': paths=['.antigravity-plugin/plugin.json']
    if files and all(p.startswith(plugin_id+'/') for p in files):
        paths=[plugin_id+'/'+p for p in paths]
    manifests=[p for p in paths if p in files]
    if not manifests: raise CatalogError('Package has no client manifest')
    identities=[json.loads(files[p]) for p in manifests]
    if len({(m.get('name'),m.get('version')) for m in identities})!=1:
        raise CatalogError('Conflicting package manifest identities')
    manifest=identities[0]
    if manifest.get('name')!=plugin_id or manifest.get('version')!=tag.removeprefix('v'):
        raise CatalogError('Release tag and plugin identity/version disagree')
    return {'sha256':digest,'manifest_path':manifests[0],'version':manifest['version']}


def channel_matches(release, nightly=False):
    if release['draft'] or release['prerelease'] != nightly:
        return False
    return not nightly or bool(re.fullmatch(r'0\.0\.0-nightly\.\d{8}\.\d+\.\d+', release['tag_name']))


def complete_releases(records, names, nightly=False):
    result=[]
    for release in records:
        if not channel_matches(release, nightly): continue
        assets=[a['name'] for a in release['assets']]
        if all(assets.count(n)==1 for n in names.values()): result.append(release)
    return sorted(result,key=lambda r:r['published_at'],reverse=True)


def pending_releases(records,names,nightly=False):
    complete=complete_releases(records,names,nightly)
    cutoff=complete[0]['published_at'] if complete else ''
    return [{'tag':r['tag_name'],'url':r['html_url'],'missing':sorted(set(names.values())-{a['name'] for a in r['assets']})} for r in sorted(records,key=lambda r:r['published_at'] or '',reverse=True) if channel_matches(r,nightly) and r['published_at']>cutoff and r not in complete]


def select_release(config, records, client):
    nightly=config.id=='aio-crw-nightly'
    candidates=complete_releases(records,config.release_assets,nightly)
    if not candidates: return None
    release=candidates[0]
    tag=release['tag_name']
    if not nightly and not re.fullmatch(r'v?\d+\.\d+\.\d+(?:\+[\w.-]+)?',tag):
        raise CatalogError('Unsupported stable release tag')
    def tag_commit():
        return client.api(f'repos/{config.repo}/commits/{quote(tag,safe="")}')['sha']
    commit=tag_commit()
    assets={a['name']:a for a in release['assets']}
    def download(name):
        asset=assets[name]
        url=asset['browser_download_url']
        prefix=f'https://github.com/{config.repo}/releases/download/{quote(tag,safe="")}/'
        if not url.startswith(prefix) or url[len(prefix):]!=quote(name):
            raise CatalogError('Unexpected release asset URL')
        return client.get(url)
    checksums={}
    checksum_data=download(config.release_assets['checksums'])
    for line in checksum_data.decode().splitlines():
        match=re.fullmatch(r'([0-9a-fA-F]{64})\s+\*?([^/\\]+)',line)
        if not match or match[2] in checksums: raise CatalogError('Invalid checksum manifest')
        checksums[match[2]]=match[1].lower()
    verified={}
    for target in config.release_assets:
        if target=='checksums': continue
        name=config.release_assets[target]
        if name not in checksums: raise CatalogError('Missing release checksum')
        entry=verify_package(download(name),checksums[name],config.id,tag,target)
        entry.update(url=assets[name]['browser_download_url'],id=assets[name]['id'],name=name)
        verified[target]=entry
    current=client.api(f'repos/{config.repo}/releases/{release["id"]}')
    identity=lambda r: sorted((a['id'],a['name'],a['size'],a['updated_at']) for a in r['assets'])
    if not channel_matches(current,nightly) or current['tag_name']!=tag or identity(current)!=identity(release) or tag_commit()!=commit:
        raise CatalogError('Release changed during verification')
    checksum_asset={k:assets[config.release_assets['checksums']][k] for k in ('id','name','size','updated_at','browser_download_url')}
    checksum_asset['sha256']=hashlib.sha256(checksum_data).hexdigest()
    return VerifiedRelease(tag,commit,release['html_url'],release['published_at'],verified,release['id'],checksum_asset)
