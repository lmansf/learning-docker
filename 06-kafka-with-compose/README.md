# Lesson 6 — Kafka with Compose, plus a management UI

**Time: ~45–60 minutes · Prerequisite: [Lesson 5](../05-kafka-first-contact/README.md), and `docker rm -f kafka` from its cleanup**

Lesson 5's Kafka was a quick `docker run`: no persistence, and — as you'll learn
here — unreachable from other containers. This lesson builds the real thing:

- A Kafka broker declared in **Compose**, with its messages in a **volume**
- **Kafka UI** — a web app for managing Kafka (topics, messages, consumer groups)
- The one genuinely tricky Kafka topic: **listeners** — where you finally cash in
  Lesson 3's warning about `localhost`

## The stack

Open [`compose.yaml`](compose.yaml). Skeleton view — you can already read all of it:

```yaml
name: kafka-lab

services:
  kafka:
    image: apache/kafka:4.0.0
    ports: ["9092:9092"]
    environment:
      # ~15 KAFKA_* variables, explained below
    volumes:
      - kafka-data:/var/lib/kafka/data

  kafka-ui:
    image: kafbat/kafka-ui:latest
    ports: ["8080:8080"]
    environment:
      KAFKA_CLUSTERS_0_BOOTSTRAPSERVERS: kafka:19092
    depends_on:
      - kafka

volumes:
  kafka-data:
```

Two services on one auto-created network, a volume for the message logs, published
ports for you. The only new ingredient is that wall of `KAFKA_*` environment
variables. Remember Lesson 3: env vars are how images expose their configuration —
the Kafka image turns each `KAFKA_FOO_BAR` variable into the broker setting
`foo.bar`. Most of them are boring single-node settings (replication factor 1,
labeled "lab settings" in the file). The ones worth understanding deeply are the
**listeners**.

## Listeners: one broker, three doors

Here's the problem. Two different kinds of clients want to reach the broker:

- **Other containers** (Kafka UI now, your apps in Lesson 7) — for them the broker
  is `kafka:...` on the Compose network. `localhost` would be *themselves* (Lesson 3!).
- **Programs on your Windows machine** (a Python script in your IDE someday) — for
  them the broker is `localhost:9092` through the published port. `kafka` means
  nothing on Windows.

One address cannot serve both. And Kafka has a peculiarity that makes this
impossible to ignore: **a Kafka client first connects anywhere it can, and the
broker then tells it "here is the address to use from now on"** (that's the
**advertised** listener — think of it as the callback number the broker leaves).
If the broker advertises an address the client can't reach, the client connects
successfully... then immediately fails. Nearly every "Kafka in Docker is broken!"
post on the internet is this.

The fix: give the broker multiple doors, and advertise the right address at each
one.

```yaml
KAFKA_LISTENERS:            PLAINTEXT://:19092,PLAINTEXT_HOST://:9092,CONTROLLER://:9093
KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://kafka:19092,PLAINTEXT_HOST://localhost:9092
```

| Door (listener) | Port | Advertised as | Who uses it |
|---|---|---|---|
| `PLAINTEXT` | 19092 | `kafka:19092` | other **containers** (UI, your apps) |
| `PLAINTEXT_HOST` | 9092 | `localhost:9092` | programs on **your Windows machine** (published via `ports:`) |
| `CONTROLLER` | 9093 | — | the broker's own self-management (KRaft), not for clients |

```mermaid
flowchart LR
    subgraph win["Your Windows machine"]
        app["Your future host apps"]
        browser["Browser"]
        subgraph net["Compose network kafka-lab"]
            ui["kafka-ui container"]
            k["kafka broker"]
        end
    end
    app -- "localhost:9092" --> k
    browser -- "localhost:8080" --> ui
    ui -- "kafka:19092" --> k
```

The golden rule to memorize:

