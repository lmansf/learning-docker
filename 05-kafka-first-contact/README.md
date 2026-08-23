# Lesson 5 — Meet Kafka

**Time: ~45–60 minutes · Prerequisite: [Lesson 4](../04-docker-compose-and-yaml/README.md)**

Everything so far was building up to this. In this lesson you will:

- Understand what Kafka *is* and the six words you need (topic, partition, offset,
  producer, consumer, consumer group)
- Run a Kafka broker in a single container
- Send and receive your first messages with Kafka's built-in command-line tools

## What is Kafka?

Kafka is a system for passing **streams of messages** between programs. One program
announces *"a thing happened"* (an order was placed, a sensor read 21.3°C, a user
clicked a button), and other programs react to it — immediately or hours later,
one of them or ten of them, without the sender knowing or caring who's listening.

The mental model that makes Kafka click: **it's not a mailbox, it's a receipt tape.**

- In a mailbox (a classic queue), a message is *taken out* to be read — then it's gone.
- Kafka instead **appends every message to the end of a log** — like a shop's
  receipt tape. Messages are *not deleted when read*. Readers just remember their
  own position on the tape, and each reader can be at a different position. New
  readers can start from the very beginning and replay history. (Old entries are
  eventually cleaned up by a retention policy — by default after 7 days.)

That one idea — *durable log, readers keep their own place* — explains almost every
Kafka behavior you'll meet.

### The six words

| Word | Meaning |
|---|---|
| **Broker** | The Kafka server itself — the thing we'll run in a container. |
| **Topic** | A named stream, like a folder for messages: `orders`, `clicks`, `sensor-readings`. |
| **Partition** | Topics are split into numbered partitions (the actual "tapes"). More partitions = more readers can work in parallel. Order is guaranteed *within* a partition. |
| **Offset** | A message's position number within its partition: 0, 1, 2, … A reader's progress is "my offset per partition". |
| **Producer** | Any program that writes (appends) messages to a topic. |
| **Consumer / consumer group** | Programs that read. Consumers in the same **group** share a topic's partitions between them (teamwork); separate groups each get *all* messages independently. |

```mermaid
flowchart LR
    prod["Producers"] --> t
    subgraph t["Topic: orders"]
        p0["Partition 0: ▮▮▮▮▮…"]
        p1["Partition 1: ▮▮▮…"]
        p2["Partition 2: ▮▮▮▮…"]
    end
    subgraph g["Consumer group: baristas"]
        c1["Consumer A"]
        c2["Consumer B"]
    end
    p0 --> c1
    p1 --> c1
    p2 --> c2
```

*(Consumers A and B are one team: the three partitions are divided between them.)*

### Why learn it with Docker?

Kafka is a Java server application with a reputation for fiddly setup. Installed
natively you'd be managing a JVM, config files, and Windows-vs-Linux quirks. In
Docker, the official image is one command — which is exactly why you learned
Lessons 0–4 first.

## Start a broker

```powershell
docker run -d --name kafka -p 9092:9092 apache/kafka:4.0.0
```

Every flag is an old friend by now. `apache/kafka` is the official image from the
Kafka project; 9092 is Kafka's conventional port, like 80 for the web. Give it a few
seconds, then confirm it's up:

```powershell
docker logs kafka
```

Near the end you should spot a line containing **`Kafka Server started`**. You are
running Kafka. (Years ago this sentence involved installing ZooKeeper and a day of
config. If a tutorial mentions ZooKeeper, it's outdated — modern Kafka manages
itself in what's called *KRaft* mode.)

## Create a topic

Kafka ships its admin tools inside the image at `/opt/kafka/bin/`, so we `docker
exec` them (Lesson 1 skills). Create a topic named `greetings`:

```powershell
docker exec -it kafka /opt/kafka/bin/kafka-topics.sh --create --topic greetings --bootstrap-server localhost:9092
```

About `--bootstrap-server localhost:9092`: every Kafka tool asks "which broker do I
talk to?". Since this command runs *inside* the kafka container, `localhost` here
means the container itself — which is exactly where the broker is. (Lesson 3's
warning, working in our favor for once.)

Inspect your topic:

```powershell
docker exec -it kafka /opt/kafka/bin/kafka-topics.sh --list --bootstrap-server localhost:9092
docker exec -it kafka /opt/kafka/bin/kafka-topics.sh --describe --topic greetings --bootstrap-server localhost:9092
```

The describe output says the topic has `PartitionCount: 1` and shows partition 0 —
one tape, hosted on broker 1.

## Produce and consume

Now the fun part. You'll want **two PowerShell windows side by side** (in Windows
Terminal: `Ctrl+Shift+T` for a new tab, or split with `Alt+Shift+=`).

