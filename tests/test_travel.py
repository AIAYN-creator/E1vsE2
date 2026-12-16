from datetime import datetime, timedelta, timezone

import pytest

from e1vse2.metro import EMPALME, LA_GRANJA, Arrival
from e1vse2.travel import (
    Sighting,
    append_snapshot,
    follow,
    percentile,
    read_sightings,
    suggested_margin,
    trips,
)

START = datetime(2026, 12, 17, 8, 0, tzinfo=timezone.utc)
POLL = timedelta(seconds=30)


def recorded(trams, until=timedelta(minutes=40), gaps=()):
    """Snapshots of both panels every 30 s for trams given as (destination, leaves Empalme,
    reaches La Granja, what La Granja's panel believes the run takes)."""
    sightings = []
    t = START
    while t < START + until:
        if not any(a <= t - START < b for a, b in gaps):
            for destination, leaves, reaches, believed in trams:
                leaves, reaches = START + leaves, START + reaches
                if t - leaves < timedelta(minutes=20) and t <= leaves:
                    left = int((leaves - t).total_seconds() // 60)
                    sightings.append(Sighting(t, EMPALME, "4", destination, left))
                if leaves - timedelta(minutes=20) < t <= reaches:
                    if t < leaves:
                        shown = int((leaves + believed - t).total_seconds() // 60)
                    else:
                        shown = max(0, int((reaches - t).total_seconds() // 60))
                    sightings.append(Sighting(t, LA_GRANJA, "4", destination, shown))
        t += POLL
    return sightings


MIN = timedelta(minutes=1)


def test_measures_the_real_run_not_the_panel_estimate():
    sightings = recorded([("Mas del Rosari", 10 * MIN, 13 * MIN, 1.5 * MIN)])
    [trip] = trips(follow(sightings))
    assert trip.travel_minutes == pytest.approx(3, abs=0.5)
    assert trip.leads
    assert percentile(trip.leads, 0.5) == pytest.approx(1.5, abs=1)


def test_two_trams_of_the_same_destination_stay_apart():
    sightings = recorded(
        [
            ("Fira València", 10 * MIN, 13 * MIN, 1.5 * MIN),
            ("Fira València", 30 * MIN, 34 * MIN, 1.5 * MIN),
        ]
    )
    measured = sorted(round(t.travel_minutes) for t in trips(follow(sightings)))
    assert measured == [3, 4]


def test_lloma_llarga_is_not_measured_because_empalme_never_shows_it():
    sightings = [s for s in recorded([("Ll. Llarga - Terramelar", 10 * MIN, 13 * MIN, MIN)])]
    assert trips(follow(sightings)) == []


def test_a_tram_lost_while_the_recorder_was_off_is_not_a_trip():
    sightings = recorded(
        [("Mas del Rosari", 10 * MIN, 13 * MIN, 1.5 * MIN)], gaps=[(7 * MIN, 15 * MIN)]
    )
    assert trips(follow(sightings)) == []


def test_snapshots_survive_the_round_trip_through_csv(tmp_path):
    path = tmp_path / "2026-12-17.csv"
    arrivals = [
        Arrival("4", "Fira València", "5 min"),
        Arrival("4", "Dr. Lluch", "--"),
    ]
    assert append_snapshot(path, START, LA_GRANJA, arrivals) == 2
    append_snapshot(path, START + POLL, LA_GRANJA, arrivals[:1])
    read = read_sightings([path])
    assert [(s.at, s.destination, s.minutes) for s in read] == [
        (START, "Fira València", 5),
        (START + POLL, "Fira València", 5),
    ]


def test_percentile_is_nearest_rank():
    values = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    assert percentile(values, 0.5) == 5
    assert percentile(values, 0.9) == 9
    assert percentile(values, 1.0) == 10
    with pytest.raises(ValueError):
        percentile([], 0.5)


@pytest.mark.parametrize(
    ("lead", "walk", "margin"),
    [
        (2.0, 1.0, 2),  # must show 3 or more: keep anything above 2
        (2.3, 1.0, 3),  # must show 3.3, so 4 or more: keep anything above 3
        (0.0, 0.0, 0),
    ],
)
def test_suggested_margin(lead, walk, margin):
    assert suggested_margin([lead], walk) == margin
