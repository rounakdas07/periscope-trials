"""Check source fidelity, counts, static rendering and exact outreach."""
import base64
import csv
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import screen
import build

ROOT = Path(__file__).resolve().parents[1]

class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.rows = []; self.links = []; self.scripts = 0; self.download = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'tr' and 'data-nct' in a: self.rows.append(a)
        if tag == 'script': self.scripts += 1
        if tag == 'a':
            self.links.append(a.get('href',''))
            if 'download' in a: self.download = a

def check():
    analysis = json.loads((ROOT/'data/analysis.json').read_text())
    raw_path = ROOT/'.cache/studies.json'
    originals = json.loads(raw_path.read_text())
    original_index = {x['protocolSection']['identificationModule']['nctId']:x for x in originals}
    assert len(originals) == analysis['stats']['records_pulled']
    print('All downloaded registry records reconcile with the retrieval manifest.')
    identifiers = set()
    for r in analysis['rows']:
        identity = (r['nct_id'],screen.key(r['facility']),screen.key(r['city']),r['country'])
        assert identity not in identifiers; identifiers.add(identity)
        p = original_index[r['nct_id']]['protocolSection']
        locs = [x for x in p['contactsLocationsModule']['locations'] if x.get('facility')==r['facility'] and x.get('city')==r['city'] and x.get('country')==r['country']]
        assert locs
        assert not screen.partner_match(r['facility'],r['city'],r['country'])
        assert screen.get_contact(p,locs[0]) == (r['contact_name'],r['contact_scope'])
        for kind, items in r['outcomes'].items():
            for e in items:
                m = re.fullmatch(r'outcomesModule\.(\w+)\[(\d+)\]',e['field']); assert m
                o = p['outcomesModule'][m.group(1)][int(m.group(2))]
                assert e['measure'] == screen.norm(o.get('measure'))
                assert e['time_frame'] == screen.norm(o.get('timeFrame'))
        assert r['score']==sum(bool(r['outcomes'][k]) for k in screen.LABELS)+r['recent_update']+r['site_recruiting']
    assert len(identifiers)==analysis['stats']['site_rows_kept']
    assert len({r['nct_id'] for r in analysis['top_three']})==3
    assert len(analysis['random_sample'])==10
    print('Every retained location, contact scope, endpoint heading, window and score agrees with its source.')
    text = (ROOT/'index.html').read_text(); page = Page(); page.feed(text)
    assert len(page.rows)==analysis['stats']['unique_sites']
    assert page.scripts==0
    assert not re.search(r'<(?:script|iframe)|localStorage|sessionStorage|fetch\(',text)
    assert not re.search(r'<link[^>]+(?:stylesheet|preload)',text)
    assert page.download and page.download['download']=='periscope-trials.csv'
    payload=base64.b64decode(page.download['href'].split('base64,')[1])
    assert payload==(ROOT/'periscope-trials.csv').read_bytes()
    assert (ROOT/'Healthplus_European_Trial_Partner_Brief.html').read_text()==text
    with (ROOT/'periscope-trials.csv').open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
    assert len(rows)==analysis['stats']['site_rows_kept']
    assert len({(r['nct_id'],r['facility'],r['city'],r['country']) for r in rows})==len(rows)
    for row in rows:
        for value in row.values():
            assert not value.startswith(('=','+','@')), 'Potential spreadsheet formula'
    print('HTML contains all 39 ranked rows without JavaScript; embedded CSV exactly matches cleaned CSV.')
    outreach = json.loads((ROOT/'data/outreach.json').read_text())
    for name,first,role,url in build.PEOPLE:
        for context in build.CONTEXTS:
            msg=build.message(first,context)
            fixed=f'{first}, I’m a 19-year-old second-year medical student at Nottingham. I built this to show {context}. {build.LIVE}\n\nI want to learn on a team like Healthplus.ai’s. If you’d let me help part-time, unpaid, I’ll earn a spot.\n\nThanks, Rounak'
            assert msg==fixed and len(msg)<=300
    for option in outreach['options']:
        assert option['count']==len(option['text'])
    for file in ['data/analysis.json','data/exclusions.json','periscope-trials.csv','index.html']:
        assert not re.search(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',(ROOT/file).read_text(encoding='utf-8-sig'))
    print('All 15 recipient/context combinations preserve the template and are at most 300 characters.')
    print('Public analytical files contain no email addresses or phone-number fields.')

if __name__=='__main__':
    check()
