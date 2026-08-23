# Lesson 7 — Your first Kafka application

**Time: ~60–75 minutes · Prerequisite: [Lesson 6](../06-kafka-with-compose/README.md) (and its `docker compose down -v`)**

The finale. Instead of typing messages by hand, you'll run **programs** that produce
and consume — packaged into an image (Lesson 2), orchestrated by Compose (Lesson 4),
around the broker you now understand (Lessons 5–6). You will:

- Run a Python **producer** that emits a stream of coffee orders
- Run a **consumer** that processes them — then **scale it to a crew of three**
- Learn two real-world compose tricks: one image with two commands, and
  **healthchecks** with `depends_on`
- Watch it all live in the Kafka UI, and kill things to see the system recover

You still don't need Python on Windows. Everything runs in containers.

## The scenario

A coffee shop ☕:

```mermaid
flowchart LR
    p["producer container<br/>(the register)"] -- "1 order/sec" --> t["topic: orders<br/>3 partitions"]
    t --> c1["consumer containers<br/>(the baristas, group barista-crew)"]
    ui["kafka-ui"] -. watches .- t
```

The producer sends a JSON order every second. Consumers in the group `barista-crew`
"make" the coffee (print it). Because the topic has 3 partitions, up to 3 baristas
can share the work.

## The code

Two short scripts in [`app/`](app/) — read them, they're the point of the lesson:

**[`producer.py`](app/producer.py)** — the loop is just:

```python
producer.send(TOPIC, key=item, value=order)
```

Worth noticing:

- **Serialization.** Kafka stores bytes, not objects — the `value_serializer` turns
  each order dict into JSON bytes. Every Kafka client in every language has this
  concept.
- **The key.** We key each message by `item` — same key → same partition → all
  espresso orders stay in order relative to each other. Choosing a key is *the*
  Kafka design decision you'll meet in real projects.
- **The retry loop.** In a multi-container world, your app may start before the
  broker is ready. Well-behaved services retry instead of dying. (`kafka:19092` —
  Lesson 6's golden rule, container side.)

**[`consumer.py`](app/consumer.py)** — the mirror image:

```python
for message in consumer:
    order = json.loads(message.value)
    print(f"[partition {message.partition} | offset {message.offset} | ...] Making ...")
```

It joins the group `barista-crew`, starts from the earliest unread message, and
prints each order's partition/offset/key — turning the vocabulary from Lesson 5
into something you can *watch*.

## Two new compose tricks

Open [`compose.yaml`](compose.yaml). The `kafka` and `kafka-ui` services are Lesson
6's, plus one addition (`KAFKA_NUM_PARTITIONS: 3` — auto-created topics get 3
partitions). The new parts:

**One image, two services.** [`app/Dockerfile`](app/Dockerfile) copies *both*
scripts; each service picks its program:

```yaml
  producer:
    build: ./app
    command: python producer.py
  consumer:
    build: ./app
    command: python consumer.py
```

`command:` overrides the image's `CMD` (you saw a hint of this with Redis in Lesson
4). One build, any number of roles — a pattern you'll reuse constantly.

**Healthchecks — "started" is not "ready".** Kafka takes ~10 seconds to boot.
Plain `depends_on` only orders the *starting*, so apps would connect into the void.
The broker now carries a probe, and dependents wait for it to pass:

```yaml
    healthcheck:
      test: ["CMD", "/opt/kafka/bin/kafka-broker-api-versions.sh", "--bootstrap-server", "localhost:19092"]
      interval: 10s
      ...
  producer:
    depends_on:
      kafka:
        condition: service_healthy
```

Belt *and* suspenders: the healthcheck delays startup, the retry loop in the code
survives everything else. That's how production systems are built.

## Run it

```powershell
cd path\to\learning-docker\07-kafka-app
docker compose up -d --build
docker compose ps
```

(`--build` because there's our own image to build. In `ps`, note kafka shows
`healthy`.) Now watch your system live:

```powershell
docker compose logs -f producer consumer
```

Orders flow: `Sent #12: 2 x latte` … `[partition 2 | offset 4 | key latte] Making 2 x latte`.
Leave it running and open the UI at **<http://localhost:8080>**:

- **Topics → orders → Messages**: the actual JSON, with key, partition, offset.
  Filter by partition and confirm each partition carries a consistent set of items
  (that's the key doing its job — also visible in the consumer's log lines).
- **Consumers → barista-crew**: one member owns all 3 partitions; total lag ≈ 0.

## Scale the crew

One barista, three partitions — room for teammates. This is the Kafka superpower,
and in Compose it's one flag:

```powershell
docker compose up -d --scale consumer=3
docker compose logs -f consumer
```

Three replicas of the consumer container join the same group. In the logs you'll
see the group **rebalance**, then each `consumer-N` making different orders — check
the partition numbers: each replica now owns exactly one. The producer changed
nothing; Kafka redistributed the work.

Refresh the UI's **Consumers → barista-crew**: three members, one partition each.

Now overshoot on purpose:

```powershell
docker compose up -d --scale consumer=4
```

UI again: the fourth barista owns **no partitions** — idle. **A topic's partition
count is its maximum parallelism.** That's why real topics are created with 12, 48,
or more partitions, and why Lesson 5 made you care about the number.

Back to a sensible crew: `docker compose up -d --scale consumer=2`.

## Break things (the best part)

**Restart the broker mid-stream:**

```powershell
docker compose restart kafka
```

Watch the producer/consumer logs: errors or a stall for ~15 seconds... then orders
flow again, no messages lost, no containers restarted. The clients reconnect on
their own — this resilience is a big reason Kafka is used between systems.

**Kill a barista** while `--scale consumer=2` is active:

```powershell
docker compose ps          # find a consumer name, e.g. kafka-app-consumer-2
docker stop kafka-app-consumer-2
```

Within moments, the survivor rebalances and takes over all 3 partitions — watch its
log start printing every item. Bring the stopped one back (`docker compose up -d
--scale consumer=2`) and the work splits again. You've just done a mini failover
drill.

## Try it yourself

1. Speed up the shop: set `ORDER_EVERY_SECONDS: "0.2"` in the producer's
   `environment:` and `docker compose up -d` (config change — no `--build` needed).
   Watch the group's lag in the UI wiggle as baristas keep up.
2. Add a menu item to `ITEMS` in `producer.py` and redeploy (`docker compose up -d
   --build`). Code change → build → rolling out: the real dev loop.
3. Replay history: stop the consumers (`docker compose stop consumer`), reset the
   group to the beginning, and start them again — they re-make every order ever:
   ```powershell
   docker compose exec kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 --group barista-crew --topic orders --reset-offsets --to-earliest --execute
   docker compose up -d
   ```
   Replayability — try doing *that* with a mailbox.
4. Write it down: without looking, sketch the compose file's five building blocks
   (broker, UI, producer, consumer, volume) and their connection addresses. If you
   can, you've internalized the architecture.

## Clean up

```powershell
docker compose down -v
```

## What you learned

- Producing and consuming from code: serialization, keys→partitions, retry loops,
  and consumer groups doing real work-sharing.
- One image can serve many roles via `command:`; healthchecks +
  `depends_on: condition: service_healthy` sequence multi-service startups.
- Scaling consumers is `--scale consumer=N`; partition count caps parallelism;
  groups rebalance around failures.

You run and manage Kafka in Docker now — the goal of the whole course. One last
stop: the cheatsheet you'll actually come back to.

[← Lesson 6](../06-kafka-with-compose/README.md) · [Next: Lesson 8 — Cheatsheet & troubleshooting →](../08-cheatsheet-and-troubleshooting/README.md)
