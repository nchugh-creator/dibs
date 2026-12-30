# Dibs

Dibs helps US college students find internships and new grad roles, track their applications, and ask for referrals.

- **Matches:** pick from 17 fields, plus place, degree, start term, skills and words to hide.
- **Swipe or search:** go through a stack of matches, or type what you want in the chat box.
- **Applications:** move roles from Saved to Offer, with notes and follow-up dates.
- **Referrals:** open a LinkedIn search for people at the company, write the message, and get a nudge after a week.

## Run it

There is no build step.

```sh
python3 -m http.server 8000 -d public
```

Then open http://localhost:8000.

## How it's put together

| Path | What it does |
| --- | --- |
| `public/index.html`, `styles.css`, `app.js` | The whole app, in plain HTML, CSS and JavaScript |
| `public/tracks.js` | Job fields and the title patterns that define them |
| `public/jobs.json` | Current listings, created by the script below |
| `scripts/build_jobs.py` | Filters the source lists to US roles from the last 45 days |
| `scripts/find_contacts.py` | Adds recruiting emails that employers published in a posting |
| `api/recruiters.js` | Looks up recruiters through Hunter with the visitor's own key |
| `.github/workflows/refresh-jobs.yml` | Updates the listings twice a day |

Vercel deploys every push to `main`, including listing updates.

## Data

Listings come from the public [Summer 2027 internships](https://github.com/SimplifyJobs/Summer2027-Internships) and [new grad](https://github.com/SimplifyJobs/New-Grad-Positions) lists by Simplify and the Pitt Computer Science Club. When a new season's repository opens, update its name in the workflow.

Everything a visitor enters stays in their own browser. There are no accounts. The one server function passes a company name and the visitor's own Hunter key to Hunter, and stores neither.

Dibs is an independent student project. It isn't affiliated with LinkedIn, the list maintainers, or the employers listed.
