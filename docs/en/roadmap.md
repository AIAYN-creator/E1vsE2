# Roadmap

[← Back to the README](../../README.en.md) · [Castellano](../es/roadmap.md) · [Valencià](../va/roadmap.md) · **English**

- [0. Decisions first](#0-decisions-first)
- [1. Make it work](#1-make-it-work)
- [2. The web](#2-the-web)
- [3. The QR codes](#3-the-qr-codes)
- [4. Launch](#4-launch)
- [Later](#later)

## 0. Decisions first

- [x] The engine is written in Python, with no dependencies.
- [x] The web is hosted on Vercel until February 2027 and then on a server of our own. A server is needed because a browser can't read Metrovalencia's panel (its CORS headers are broken), and in Python it is the same engine as the CLI. Cloudflare is ruled out because LaLiga blocks its IPs during football matches.
- [ ] Confirm that **every** tram to **Vicent Andrés Estellés** leaves from Empalme 1. A regular rider confirms it, and so do the recordings from before the panel's fault: 169 out of 170 from 16 to 20 December, the odd one out falling in a spell when Empalme's panel was frozen. Since the 21st that panel can no longer settle it; Palau de Congressos, the stop before, which Empalme 1 trams pass through, is now recorded instead: from 27 December to 1 January, all 163 that could be checked had come through it.
- [ ] Find out which platform the **Beterò → Lloma Llarga** trams leave from: they pass through Empalme without starting there (at 05:50 and 07:09 on weekdays, 05:47 on weekdays over Christmas, 05:45 on Saturdays and 08:06 on Sundays and holidays). The recordings confirm they run, but not the platform. At Palau de Congressos, the stop before, all four that fell within its recordings show up just before Empalme: around 05:46 on 28, 30 and 31 December, and 08:04 on 1 January. The shuttle never shows there. So they come from further back, like the Empalme 1 trams, and that is most likely their platform. **Someone still has to see it on the platform** before the "I don't know" is removed from [`rule.py`](../../src/e1vse2/rule.py); until then, the app says so when they are next.

Both are checked with [`tools/check.py`](development.md#checking-the-assumptions-with-data).

## 1. Make it work

- [x] Empalme 1 from La Granja's live panel, because Empalme's sometimes shows the timetable; Empalme 2 from the official shuttle timetable.
- [x] `EMPALME 1` or `EMPALME 2` in the CLI, with JSON output.
- [x] When in doubt, say so: an unconfirmed platform, or two trams at almost the same time from different platforms.
- [x] Tests against saved real panel responses, never touching the network.
- [x] Answer at night too, when trams run every 20 minutes or more.
- [x] Check with a few days of recordings that the shuttle keeps to its timetable. From 16 December to 1 January: 515 runs, 9% reaching La Granja 2 minutes or more later than usual (usually 2.5 after its departure time; 9 at worst).
- [ ] If the shuttle is often late, correct its time from live data. La Granja's panel won't do: it sticks at "2 min" while the shuttle waits at Empalme, but also once it has left. Treating it as "still at Empalme" made the answers worse or no better with every margin tried.
- [x] See from Campus's panel which platform gets you there first: the one whose tram leaves first. From La Granja on, both [take about the same](how-it-works.md#what-we-know-about-the-data).
- [x] Check whether the 3 minutes from Empalme 1 to La Granja change with the time of day: no clear difference, so they stay. Still to be repeated at Palau de Congressos on ordinary working days, since so far it has only been recorded over Christmas.
- [ ] Measure the accuracy against Palau de Congressos, independent of La Granja.
- [ ] A test week on the platform, noting every miss and filming shots for the video.

## 2. The web

- [x] `/` with the platform in large type and [`/api/anden`](usage.md#the-json-api) with the JSON. No JavaScript; it reloads itself every 30 s.
- [x] Designed for phones, in light and dark mode.
- [x] Logo, favicons and share image.
- [x] Live on Vercel: <https://e1vse2.vercel.app>
- [ ] Buy `e1vse2.com` before any QR code is printed, and point it at the web.
- [ ] In February 2027, move it to a server of our own (Ubuntu Server) with its own IP, not behind Cloudflare. First, check that the ISP gives a public IP (no CGNAT).

## 3. The QR codes

- [ ] Point them at a path on our own domain (such as `e1vse2.com/qr`), so it can be redirected if the web ever moves. Never at `vercel.app`.
- [ ] Decide where they go: posters at the university, class groups or, with permission, FGV or the university. Without permission, nothing stuck up in the station.

## 4. Launch

- [ ] A quiet launch among friends and classmates to catch the remaining bugs.
- [ ] Edit the video from the real shots on the platform.
- [ ] Big launch: the video and posts in university groups, social networks and open-source communities.

## Later

- Publish the recordings every month, as files on a GitHub release, so anyone can study punctuality without recording for weeks. Kept out of the git history, which would otherwise grow without end.
- An MCP server so an AI assistant can answer "should I go to E1 or E2?".
- If FGV puts a display at Empalme 2 and publishes it on its website, read it directly. The tool will still be useful, since the Empalme 2 display can't be seen from Empalme 1.
