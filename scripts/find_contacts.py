"""Collect recruiting emails that employers published in their own job postings.

Usage: python3 scripts/find_contacts.py public/jobs.json data/contacts.json

Adds them to jobs.json as "e", and keeps a list of postings already checked.
Only reads the public job board APIs of Greenhouse, Lever and
SmartRecruiters. It never guesses an address, and skips inboxes meant for
something else, such as disability accommodations, privacy or fraud reports.
"""
import concurrent.futures as cf
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request

EMAIL = re.compile(r'[A-Za-z0-9][A-Za-z0-9._%+-]*@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}')
WRONG_INBOX = re.compile(
    r'accom|disab|\bada\b|\beeo|privacy|gdpr|ccpa|legal|complian|security|abuse|fraud|phish|scam|report|'
    r'support|help|press|media|sales|noreply|no-reply|donotreply|benefit|leave|agency|vendor|example|dpo|ethic', re.I)
WRONG_CONTEXT = re.compile(
    r'accommodat|disabilit|impairment|assistive|privacy|personal (data|information)|fraud|scam|phish|legitimate|'
    r'impersonat|verify|agenc(y|ies)|unsolicited|only (send|contact|email|communicat)|official', re.I)


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'dibs-job-finder (github.com/nchugh-creator/dibs)'})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def posting_text(url):
    """Return the posting's text from a public job board API, or None if the board isn't supported."""
    p = urllib.parse.urlparse(url)
    q = urllib.parse.parse_qs(p.query)
    parts = [x for x in p.path.split('/') if x]
    if p.netloc.endswith('greenhouse.io') and 'jobs' in parts and parts.index('jobs') > 0:
        i = parts.index('jobs')
        d = get(f'https://boards-api.greenhouse.io/v1/boards/{parts[i - 1]}/jobs/{parts[i + 1]}')
        return html.unescape(d.get('content', ''))
    if p.netloc == 'jobs.lever.co' and len(parts) >= 2:
        d = get(f'https://api.lever.co/v0/postings/{parts[0]}/{parts[1]}')
        return ' '.join([d.get('description', ''), d.get('additional', '')] + [x.get('content', '') for x in d.get('lists', [])])
    if p.netloc == 'jobs.smartrecruiters.com' and len(parts) >= 2:
        d = get(f'https://api.smartrecruiters.com/v1/companies/{parts[0]}/postings/{parts[1].split("-")[0]}')
        return ' '.join(s.get('text', '') for s in d.get('jobAd', {}).get('sections', {}).values() if isinstance(s, dict))
    return None


def published_emails(text):
    text = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', text)))
    out = []
    for m in EMAIL.finditer(text):
        near = text[max(0, m.start() - 260):m.end() + 120]
        if WRONG_INBOX.search(m[0].split('@')[0]) or WRONG_CONTEXT.search(near):
            continue
        out.append((m[0].lower(), text[max(0, m.start() - 110):m.end() + 60].strip()))
    return out


def main():
    jobs = json.load(open(sys.argv[1], encoding='utf-8'))
    try:
        old = json.load(open(sys.argv[2], encoding='utf-8'))
    except (OSError, ValueError):
        old = {}
    checked, todo, found = {}, [], {}
    for j in jobs:
        if j['i'] in old:
            checked[j['i']] = old[j['i']]
        else:
            todo.append(j)

    def look(j):
        try:
            text = posting_text(j['u'])
        except Exception as e:
            return j, None, type(e).__name__
        return j, text, 'ok' if text is not None else 'unsupported'

    tally = {}
    with cf.ThreadPoolExecutor(6) as pool:
        for j, text, state in pool.map(look, todo):
            tally[state] = tally.get(state, 0) + 1
            if state == 'ok':
                hits = published_emails(text)
                checked[j['i']] = sorted({e for e, _ in hits})[:2]
                for e, ctx in hits:
                    found.setdefault((j['c'], e), ctx)
    for j in jobs:
        j.pop('e', None)
        if checked.get(j['i']):
            j['e'] = checked[j['i']]
    with open(sys.argv[1], 'w', encoding='utf-8') as f:
        f.write('[\n' + ',\n'.join(json.dumps(j, ensure_ascii=False, separators=(',', ':')) for j in jobs) + '\n]\n')
    os.makedirs(os.path.dirname(sys.argv[2]) or '.', exist_ok=True)
    with open(sys.argv[2], 'w', encoding='utf-8') as f:
        f.write('{\n' + ',\n'.join(f'{json.dumps(k)}:{json.dumps(v)}' for k, v in sorted(checked.items())) + '\n}\n')
    print(tally, 'jobs with an email:', sum(1 for v in checked.values() if v))
    for (c, e), ctx in sorted(found.items()):
        print(f'{c} | {e} | {ctx}')


if __name__ == '__main__':
    main()
