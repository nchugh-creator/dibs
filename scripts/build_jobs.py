"""Build public/jobs.json from the public SimplifyJobs lists.

Usage: python3 scripts/build_jobs.py interns.json grads.json public/jobs.json
Exits with an error, and writes nothing, if the result looks wrong.
"""
import json
import re
import sys
import time

MAX_AGE_DAYS = 45
MIN_ROLES = 500

STATES = {
    'Alabama': 'AL', 'Alaska': 'AK', 'Arizona': 'AZ', 'Arkansas': 'AR', 'California': 'CA', 'Colorado': 'CO',
    'Connecticut': 'CT', 'Delaware': 'DE', 'Florida': 'FL', 'Georgia': 'GA', 'Hawaii': 'HI', 'Idaho': 'ID',
    'Illinois': 'IL', 'Indiana': 'IN', 'Iowa': 'IA', 'Kansas': 'KS', 'Kentucky': 'KY', 'Louisiana': 'LA',
    'Maine': 'ME', 'Maryland': 'MD', 'Massachusetts': 'MA', 'Michigan': 'MI', 'Minnesota': 'MN',
    'Mississippi': 'MS', 'Missouri': 'MO', 'Montana': 'MT', 'Nebraska': 'NE', 'Nevada': 'NV',
    'New Hampshire': 'NH', 'New Jersey': 'NJ', 'New Mexico': 'NM', 'New York': 'NY', 'North Carolina': 'NC',
    'North Dakota': 'ND', 'Ohio': 'OH', 'Oklahoma': 'OK', 'Oregon': 'OR', 'Pennsylvania': 'PA',
    'Rhode Island': 'RI', 'South Carolina': 'SC', 'South Dakota': 'SD', 'Tennessee': 'TN', 'Texas': 'TX',
    'Utah': 'UT', 'Vermont': 'VT', 'Virginia': 'VA', 'Washington': 'WA', 'West Virginia': 'WV',
    'Wisconsin': 'WI', 'Wyoming': 'WY', 'District of Columbia': 'DC',
}
CODES = set(STATES.values())
SHORT = {
    'NYC': ('New York, NY', 'NY'), 'SF': ('San Francisco, CA', 'CA'), 'LA': ('Los Angeles, CA', 'CA'),
    'United States': ('United States', 'US'), 'USA': ('United States', 'US'),
}
FIELDS = {
    'Software Engineering': 'Software', 'Data Science, AI & Machine Learning': 'Data and AI',
    'AI/ML/Data': 'Data and AI', 'Product Management': 'Product', 'Quant': 'Quant finance',
    'Quantitative Finance': 'Quant finance', 'Hardware Engineering': 'Hardware',
}
LAST_MONTH = {'Winter': 3, 'Spring': 6, 'Summer': 9, 'Fall': 12}


def us_location(text):
    """Return (label, state code), or None for places outside the US."""
    text = text.strip()
    if text in SHORT:
        return SHORT[text]
    if re.fullmatch(r'Remote( in (USA?|United States))?', text):
        return 'Remote (US)', 'Remote'
    if text in STATES:
        return text, STATES[text]
    m = re.fullmatch(r'(.+), ([A-Z]{2})(, USA?)?', text)
    if m and m[2] in CODES:
        return f'{m[1]}, {m[2]}', m[2]
    return None


def upcoming_terms(terms, now):
    out = []
    for term in terms:
        m = re.fullmatch(r'(Winter|Spring|Summer|Fall) (20\d\d)', term)
        if not m or int(m[2]) > now.tm_year + 2:
            continue
        if (int(m[2]), LAST_MONTH[m[1]]) >= (now.tm_year, now.tm_mon):
            out.append(term)
    return out


def build(sources):
    ts, now = time.time(), time.localtime()
    jobs, seen = [], set()
    for path, kind in sources:
        with open(path, encoding='utf-8') as f:
            rows = json.load(f)
        for x in rows:
            if not (x.get('active') and x.get('is_visible')) or ts - x['date_posted'] > MAX_AGE_DAYS * 86400:
                continue
            places = [p for p in map(us_location, x['locations']) if p]
            if not places or not x['url'].startswith('https://'):
                continue
            terms = upcoming_terms(x.get('terms', []), now)
            if kind == 'Internship' and x.get('terms') and not terms and x['terms'] != ['N/A']:
                continue
            title = re.sub(r'\s+', ' ', x['title']).strip()
            company = x['company_name'].strip()
            key = (company.lower(), title.lower(), places[0][0])
            if not title or not company or key in seen:
                continue
            seen.add(key)
            url = re.sub(r'[?&](utm_[a-z]+|ref)=[^&]*', '', x['url'])
            if '?' not in url:
                url = url.replace('&', '?', 1)
            job = {
                'i': x['id'], 'c': company, 't': title, 'k': kind, 'f': FIELDS.get(x['category'], x['category']),
                'l': list(dict.fromkeys(p for p, _ in places))[:6], 's': sorted({s for _, s in places}),
                'm': terms, 'g': x.get('degrees', []), 'p': x['date_posted'], 'u': url,
            }
            if x.get('sponsorship', 'Other') != 'Other':
                job['v'] = x['sponsorship']
            jobs.append(job)
    return sorted(jobs, key=lambda j: -j['p'])


def main():
    interns, grads, target = sys.argv[1:]
    jobs = build([(interns, 'Internship'), (grads, 'New grad')])
    kinds = {j['k'] for j in jobs}
    if len(jobs) < MIN_ROLES or len(kinds) < 2:
        sys.exit(f'Only {len(jobs)} roles of kinds {kinds}. Keeping the old file.')
    with open(target, 'w', encoding='utf-8') as f:
        f.write('[\n' + ',\n'.join(json.dumps(j, ensure_ascii=False, separators=(',', ':')) for j in jobs) + '\n]\n')
    age = (time.time() - jobs[0]['p']) / 86400
    print(f'{len(jobs)} roles, newest is {age:.1f} days old')
    if age > 5:
        print('::warning::The newest listing is over 5 days old. The source may have moved to a new repository.')


if __name__ == '__main__':
    main()
