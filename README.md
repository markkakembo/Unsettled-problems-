# Unsettled

Open questions in history, literature, philosophy and psychology, each with a written test for what would settle it.

## Run it

Open `index.html` in a browser. There is no build step.

| File | What it holds |
|---|---|
| `questions.js` | All the questions, their tests and sources. Edit this to add or fix one. |
| `art.js` | One animated drawing per question |
| `globe.js`, `land.js` | The turning globe and its coastlines (Natural Earth, public domain) |
| `journey.js`, `trip.js` | The ten-stop journey: its text and routes, and the page that runs it. Origins text and routes come from the Ubuntu Atlas |
| `app.js` | Matching, saving, pages and the agent brief |
| `style.css` | Colours and layout |
| `tests/site.test.js` | Browser tests: `node tests/site.test.js` (needs Playwright) |

## What readers save

Interests, saved questions, progress and notes go to a private per-person store when the site runs on claude.ai and the reader is signed in. Anywhere else they stay in that browser.

## Adding a question

A question belongs here if informed people disagree about it and a neutral person could check the test. Each one needs at least two conditions that would settle it, one tempting argument that would not count, and sources that open.

## Known limits

- The tests are first drafts, prepared with AI help. No specialist has reviewed them.
- Sources were checked through search listings and abstracts on 22 December 2026, not read in full.
- No results have been submitted or judged.

The format was inspired by [Left to Solve](https://lefttosolve.com/), which does this for mathematics. The projects are not affiliated.

## Licence

MIT, see [LICENSE](LICENSE). Coastlines in `land.js` come from Natural Earth, which is in the public domain. Linked sources belong to their publishers.
