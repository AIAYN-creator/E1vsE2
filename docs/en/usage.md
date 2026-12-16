# Usage

[← Back to the README](../../README.en.md) · [Castellano](../es/usage.md) · [Valencià](../va/usage.md) · **English**

- [The web](#the-web)
- [The command line](#the-command-line)
- [The JSON API](#the-json-api)
- [What each answer means](#what-each-answer-means)

## The web

Open **[e1vse2.vercel.app](https://e1vse2.vercel.app)** on your phone. It shows `EMPALME 1` or `EMPALME 2` in large type, with the tram that decides it and the time it leaves. It refreshes itself every 30 seconds, without JavaScript, and follows the system's light or dark mode. The page is in Spanish.

## The command line

You need Python 3.10 or later. There are no dependencies.

```sh
pip install git+https://github.com/AIAYN-creator/E1vsE2
e1vse2
```

```
EMPALME 2
```

For scripts and AI agents, `--json` gives the full answer:

```sh
e1vse2 --json
```

```json
{
  "outcome": "platform",
  "platform": 1,
  "message": "EMPALME 1",
  "first": {"destination": "Fira València", "leaves": "20:22", "minutes": 4.0, "source": "panel"},
  "empalme_1": {"destination": "Fira València", "leaves": "20:22", "minutes": 4.0, "source": "panel"},
  "empalme_2": {"destination": "Ll. Llarga - Terramelar", "leaves": "20:28", "minutes": 9.6, "source": "timetable"}
}
```

The JSON escapes non-ASCII characters (`è`), so it can be piped to a file or another program without encoding trouble, Windows included.

| Exit code | Meaning |
|---|---|
| `0` | There is a platform |
| `1` | No clear answer (`tie`, `unknown_platform`, `no_trams`) |
| `3` | Empalme's panel couldn't be read or the timetable is missing (`error`) |

## The JSON API

```
GET https://e1vse2.vercel.app/api/anden
```

Returns the same JSON as `e1vse2 --json`, plus `checked_at`, the time (in Spain) of the check. It answers `503` with `{"outcome": "error", "message": "..."}` if it can't read the panel or the timetable.

The response is cached for 20 seconds: there is no point asking more often.

## What each answer means

| `outcome` | Message | When |
|---|---|---|
| `platform` | `EMPALME 1` or `EMPALME 2` | The next tram's platform is known |
| `tie` | Either will do | Trams leave from both platforms less than a minute apart |
| `unknown_platform` | I don't know | The next tram is one whose platform hasn't been confirmed |
| `no_trams` | I don't know | There is no tram to Campus in the next hour |
| `error` | What went wrong | No panel or no timetable |

The `message` field is always in Spanish. Each tram (`first`, `empalme_1`, `empalme_2`) gives its destination, the time it leaves Empalme (`leaves`), the minutes to go and where the data comes from: `panel` (live) or `timetable`. The reasons for each case are in [How it works](how-it-works.md#when-it-says-i-dont-know).
