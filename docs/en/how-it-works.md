# How it works

[← Back to the README](../../README.en.md) · [Castellano](../es/how-it-works.md) · [Valencià](../va/how-it-works.md) · **English**

- [The problem](#the-problem)
- [The rule](#the-rule)
- [The data sources](#the-data-sources)
- [What we know about the data](#what-we-know-about-the-data)
- [When it says "I don't know"](#when-it-says-i-dont-know)
- [Going easy on Metrovalencia](#going-easy-on-metrovalencia)

## The problem

Since Empalme was split into two platforms, the line 4 tram to **Lloma Llarga - Terramelar** leaves from **Empalme 2**, and the rest (Mas del Rosari, Fira València, Vicent Andrés Estellés) from **Empalme 1**. Any of them takes you to Campus (Burjassot).

The display at Empalme 1 doesn't show the trams at Empalme 2, so off the metro you can't tell which platform to head for. Metrovalencia's website has the same blind spot: its "next trains" panel for Empalme only shows the Lloma Llarga shuttle for a while beforehand, as it returns towards Empalme, and drops it once it is waiting at the platform.

It only matters on the way there. On the way back, both platforms lead to the same interchange with lines 1, 2 and 7.

## The rule

It compares **when the next tram leaves Empalme** from each platform, and the first one you can still reach wins:

```
E1: Fira València, leaves at 20:22   (live panel)
E2: Lloma Llarga, leaves at 20:28    (timetable)
→ EMPALME 1
```

- A tram the panel shows at "0 min" is already pulling out and doesn't count. Nothing else needs tuning: if you miss the shuttle, the next tram is certainly from Empalme 1, since the shuttle runs every 20 minutes; if you miss the Empalme 1 tram, you just ask again.
- It looks up to an hour ahead, because at night the trams to Campus run every 20 minutes or more.
- A timetabled shuttle only counts as far ahead as the panel reaches at that moment (about 20 minutes by day, over 40 at night). Beyond that, an Empalme 1 tram could leave first without being on the panel yet.

The code is in [`src/e1vse2/rule.py`](../../src/e1vse2/rule.py).

## The data sources

| Platform | Source | Why it can be trusted |
|---|---|---|
| **Empalme 1** | The live "next trains" panel of La Granja, the next stop, less the 3 minutes it takes to get there | It follows every tram in real time, late ones included |
| **Empalme 2** | The [official GTFS timetable](https://www.metrovalencia.es/google_transit_feed/google_transit.zip) of the Lloma Llarga shuttle | The shuttle **starts** its run at Empalme, so it carries no delays and nearly always leaves on time |

Empalme's panel is read at the same time: the Lloma Llarga trams come from it, and it stands in for La Granja's if that one doesn't answer or lists no Empalme 1 tram.

The panels are the same ones Metrovalencia's website uses. There is no public API: the app reads the response the website requests from its own server ([`src/e1vse2/metro.py`](../../src/e1vse2/metro.py)). A browser can't request it directly because Metrovalencia's CORS headers are malformed, so the web needs a server of its own.

The timetable is extracted from the GTFS feed ([`src/e1vse2/gtfs.py`](../../src/e1vse2/gtfs.py)). The web ships it inside the package and GitHub Actions refreshes it weekly. The CLI downloads it and keeps it in the user's cache (about 12 KB) for a week.

## What we know about the data

- **Empalme's panel isn't always live.** Since the night of 21 December 2026 it has given Empalme 1 trams their timetabled time, and dropped late ones before they came. La Granja's still sees them. From 22 December to 1 January, 62% of the Empalme 1 trams that reached La Granja (606 of 970) were no longer on Empalme's panel when they came; from the 16th to the 20th, just 1 of 303. Over the days recorded from the 16th to the 26th, using La Granja raises correct answers from 83% to 91% on the affected days and leaves them about the same, around 92%, on the others. The real passing time is also worked out from La Granja's panel, so the comparison favours it a little.
- **The shuttle on the panel.** Empalme's panel shows it while it returns from Lloma Llarga, from about 14 to 8 minutes before it leaves, and drops it once it waits at Empalme 2. So when a Lloma Llarga tram on the panel matches a timetabled departure, it is recognised as the shuttle.
- **The shuttle is sometimes late.** Of 515 runs recorded from 16 December to 1 January, 9% left about 2 minutes late or more. The app can't see that on the panels, so in those cases it gives the shuttle up for gone too soon.
- **From Empalme 1 to La Granja takes about 3 minutes, peak or off-peak.** That is the median from 16 to 20 December, while Empalme's panel was live, with no clear difference between peak hours and the rest of the day. That weekend it came out somewhat longer, between 3 and 4. From Palau de Congressos, the stop before Empalme, to La Granja it is 4 to 5 minutes at any time of day, though that has only been recorded over Christmas (27 December to 1 January). The panels count whole minutes, so they can't be more precise.
- **The first to leave is the first to reach Campus.** From La Granja to Campus, trams from both platforms take 2 to 3 minutes; any difference is smaller than the panels can measure. In 330 of 332 pairs of consecutive trams from different platforms, the first through La Granja was also the first to Campus.
- **The timetable.** On weekdays the shuttle leaves Empalme at **:08, :28 and :48**, from 06:22 to 22:33. At weekends and on holidays, every 30 minutes for most of the day; early on Saturdays, every 40.
- **What the GTFS feed doesn't know.** Empalme is a single stop: the two platforms aren't told apart. The shuttle is recognised because its trips start at Empalme and end at Lloma Llarga. Some Empalme 1 trams, such as those to Fira València, aren't in the feed at all; that's why Empalme 1 comes from the live panel.
- **What is still to be confirmed** is in the [roadmap](roadmap.md#0-decisions-first) and is checked with the [panel recordings](development.md#checking-the-assumptions-with-data).

## When it says "I don't know"

When in doubt, it doesn't guess:

- **"I don't know"**, if the next tram is one whose platform nobody has confirmed, such as those coming from Beterò and running on to Lloma Llarga.
- **"Either will do"**, if trams leave from both platforms less than a minute apart.
- **"I can't see any tram"**, if there is none to Campus in the next hour.

The web shows these messages in Spanish.

## Going easy on Metrovalencia

Each of the two panels is requested at most once every 20 seconds, however many people use the web. Responses carry `s-maxage=20`, so Vercel's CDN serves everyone else from its cache. Requests identify themselves with their own `User-Agent`, which links to this repository.
