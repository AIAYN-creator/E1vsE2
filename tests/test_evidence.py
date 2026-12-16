from datetime import datetime, timedelta

from e1vse2.evidence import (
    VICENT_ANDRES_ESTELLES,
    Sighting,
    events,
    left_from,
    lloma_llarga_on_empalme,
    read,
    shuttle_runs,
)
from e1vse2.gtfs import Departure
from e1vse2.metro import EMPALME, LA_GRANJA

START = datetime(2026, 12, 17, 8, 0)
MIN = timedelta(minutes=1)
POLL = timedelta(seconds=30)

ESTELLES = "Vicent Andrés Estellés"
LLARGA = "Ll. Llarga - Terramelar"


def recorded(trams, until=40 * MIN, off=()):
    """Both panels every 30 s. Trams are (destination, leaves Empalme, on the Empalme panel,
    minutes to La Granja). Each panel lists a tram for the 15 minutes before it gets there, and
    the Empalme panel always has a metro on it, as the real one does."""
    sightings = []
    t = START
    while t < START + until:
        if not any(a <= t - START < b for a, b in off):
            sightings.append(Sighting(t, EMPALME, "1", "Torrent", 5))
            for destination, leaves, on_empalme, run in trams:
                leaves = START + leaves
                reaches = leaves + run
                if on_empalme and leaves - 15 * MIN < t <= leaves:
                    left = int((leaves - t).total_seconds() // 60)
                    sightings.append(Sighting(t, EMPALME, "4", destination, left))
                if reaches - 15 * MIN < t <= reaches:
                    left = int((reaches - t).total_seconds() // 60)
                    sightings.append(Sighting(t, LA_GRANJA, "4", destination, left))
        t += POLL
    return sightings


def verdicts(sightings, key=VICENT_ANDRES_ESTELLES):
    return [f.verdict for f in left_from(events(sightings), sightings, key)]


def test_estelles_on_the_empalme_panel_left_from_empalme_1():
    assert verdicts(recorded([(ESTELLES, 20 * MIN, True, 2 * MIN)])) == ["empalme_1"]


def test_estelles_never_on_the_empalme_panel_left_from_empalme_2():
    assert verdicts(recorded([(ESTELLES, 20 * MIN, False, 2 * MIN)])) == ["empalme_2"]


def test_without_recordings_of_empalme_it_cannot_tell():
    sightings = [
        s for s in recorded([(ESTELLES, 20 * MIN, False, 2 * MIN)]) if s.station == LA_GRANJA
    ]
    assert verdicts(sightings) == ["unknown"]


def test_two_trams_twenty_minutes_apart_are_judged_separately():
    trams = [(ESTELLES, 16 * MIN, True, 2 * MIN), (ESTELLES, 36 * MIN, False, 2 * MIN)]
    assert verdicts(recorded(trams, until=50 * MIN)) == ["empalme_1", "empalme_2"]


class Timetable:
    def __init__(self, *minutes, through=()):
        self.departures = [Departure(START + m, True) for m in minutes]
        self.departures += [Departure(START + m, False) for m in through]

    def upcoming(self, now, horizon):
        return [d for d in self.departures if now <= d.at <= now + horizon]


def test_the_shuttle_on_time_and_late():
    sightings = recorded(
        [(LLARGA, 18 * MIN, False, 2 * MIN), (LLARGA, 38 * MIN + 4 * MIN, False, 2 * MIN)],
        until=60 * MIN,
    )
    runs = shuttle_runs(events(sightings), Timetable(18 * MIN, 38 * MIN))
    assert [round(r.minutes) for r in runs] == [2, 6]


def test_a_lloma_llarga_tram_from_further_back_is_not_taken_for_the_shuttle():
    sightings = recorded([(LLARGA, 18 * MIN, True, 2 * MIN)])
    assert shuttle_runs(events(sightings), Timetable(through=[18 * MIN])) == []


def test_lloma_llarga_on_the_empalme_panel_is_told_apart_from_the_shuttle():
    sightings = recorded([(LLARGA, 18 * MIN, True, 2 * MIN), (LLARGA, 34 * MIN, True, 2 * MIN)])
    found = events(sightings)
    assert lloma_llarga_on_empalme(found, Timetable(19 * MIN)) == [
        (START + 18 * MIN, True),
        (START + 34 * MIN, False),
    ]


def test_reads_what_the_recorder_writes(tmp_path):
    path = tmp_path / "2026-12-17.csv"
    path.write_text(
        "at,station,line,destination,wait,minutes\n"
        "2026-12-17T08:00:00+01:00,105,4,Vicent Andrés Estellés,5 min,5\n"
        "2026-12-17T08:00:00+01:00,105,4,Dr. Lluch,--,\n",
        encoding="utf-8",
    )
    [sighting] = read([path])
    assert sighting.at == START
    assert sighting.minutes == 5
    assert sighting.destination == ESTELLES
