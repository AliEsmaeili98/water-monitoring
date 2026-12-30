import json
import time

from paho.mqtt import publish

from water_station import make_reading

for minute in range(12):
    reading = make_reading(minute)
    publish.single(
        topic=f"water/{reading['station_id']}/telemetry",
        payload=json.dumps(reading),
        qos=1,
        hostname="broker",
        port=1883,
    )
    print(f"Station ID: {reading['station_id']}, Observed at: {reading['observed_at']}")
    time.sleep(1)

print("Measurement published successfully")
