"""A barista: consumes coffee orders from the 'orders' topic and 'makes' them."""

import json
import os
import time

from kafka import KafkaConsumer
from kafka.errors import NoBrokersAvailable

BOOTSTRAP = os.environ.get("KAFKA_BOOTSTRAP", "kafka:19092")
TOPIC = os.environ.get("KAFKA_TOPIC", "orders")
GROUP = os.environ.get("KAFKA_GROUP", "barista-crew")


def connect() -> KafkaConsumer:
    while True:
        try:
            return KafkaConsumer(
                TOPIC,
                bootstrap_servers=BOOTSTRAP,
                group_id=GROUP,             # baristas in one group SHARE the work
                auto_offset_reset="earliest",  # first start: begin at the tape's start
            )
        except NoBrokersAvailable:
            print(f"Kafka not reachable at {BOOTSTRAP}, retrying in 2s...")
            time.sleep(2)


def main() -> None:
    consumer = connect()
    print(f"Barista ready. Waiting for orders on '{TOPIC}' (group '{GROUP}')...")
    for message in consumer:  # blocks forever, yielding messages as they arrive
        try:
            order = json.loads(message.value)
        except json.JSONDecodeError:
            print(f"Skipping a message that isn't JSON: {message.value!r}")
            continue
        key = message.key.decode("utf-8", errors="replace") if message.key else "-"
        print(
            f"[partition {message.partition} | offset {message.offset} | key {key}] "
            f"Making {order['quantity']} x {order['item']} (order #{order['order_number']})"
        )


if __name__ == "__main__":
    main()
