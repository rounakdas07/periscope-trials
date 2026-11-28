"""Download every page of a public ClinicalTrials.gov query. Python standard library only."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
API = 'https://clinicaltrials.gov/api/v2/studies'

def get(url):
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'PerioperativeEvidenceBrief/1.0 (public research)'})
            with urllib.request.urlopen(req, timeout=45) as response:
                return response.read()
        except urllib.error.HTTPError as exc:
            if exc.code < 500 and exc.code != 429:
                raise RuntimeError(f'API returned {exc.code}: {exc.read().decode()[:300]}') from exc
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)
        except (urllib.error.URLError, TimeoutError):
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--refresh', action='store_true')
    args = parser.parse_args()
    cache = ROOT / '.cache'
    cache.mkdir(exist_ok=True)
    if (cache / 'studies.json').exists() and not args.refresh:
        print('Using the complete cached download; use --refresh to query again.')
        return
    params = json.loads((ROOT / 'data/query.json').read_text())
    params.update(pageSize=1000, countTotal='true', sort='StudyFirstPostDate:desc')
    manifest = {'source': API, 'query': params.copy(), 'started_utc': dt.datetime.now(dt.timezone.utc).isoformat(), 'pages': []}
    rows, tokens = [], set()
    index = 0
    while True:
        url = API + '?' + urllib.parse.urlencode(params)
        raw = get(url)
        page = json.loads(raw)
        (cache / f'page-{index:03}.json').write_bytes(raw)
        manifest['pages'].append({'index': index, 'url': url, 'records': len(page.get('studies', [])), 'sha256': hashlib.sha256(raw).hexdigest()})
        if index == 0:
            manifest['reported_total'] = page.get('totalCount')
        rows.extend(page.get('studies', []))
        print(f'Page {index+1}: {len(rows)} / {manifest["reported_total"]}', flush=True)
        token = page.get('nextPageToken')
        if not token:
            break
        if token in tokens:
            raise RuntimeError('Pagination repeated; incomplete data refused.')
        tokens.add(token)
        params['pageToken'] = token
        params.pop('countTotal', None)
        index += 1
    manifest.update(retrieved_records=len(rows), finished_utc=dt.datetime.now(dt.timezone.utc).isoformat(), complete=len(rows) == manifest['reported_total'])
    if not manifest['complete']:
        raise RuntimeError('Registry count changed while downloading; refresh before analysis.')
    (cache / 'studies.json').write_text(json.dumps(rows, ensure_ascii=False))
    (ROOT / 'data/retrieval.json').write_text(json.dumps(manifest, indent=2) + '\n')

if __name__ == '__main__':
    main()
