"""Lesson 1. Replay 12 minutes of simulated pump station readings."""

import json
from datetime import datetime, timedelta, timezone

START = datetime(2026, 12, 1, 9, 0, tzinfo=timezone.utc)


def make_reading(minute):
    """Return one station snapshot for a minute offset from START."""
    observed_at = START + timedelta(minutes=minute)

    # Repeat a small pattern so every run gives us the same test data.
    variation = (0, 1, -1)[minute % 3]
    pressure_kpa = 350 + 2 * variation
    flow_lps = 12.0 + 0.1 * variation
    temperature_c = 19.5 + 0.1 * variation

    # A planned stop gives a valid measurement of zero flow.
    if minute in (4, 5):
        flow_lps = 0.0
        pressure_kpa = 220

    # At 09:09 the station reports, but the flow sensor gives no value.
    if minute == 9:
        flow_lps = None

    return {
        "station_id": "PS-01",
        "observed_at": observed_at.isoformat(),
        "pressure_kpa": pressure_kpa,
        "flow_lps": flow_lps,
        "temperature_c": temperature_c,
    }


if __name__ == "__main__":
    for minute in range(12):
        reading = make_reading(minute)
        # One JSON object per line. Later we can publish each object to MQTT.
        print(json.dumps(reading, allow_nan=False))
