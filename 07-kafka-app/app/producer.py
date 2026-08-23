"""Produces a pretend coffee order to the 'orders' topic every second."""

import json
import os
import random
import time
from datetime import datetime, timezone

from kafka import KafkaProducer
from kafka.errors import NoBrokersAvailable

# From a container the broker is kafka:19092 — NEVER localhost (lesson 6!)
BOOTSTRAP = os.environ.get("KAFKA_BOOTSTRAP", "kafka:19092")
TOPIC = os.environ.get("KAFKA_TOPIC", "orders")
ORDER_EVERY_SECONDS = float(os.environ.get("ORDER_EVERY_SECONDS", "1"))

ITEMS = ["espresso", "latte", "cappuccino", "flat-white", "hot-chocolate"]


def connect() -> KafkaProducer:
    """Keep trying until the broker is ready — containers must expect that."""
    while True:
        try:
            return KafkaProducer(
                bootstrap_servers=BOOTSTRAP,
                # Kafka stores raw bytes; converting our data is OUR job.
                key_serializer=lambda key: key.encode("utf-8"),
                value_serializer=lambda value: json.dumps(value).encode("utf-8"),
            )
        except NoBrokersAvailable:
            print(f"Kafka not reachable at {BOOTSTRAP}, retrying in 2s...")
            time.sleep(2)


def main() -> None:
    producer = connect()
    print(f"Connected. Sending an order to '{TOPIC}' every {ORDER_EVERY_SECONDS}s.")
    order_number = 0
    while True:
        order_number += 1
        item = random.choice(ITEMS)
        order = {
            "order_number": order_number,
            "item": item,
            "quantity": random.randint(1, 3),
            "placed_at": datetime.now(timezone.utc).isoformat(),
        }
        # The key (the item) decides the partition: same key -> same partition,
        # so all orders for one item stay in order.
        producer.send(TOPIC, key=item, value=order)
        producer.flush()
        print(f"Sent #{order_number}: {order['quantity']} x {item}")
        time.sleep(ORDER_EVERY_SECONDS)


if __name__ == "__main__":
    main()
