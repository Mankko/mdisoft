"""Submit changed canonical sitemap URLs only after successful production deploy."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

HOST = 'mdisoft.pages.dev'
BASE = 'https://' + HOST
API = 'https://api.indexnow.org/indexnow'
NS = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
ROOT = Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True)


def sitemap_urls(xml):
    root = ET.fromstring(xml)
    urls = set()
    for node in root.findall('s:url/s:loc', NS):
        url = (node.text or '').strip()
        p = urlsplit(url)
        if p.scheme != 'https' or p.netloc != HOST or not p.path.startswith('/') or p.query or p.fragment:
            raise ValueError(f'Unexpected sitemap URL: {url}')
        urls.add(url)
    if not urls:
        raise ValueError('Sitemap contains no URLs')
    return urls


def local_path(url):
    path = urlsplit(url).path.lstrip('/')
    return path + 'index.html' if not path or path.endswith('/') else path


def select_urls(current, previous, changed, full=False):
    removed = previous - current
    if full:
        return current | removed
    result = (current - previous) | removed
    for path in changed:
        for url in current:
            file = local_path(url)
            if path == file:
                result.add(url)
            elif path.startswith(('jamtronome/', 'scorebinder/')) and (
                '/assets/' in path or path.endswith('.css') or path.endswith('.js')
            ):
                if file.startswith(path.split('/')[0] + '/'):
                    result.add(url)
                # Homepage also embeds product artwork.
                if '/assets/' in path and file == 'index.html':
                    result.add(url)
            elif '/' not in path and path.endswith(('.css', '.js')):
                result.add(url)
    return result


def request(url, data=None, headers=None):
    req = Request(url, data=data, headers={'User-Agent': 'MDI-Soft-IndexNow/1.0', **(headers or {})})
    try:
        with urlopen(req, timeout=20) as response:
            return response.status, response.read(), response.geturl()
    except HTTPError as exc:
        return exc.code, exc.read(), exc.geturl()


def wait_for_deploy(sha):
    repo = os.environ['GITHUB_REPOSITORY']
    token = os.environ['GITHUB_TOKEN']
    url = f'https://api.github.com/repos/{repo}/commits/{sha}/check-runs?check_name=Cloudflare%20Pages&per_page=100'
    for attempt in range(40):
        try:
            status, body, _ = request(url, headers={'Authorization': 'Bearer ' + token, 'Accept': 'application/vnd.github+json'})
            if status == 200:
                runs = [r for r in json.loads(body).get('check_runs', []) if r.get('app', {}).get('slug') == 'cloudflare-workers-and-pages' and r.get('name') == 'Cloudflare Pages']
                if runs:
                    latest = max(runs, key=lambda r: r['id'])
                    if latest.get('status') == 'completed':
                        if latest.get('conclusion') == 'success':
                            print('Cloudflare Pages check succeeded', flush=True)
                            return
                        raise RuntimeError('Cloudflare Pages deployment did not succeed: ' + str(latest.get('conclusion')))
            elif status not in (429, 500, 502, 503, 504):
                raise RuntimeError(f'GitHub check-runs returned HTTP {status}')
        except (URLError, TimeoutError) as exc:
            print(f'Deployment check retry: {exc}', flush=True)
        print(f'Waiting for Cloudflare Pages deployment ({attempt+1}/40)', flush=True)
        if attempt < 39:
            time.sleep(15)
    raise RuntimeError('Cloudflare deployment success was not confirmed; no URLs submitted')


def verify_live(key, current, selected):
    """Check the production host, not a Cloudflare preview deployment."""
    key_url = BASE + '/' + key + '.txt'
    for attempt in range(12):
        try:
            status, body, final = request(key_url)
            if status != 200 or final != key_url or body.decode('utf-8').strip() != key:
                raise ValueError('Production key file not ready')
            status, body, final = request(BASE + '/sitemap.xml')
            if status != 200 or final != BASE + '/sitemap.xml' or sitemap_urls(body) != current:
                raise ValueError('Production sitemap differs from checked-out sitemap')
            for url in sorted(selected):
                status, body, final = request(url)
                if url not in current:
                    if status not in (404, 410) and not (status == 200 and final != url and urlsplit(final).netloc == HOST):
                        raise ValueError(f'Removed URL still appears live: {url} ({status})')
                elif status != 200 or final not in {url, url[:-5] if url.endswith('.html') else url} or body != (ROOT / local_path(url)).read_bytes():
                    raise ValueError(f'Production page differs from checked-out content: {url} ({status})')
            print('Production key, sitemap and selected pages verified', flush=True)
            return
        except (ValueError, OSError, URLError, ET.ParseError) as exc:
            print(f'Production verification {attempt+1}/12: {exc}', flush=True)
        if attempt < 11:
            time.sleep(10)
    raise RuntimeError('Production verification failed; no URLs submitted')


def submit(key, urls):
    payload = json.dumps({'host': HOST, 'key': key, 'keyLocation': BASE + '/' + key + '.txt', 'urlList': sorted(urls)}).encode('utf-8')
    status, body, _ = request(API, payload, {'Content-Type': 'application/json; charset=utf-8'})
    if status == 200:
        print('IndexNow HTTP 200: submission accepted')
    elif status == 202:
        print('IndexNow HTTP 202: received; key validation pending (not confirmed indexed)')
    else:
        raise RuntimeError(f'IndexNow HTTP {status}: {body[:500].decode("utf-8", errors="replace")}. Check the response; rerun manually if appropriate.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before', default='')
    parser.add_argument('--full', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    keys = [p for p in ROOT.glob('*.txt') if re.fullmatch(r'[a-f0-9]{32}', p.stem) and p.read_text(encoding='utf-8').strip() == p.stem]
    if len(keys) != 1:
        raise RuntimeError('Exactly one matching public IndexNow key file is required')
    key = keys[0].stem
    current = sitemap_urls((ROOT / 'sitemap.xml').read_bytes())
    previous, changed = set(), set()
    full = args.full
    if not full and re.fullmatch(r'[a-f0-9]{40}', args.before) and args.before != '0' * 40:
        try:
            previous = sitemap_urls(git('show', args.before + ':sitemap.xml'))
            changed = set(git('diff', '--name-only', '--no-renames', args.before, 'HEAD').splitlines())
            full = keys[0].name in changed
        except subprocess.CalledProcessError:
            print('Previous commit unavailable; use full sitemap', flush=True)
            full = True
    else:
        full = True
    selected = select_urls(current, previous, changed, full)
    print('Selected URLs:', *sorted(selected), sep='\n', flush=True)
    if not selected or args.dry_run:
        return
    if len(selected) > 10000:
        raise RuntimeError('IndexNow limit exceeded')
    sha = git('rev-parse', 'HEAD').strip()
    wait_for_deploy(sha)
    verify_live(key, current, selected)
    submit(key, selected)


if __name__ == '__main__':
    main()
