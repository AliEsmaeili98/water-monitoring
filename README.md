# Water station monitoring

How can every scheduled message arrive while a pump station's flow data is only 91.67% complete? This Python project simulates a planned shutdown and a missing sensor value, then shows how each affects the average flow an operator sees.

The simulator replays 12 one-minute snapshots from a fictional station, `PS-01`. Each JSON message contains a UTC timestamp, pressure in kilopascals, flow in litres per second and temperature in degrees Celsius. Every run produces the same readings so you can reproduce the analysis.

## Run the demo

Use Python 3 from the project directory. The demo uses only the standard library.

Print the 12 messages, one JSON object per line.

```bash
python3 water_station.py
```

Calculate the summary from the same readings.

```bash
python3 - <<'PY'
from pprint import pprint
from analyse import analyse_readings
from water_station import make_reading

readings = [make_reading(minute) for minute in range(12)]
pprint(analyse_readings(readings, expected_readings=12))
PY
```

## Interpret the results

At 09:04 and 09:05 UTC, the simulated pump stops and the meter records 0.0 L/s. At 09:09, the station still sends pressure and temperature but reports `null` for flow.

| Metric | Result | Calculation |
| --- | ---: | --- |
| Messages received | 12 | One per scheduled minute |
| Valid flow readings | 11 | Includes both zero readings |
| Average recorded flow | 9.82 L/s | Mean of all 11 valid readings |
| Average operating flow | 12.00 L/s | Mean of the 9 nonzero readings |
| Flow data completeness | 91.67% | 11 valid readings out of 12 expected |

All 12 messages arrived, yet one measurement is missing. Replacing that missing value with zero would reduce the recorded average to 9.00 L/s and imply a third stopped minute without evidence.

## Run the tests

```bash
python3 -m unittest -v
```

The tests cover normal operation, pump stops, missing values, message loss, invalid inputs and floating-point comparisons.

## Assumptions and next steps

The analysis assumes one station and at most one message per scheduled minute. It uses nonzero flow as a proxy for pump operation. An independent pump status signal would let us distinguish a planned stop from a running pump with no flow.

The next milestone is to send readings through an MQTT broker and check timestamps for missing or duplicate messages. Later stages will add SQL Server storage, analysis in pandas and a Power BI dashboard.