> [!IMPORTANT]
> **From a container: `kafka:19092`. From Windows: `localhost:9092`.**
> When a Kafka client can't connect, your first question is always: *which side of
> that line is it on, and which address did I give it?*

(`PLAINTEXT` just means "no encryption" — fine for a lab; real deployments add TLS.
The names are arbitrary labels — the `LISTENER_SECURITY_PROTOCOL_MAP` line declares
each one as unencrypted.)

## Bring it up

```powershell
cd path\to\learning-docker\06-kafka-with-compose
docker compose up -d
docker compose ps
```

First start takes a minute (two images to pull). Both services should be `Up` —
if not, `docker compose logs` is your friend, as always. Meanwhile, note what
`docker compose logs kafka` shows vs Lesson 5: same broker, but now its
configuration is *written down* instead of typed.

## Tour the UI

Open **<http://localhost:8080>** — this is [Kafbat UI](https://github.com/kafbat/kafka-ui),
an open-source web manager for Kafka (it connected to the broker via `kafka:19092`
— check its env line in the compose file: the internal door, working as designed).

Explore the left sidebar:

- **Brokers** — your one broker, id 1.
- **Topics** — create one here: **Add a Topic**, name `demo`, **3 partitions**, create.
- Open `demo` → **Messages** → **Produce Message**: value `hello from the UI`, send.
  The message list shows it, with its partition and offset 0.

Everything you did with `kafka-topics.sh` in Lesson 5, now with dashboards. Both
interfaces drive the same broker, and you'll use both: UIs for inspecting, CLI for
scripting.

## CLI meets UI

Prove they're the same world. Consume `demo` from the CLI — note `docker compose
exec` (the Compose flavor of `docker exec`, addressing the *service* name):

```powershell
docker compose exec kafka /opt/kafka/bin/kafka-console-consumer.sh --topic demo --from-beginning --bootstrap-server localhost:9092
```

Your UI-produced message appears. Keep it running, produce another message from the
UI → it pops up live in the terminal. Then check the UI's **Consumers** section:
your console consumer's group is right there, lag 0.

`Ctrl+C` the consumer when you're done marveling.

## The payoff of the volume

Your messages now survive anything:

```powershell
docker compose down
docker compose up -d
```

Containers destroyed and rebuilt — yet the UI still shows topic `demo` with your
messages, because the broker's data lives in the `kafka-data` volume. (`down -v`
is the factory reset, exactly like Lesson 4.)

## Try it yourself

1. In the UI, open topic `demo` → Settings, and find `retention.ms` (how long
   messages are kept — the receipt-tape cleanup from Lesson 5). What's the default
   in days?
2. From the CLI, describe the UI-created topic:
   `docker compose exec kafka /opt/kafka/bin/kafka-topics.sh --describe --topic demo --bootstrap-server localhost:9092`.
3. Produce messages **with keys** from the UI (it has a key field) using a few
   different keys, and use the message list's partition column to confirm same key
   → same partition.
4. Stop only the UI (`docker compose stop kafka-ui`). Kafka keeps running fine —
   the UI is a convenience, not a dependency. Start it back.
5. Read [`compose.yaml`](compose.yaml) top to bottom once more and check every
   line means something to you. That file is this whole tutorial in 50 lines.

## Clean up

Lesson 7 runs its own stack on the same ports, so take this one down:

```powershell
docker compose down -v
```

## What you learned

- A production-shaped Kafka setup is just a compose file: broker + UI + volume.
- Kafka brokers **advertise** the address clients should call back on; multiple
  listeners serve containers (`kafka:19092`) and your host (`localhost:9092`)
  their respectively reachable addresses.
- Kafka UI gives you eyes on topics, messages, and consumer groups; the CLI and UI
  are two views of the same broker.

Next: stop typing messages by hand — write programs that produce and consume.

[← Lesson 5](../05-kafka-first-contact/README.md) · [Next: Lesson 7 — Your first Kafka application →](../07-kafka-app/README.md)
