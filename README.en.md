<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="src/e1vse2/static/icon-512.png">
    <img src="src/e1vse2/static/icon-512-light.png" width="112" alt="E1vsE2 logo: a tram seen from the front">
  </picture>
</p>

<h1 align="center">Empalme 1 or Empalme 2?</h1>

<p align="center">
  Tells you which platform to go to at Empalme for the tram up to Campus (Burjassot) on Metrovalencia, in Valencia.
</p>

<p align="center">
  <a href="https://e1vse2.vercel.app"><img src="https://img.shields.io/badge/web-e1vse2.vercel.app-000?logo=vercel" alt="Web: e1vse2.vercel.app"></a>
  <a href="https://github.com/AIAYN-creator/E1vsE2/actions/workflows/ci.yml"><img src="https://github.com/AIAYN-creator/E1vsE2/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/AIAYN-creator/E1vsE2/actions/workflows/timetable.yml"><img src="https://github.com/AIAYN-creator/E1vsE2/actions/workflows/timetable.yml/badge.svg" alt="Shuttle timetable"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/dependencies-0-brightgreen" alt="No dependencies"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/AIAYN-creator/E1vsE2" alt="MIT licence"></a>
</p>

<p align="center">
  <a href="https://github.com/AIAYN-creator/E1vsE2">Castellano</a> · <a href="README.va.md">Valencià</a> · <strong>English</strong>
</p>

---

<p align="center">
  <a href="https://e1vse2.vercel.app"><strong>Open e1vse2.vercel.app →</strong></a>
</p>

## The problem

At Empalme, the line 4 tram to Lloma Llarga leaves from **Empalme 2**, and every other one from **Empalme 1**. Either takes you to Campus, but the display at Empalme 1 doesn't show the trams at Empalme 2. Off the metro, you can't tell which platform to head for.

## In action

At **13:37**, the display board at Empalme did not list any tram to Vicent Andrés Estellés. E1vsE2 showed **Empalme 1 · 13:38** — and it departed on that exact minute.

| Empalme display (13:37) | E1vsE2 (13:37:38) |
|---|---|
| ![Empalme next-trains display at 13:37, listing Fira Valencia and Mas del Rosari but not Vicent Andrés Estellés](docs/assets/empalme-panel.jpg) | ![E1vsE2 screenshot showing Empalme 1 for Vicent Andrés Estellés, departing at 13:38](docs/assets/e1vse2-1338.png) |

This isn't a one-off: from **22 December to 1 January**, Empalme's display missed **62%** of Empalme 1 trams (**606 of 970**), up from just **1 of 303** before the fault.

## How it works

It compares when the next tram leaves Empalme from each platform and tells you the first one you can still catch:

- **Empalme 1**, from the live panel at **La Granja** (the next stop up), less the travel time: Empalme's own panel often fails and is only used as a fallback.
- **Empalme 2**, from the official shuttle timetable — reliable here because it **starts** its run at Empalme and carries no delay from earlier stops — cross-checked against what appears on the panel on its way back. Checked across 500+ recorded runs: ~91% leave close to schedule.
- When in doubt, it doesn't guess: it says "I don't know" or "either will do".

The details are in [How it works](docs/en/how-it-works.md).

## Usage

On your phone, open **[e1vse2.vercel.app](https://e1vse2.vercel.app)**. The page is in Spanish.

In a terminal, with Python 3.10 or later:

```sh
pip install git+https://github.com/AIAYN-creator/E1vsE2
e1vse2          # EMPALME 2
e1vse2 --json   # the full answer, for scripts and AI agents
```

There is also a JSON API at [`/api/anden`](https://e1vse2.vercel.app/api/anden). Everything is in [Usage](docs/en/usage.md).

## Status

In testing: the web and the CLI work and are being checked on the platform. What's left is in the [roadmap](docs/en/roadmap.md).

## Documentation

| | |
|---|---|
| [How it works](docs/en/how-it-works.md) | The rule, the data sources, and when it says "I don't know" |
| [Usage](docs/en/usage.md) | The web, the CLI, the JSON API, and what each answer means |
| [Development](docs/en/development.md) | Setup, layout, deployment, timetable, icons, and recordings |
| [Roadmap](docs/en/roadmap.md) | What's done and what's left before launch |
| [Contributing](docs/en/contributing.md) | How to propose changes |
| [Security](docs/en/security.md) | How to report a security issue |

## Disclaimer

An independent project, not affiliated with Metrovalencia or FGV. The logo is a generic tram pictogram. It uses the public data on Metrovalencia's website, which may change, run late, or fail: treat it as a helping hand, not an official timetable.

## Licence

[MIT](LICENSE) © 2026 AIAYN-creator
