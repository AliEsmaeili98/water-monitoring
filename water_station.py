import json
from datetime import datetime, timedelta, timezone

START = datetime(2026, 12, 1, 9, 0, tzinfo=timezone.utc)


def make_reading(minute):
    observed_at = START + timedelta(minutes=minute)

    variation = (0, 1, -1)[minute % 3]
    pressure_kpa = 350 + 2 * variation
    flow_lps = 12.0 + 0.1 * variation
    temperature_c = 19.5 + 0.1 * variation

    if minute in (4, 5):
        flow_lps = 0.0
        pressure_kpa = 220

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
        print(json.dumps(reading, allow_nan=False))
