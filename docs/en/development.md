# Development

[← Back to the README](../../README.en.md) · [Castellano](../es/development.md) · [Valencià](../va/development.md) · **English**

- [Setting up](#setting-up)
- [Layout](#layout)
- [The web locally](#the-web-locally)
- [Publishing the web](#publishing-the-web)
- [CI/CD](#cicd)
- [The shuttle timetable](#the-shuttle-timetable)
- [The logo and icons](#the-logo-and-icons)
- [Checking the assumptions with data](#checking-the-assumptions-with-data)

To propose changes, read the [contributing guide](contributing.md) too.

## Setting up

```sh
git clone https://github.com/AIAYN-creator/E1vsE2
cd E1vsE2
python -m venv .venv
# Windows: .venv\Scripts\activate · Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check . && ruff format --check .
```

The tests never touch the network: they use real panel responses saved in [`tests/fixtures/`](../../tests/fixtures/). [CI](https://github.com/AIAYN-creator/E1vsE2/actions/workflows/ci.yml) runs them on Python 3.10 and 3.13 on every `push`.

## Layout

| Path | What's there |
|---|---|
| [`src/e1vse2/rule.py`](../../src/e1vse2/rule.py) | The rule that picks the platform |
| [`src/e1vse2/metro.py`](../../src/e1vse2/metro.py) | Reading Metrovalencia's "next trains" panel |
| [`src/e1vse2/live.py`](../../src/e1vse2/live.py) | Reading the Empalme and La Granja panels together |
| [`src/e1vse2/gtfs.py`](../../src/e1vse2/gtfs.py) | Extracting the shuttle timetable from the GTFS feed |
| [`src/e1vse2/clock.py`](../../src/e1vse2/clock.py) | Spanish time, wherever the code runs |
| [`src/e1vse2/cli.py`](../../src/e1vse2/cli.py) | The command line |
| [`src/e1vse2/web.py`](../../src/e1vse2/web.py) | The web and the API, a WSGI app with no dependencies |
| [`src/e1vse2/evidence.py`](../../src/e1vse2/evidence.py) | Analysis of the panel recordings |
| [`app.py`](../../app.py) | The entry point Vercel looks for |
| [`tools/`](../../tools/) | Recorder and its Windows installer, analysis of the recordings, check of the live web, timetable updater and icon generator |

## The web locally

```sh
python -m e1vse2.web
```

Open <http://localhost:8000>. Change the port with the `PORT` variable. The API is at <http://localhost:8000/api/anden>.

## Publishing the web

The web runs on [Vercel](https://vercel.com) (free Hobby plan) and is republished on every `push` to `main`. To publish it under another account:

1. In Vercel, *Add New → Project* and import the repository.
2. *Deploy*. Nothing to configure: Vercel finds the app in [`app.py`](../../app.py).

Or from a terminal, with the [Vercel CLI](https://vercel.com/docs/cli):

```sh
vercel login
vercel deploy --prod
```

Since it is a plain WSGI app, it also runs on any server with Gunicorn, uWSGI or similar, pointed at `app:app`.

## CI/CD

`main` is protected: changes go in through pull requests, with CI green, no `push --force`, and a linear history.

| Workflow | When | What it does |
|---|---|---|
| [CI](https://github.com/AIAYN-creator/E1vsE2/actions/workflows/ci.yml) | Every pull request and every `push` to `main` | Lint and tests on Python 3.10 and 3.13; builds the package, installs it in a clean environment and checks it carries the timetable and the icons |
| Vercel | Every `push` to `main` (and a preview per pull request) | Publishes the web |
| [Deploy](https://github.com/AIAYN-creator/E1vsE2/actions/workflows/deploy.yml) | When Vercel finishes publishing `main`, and every morning | Checks that the live web answers: [`tools/smoke.py`](../../tools/smoke.py) |
| [Shuttle timetable](https://github.com/AIAYN-creator/E1vsE2/actions/workflows/timetable.yml) | Every Monday | If the timetable changed, opens a pull request that merges itself once CI is green |
| [Dependabot](../../.github/dependabot.yml) | Monthly | Proposes updates to the Actions versions |

The check of the live web can also be run by hand: `python tools/smoke.py https://e1vse2.vercel.app`.

## The shuttle timetable

The timetable ships inside the package, in [`src/e1vse2/data/lloma-llarga.json`](../../src/e1vse2/data/lloma-llarga.json). The [Shuttle timetable](https://github.com/AIAYN-creator/E1vsE2/actions/workflows/timetable.yml) workflow checks it every Monday. If it changed, it opens a pull request that merges itself once CI is green. It can be run by hand from GitHub Actions, or locally:

```sh
python tools/update_timetable.py
```

## The logo and icons

The logo (in black and in white), the favicons and the share image are in [`src/e1vse2/static/`](../../src/e1vse2/static/). The logo is drawn from rectangles alone, with no fonts. Regenerating them takes Pillow and a very heavy font for the share image's text:

```sh
pip install pillow
python tools/make_icons.py --font C:/Windows/Fonts/seguibl.ttf
```

The web links each icon with a fingerprint of its contents (`?v=…`), so browsers pick up a new drawing as soon as it changes.

## Checking the assumptions with data

The rule takes a few things for granted that still need confirming (they are in the [roadmap](roadmap.md#0-decisions-first)). To check them, the panels of four stops are recorded: Empalme, the one before (Palau de Congressos), the one after (La Granja), and Campus:

```sh
python tools/measure.py   # leave it recording for days: all four panels every 30 s, 5:00 to 23:00
python tools/check.py     # whenever you like: reads everything recorded and answers
```

`check.py` answers, across every recorded day:

1. **Whether every tram to Vicent Andrés Estellés leaves from Empalme 1.** One that reaches La Granja without having shown up on Empalme's panel first left from Empalme 2. Since 21 December 2026 this gives false Empalme 2s, because Empalme's panel drops late trams.
2. **Which Lloma Llarga trams show up on Empalme's panel:** the shuttle on its way back, or one passing through.
3. **Whether the shuttle keeps to its timetable:** its arrival at La Granja against its departure time, with delays listed.

Recordings are saved in `data/mediciones/`, one CSV per day, and are not committed.

To record for weeks on end, the recorder is best kept independent of an open terminal. On Windows, this script sets it up as a scheduled task: it starts at sign-in, with no window, and is launched again every 10 minutes if it has stopped (if it is already recording, no second copy starts):

```powershell
powershell -ExecutionPolicy Bypass -File tools\install_recorder.ps1           # install or update
powershell -ExecutionPolicy Bypass -File tools\install_recorder.ps1 -Quitar   # stop and remove it
```

It only records while the computer is on and online: if it sleeps or loses its connection, the gap shows in `check.py` as "sin datos suficientes" (not enough data).
