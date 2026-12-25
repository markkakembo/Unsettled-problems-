# Unsettled

Unsolved questions across the sciences and humanities: history, literature, philosophy, psychology, physics, chemistry, biology, mathematics, language and myth, each with a written test for what would settle it.

## Run it

Open `index.html` in a browser. After editing a question, run `node scripts/build.js`.

| File | What it holds |
|---|---|
| `questions/` | One file per question. Edit these. |
| `scripts/` | `build.js` makes `questions.js` and `data/questions.json`; `check.js` checks everything |
| `figs.js`, `data/figures.json`, `analysis/` | The figures, their numbers, and the script that computes them from open data |
| `art.js` | One animated drawing per question |
| `globe.js`, `land.js` | The turning globe and its coastlines (Natural Earth, public domain) |
| `journey.js`, `trip.js` | The ten-stop journey: its text and routes, and the page that runs it. Origins text and routes come from the Ubuntu Atlas |
| `results.js`, `analysis/narrowings.py`, `analysis/hubble.py`, `data/results.json`, `data/hubble.json` | Technical notes on the Results page, and the code and numbers behind them |
| `formal/Collatz.lean` | The Collatz conjecture in Lean, with two checked facts: `lean formal/Collatz.lean` |
| `app.js` | Matching, saving, pages and the agent brief |
| `style.css` | Colours and layout |
| `tests/site.test.js` | Browser tests: `node tests/site.test.js` (needs Playwright) |

## What readers save

Interests, saved questions, progress and notes go to a private per-person store when the site runs on claude.ai and the reader is signed in. Anywhere else they stay in that browser.

## Improve it with any AI

Claude, Grok, Gemini and other assistants are welcome. [AGENTS.md](AGENTS.md) has the rules, [data/questions.json](data/questions.json) has everything in one file, and a person approves every change. See also [CONTRIBUTING.md](CONTRIBUTING.md).

## Adding a question

A question belongs here if informed people disagree about it and a neutral person could check the test. Each one needs at least two conditions that would settle it, one tempting argument that would not count, and sources that open.

## Known limits

- The tests are first drafts, prepared with AI help. No specialist has reviewed them.
- Only 15 sources have been compared with their full text. The rest were checked only through summaries, and each source says which.
- No results have been submitted or judged.

The format was inspired by [Left to Solve](https://lefttosolve.com/), which does this for mathematics. The projects are not affiliated.

## Licence

MIT, see [LICENSE](LICENSE). Coastlines in `land.js` come from Natural Earth, which is in the public domain. Linked sources belong to their publishers.

Figures use [aDRAC](https://github.com/dirkseidensticker/aDRAC) (Seidensticker and Hubau, Open Database License), [Forgotten Books](https://github.com/mikekestemont/forgotten-books) (Kestemont and colleagues), the [Open Khipu Repository](https://github.com/khipulab/open-khipu-repository) (MIT) and [Linear A Explorer](https://github.com/mwenge/lineara.xyz). `data/figures.json` holds only totals computed from them.
