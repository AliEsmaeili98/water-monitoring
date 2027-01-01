import json
import time
from collections import deque
from queue import Empty, SimpleQueue

import paho.mqtt.client as mqtt
from paho.mqtt.enums import CallbackAPIVersion

from water_station import make_reading

BROKER_HOST = "broker"
BROKER_PORT = 1883
READING_COUNT = 30
PUBLISH_INTERVAL = 1


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
        print(f"Connection failed: {reason_code}")
    else:
        print("Connected to broker")


def on_disconnect(client, userdata, flags, reason_code, properties):
    print(f"Disconnected: {reason_code}")


def on_publish(client, userdata, mid, reason_code, properties):
    userdata.put(mid)


def main():
    buffer = deque()
    acks = SimpleQueue()

    in_flight = None
    total_generated = 0
    total_acknowledged = 0

    client = mqtt.Client(
        callback_api_version=CallbackAPIVersion.VERSION2,
        userdata=acks,
    )

    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_publish = on_publish

    client.reconnect_delay_set(min_delay=1, max_delay=4)

    client.connect_async(BROKER_HOST, BROKER_PORT)
    client.loop_start()

    next_sample = time.monotonic()

    try:
        while total_generated < READING_COUNT or buffer:
            assert total_generated == total_acknowledged + len(buffer)
            if time.monotonic() >= next_sample and total_generated < READING_COUNT:
                reading = make_reading(total_generated)
                buffer.append(reading)
                total_generated += 1
                next_sample += PUBLISH_INTERVAL
                print(
                    f"[GENERATED] station={reading['station_id']} "
                    f"observed_at={reading['observed_at']} "
                    f"pending={len(buffer)}"
                )
            if buffer and in_flight is None and client.is_connected():
                oldest_reading = buffer[0]
                topic = f"water/{oldest_reading['station_id']}/telemetry"
                serialised_reading = json.dumps(oldest_reading)
                info = client.publish(
                    topic=topic,
                    payload=serialised_reading,
                    qos=1,
                )
                if info.rc not in (
                    mqtt.MQTT_ERR_SUCCESS,
                    mqtt.MQTT_ERR_NO_CONN,
                ):
                    raise RuntimeError(mqtt.error_string(info.rc))
                in_flight = info.mid
                print(f"[PUBLISH] MID={in_flight}")
            try:
                mid = acks.get(timeout=0.05)
            except Empty:
                continue

            if mid != in_flight:
                raise RuntimeError(
                    f"Unexpected PUBACK. Expected MID {in_flight}, received MID {mid}"
                )
            buffered = buffer.popleft()
            total_acknowledged += 1
            in_flight = None
            print(
                f"[ACK] MID={mid} "
                f"station={buffered['station_id']} "
                f"observed_at={buffered['observed_at']} "
                f"pending={len(buffer)}"
            )
    finally:
        client.disconnect()
        client.loop_stop()

        print(f"Generated: {total_generated}")
        print(f"Acknowledged: {total_acknowledged}")
        print(f"Remaining: {len(buffer)}")


if __name__ == "__main__":
    main()