**Terminal 1 — the producer.** This opens an interactive prompt; every line you
type becomes one message in the topic:

```powershell
docker exec -it kafka /opt/kafka/bin/kafka-console-producer.sh --topic greetings --bootstrap-server localhost:9092
```

Type a few messages, Enter after each:

```text
hello kafka
this is message two
docker + kafka = 🎉
```

Leave it open. **Terminal 2 — the consumer:**

```powershell
docker exec -it kafka /opt/kafka/bin/kafka-console-consumer.sh --topic greetings --from-beginning --bootstrap-server localhost:9092
```

All your messages appear — and now type more in Terminal 1: they show up in
Terminal 2 **live**. That's a producer and consumer connected through a topic.

`Ctrl+C` the consumer and run it again, still with `--from-beginning`: everything
replays. The receipt tape in action — *reading is not removing*. Run it a third
time *without* `--from-beginning`: silence, until you produce something new (by
default a fresh consumer starts at the tape's end, "now onwards").

## Consumer groups: fan-out vs teamwork

`Ctrl+C` the consumer. Now start it with a **group name**:

```powershell
docker exec -it kafka /opt/kafka/bin/kafka-console-consumer.sh --topic greetings --group readers --from-beginning --bootstrap-server localhost:9092
```

It prints the backlog. Produce a couple more messages — they arrive. Now `Ctrl+C`
and start it again, same command: **no replay this time**, only new messages.
Why? Because a *group* has memory: Kafka stored the group's offsets ("`readers` has
read up to #7"), and the restarted consumer resumed from there. `--from-beginning`
only applies when a group has no stored position yet. This is how real services
crash and resume without missing or re-reading messages.

Ask Kafka about the group's bookkeeping:

```powershell
docker exec -it kafka /opt/kafka/bin/kafka-consumer-groups.sh --describe --group readers --bootstrap-server localhost:9092
```

Read the columns: `CURRENT-OFFSET` (position the group has read to), `LOG-END-OFFSET`
(end of the tape), and `LAG` (how far behind = end minus current). **Lag** is *the*
health metric of Kafka consumers — lag 0 means fully caught up.

Two groups, though, are independent readers of the tape: while a `--group readers`
consumer is running in Terminal 2, start a third terminal with `--group auditors
--from-beginning` — both receive every new message you produce. Fan-out without the
producer doing anything.

## Try it yourself

1. Create a topic `numbers` with 3 partitions (`--create --topic numbers
   --partitions 3 ...`), then `--describe` it. Produce a few messages, and notice
   in a `--from-beginning` consumer that they may come back **out of order** —
   order is only guaranteed *within* one partition, and 3 tapes are being merged.
2. Produce messages **with keys** — add these flags to the console producer:
   `--property parse.key=true --property key.separator=:` and type lines like
   `alice:ordered coffee` / `bob:ordered tea` / `alice:paid`. Consume with
   `--property print.key=true --property print.partition=true` and observe: every
   message with the same key landed in the same partition (so per-key order *is*
   guaranteed). Keys become important in Lesson 7.
3. While a `readers` consumer is stopped, produce 3 messages, then re-run the
   `--describe --group readers` command and find the lag of 3. Start the consumer
   and watch the lag go back to 0.

## Clean up — required this time

The next lesson starts Kafka via Compose on the same port and name, so clear the way:

```powershell
docker rm -f kafka
```

(Messages and all — this container had no volume. Lesson 6 fixes that.)

## What you learned

- Kafka is a durable, replayable log: producers append to topics; consumers track
  their own offsets; nothing is deleted by being read.
- Topics split into partitions; order lives inside a partition; keys pin related
  messages to one partition.
- Consumer groups share work and remember their position; lag measures how far
  behind they are.
- One `docker run` gives you a broker; the CLI tools live in the container at
  `/opt/kafka/bin/`.

[← Lesson 4](../04-docker-compose-and-yaml/README.md) · [Next: Lesson 6 — Kafka with Compose and a management UI →](../06-kafka-with-compose/README.md)
