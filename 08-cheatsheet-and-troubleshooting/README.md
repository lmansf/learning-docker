# Lesson 8 — Cheatsheet & troubleshooting

Not a lesson — a reference. Bookmark it.

## Docker: containers

```powershell
docker run -d --name NAME -p HOST:CONTAINER -e KEY=value -v vol:/path IMAGE:TAG
docker ps                # running containers
docker ps -a             # + stopped ones
docker logs -f NAME      # stream output (Ctrl+C = stop watching, not the container)
docker exec -it NAME bash   # shell inside a running container
docker stop NAME         # graceful stop
docker start NAME        # start again
docker rm -f NAME        # delete (force = even while running)
docker container prune   # delete all stopped containers
```

## Docker: images, volumes, networks

```powershell
docker build -t name:tag .        # build image from Dockerfile in this folder
docker images                     # list images
docker rmi IMAGE                  # delete an image
docker volume ls / inspect / rm   # manage volumes
docker network ls / create / rm   # manage networks
docker system df                  # what's eating my disk?
docker system prune               # delete stopped containers, unused networks, dangling images
docker system prune -a --volumes  # ⚠ nuclear: also unused images and volumes
```

## Docker Compose (run inside the folder with `compose.yaml`)

```powershell
docker compose up            # start in foreground (great for first runs)
docker compose up -d         # start in background
docker compose up -d --build # rebuild changed images first — after code edits
docker compose up -d --scale SERVICE=3
docker compose ps            # status of this project's services
docker compose logs -f [SERVICE...]
docker compose exec SERVICE CMD    # run a command in a running service
docker compose restart [SERVICE]
docker compose stop / start
docker compose down          # stop + delete containers & network (volumes survive)
docker compose down -v       # ⚠ also delete volumes = all data
docker compose config        # validate & print the resolved YAML
```

## Kafka CLI (tools live inside the broker container)

With the Lesson 6/7 stacks running, prefix each with
`docker compose exec kafka` (or `docker exec -it kafka` for a plain container):

```powershell
# topics
/opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --list
/opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --create --topic T --partitions 3
/opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --describe --topic T
/opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --delete --topic T

# produce / consume interactively
/opt/kafka/bin/kafka-console-producer.sh --bootstrap-server localhost:9092 --topic T
/opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic T --from-beginning

# consumer groups
/opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 --list
/opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 --describe --group G
/opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 --group G --topic T --reset-offsets --to-earliest --execute
```

**Kafka addresses (the golden rule):**

| Where is the client? | Address to use |
|---|---|
| Inside a container on the compose network | `kafka:19092` |
| A program on your Windows machine | `localhost:9092` |
| CLI tools exec'd *inside* the broker container | `localhost:9092` |

Kafka UI: **<http://localhost:8080>** while a Lesson 6/7 stack is up.

## Troubleshooting

### Docker itself

| Symptom | Cause → fix |
|---|---|
| `error during connect: ... cannot find the file specified` / `Is the docker daemon running?` | Docker Desktop isn't running → start it, wait for the whale. |
| `port is already allocated` / `bind: ... in use` | Something owns that host port → change the **left** side of `-p`/`ports:`, or find the owner: `netstat -ano \| findstr :8080`, then `Get-Process -Id <PID>`. Often it's a leftover container: `docker ps`. |
| `The container name "/kafka" is already in use` | Old container with that name exists → `docker rm -f kafka`. |
| Code changes don't show up | Compose reused the old image → `docker compose up -d --build`. |
| `no space left on device` or a bloated `C:` drive | `docker system df`, then `docker system prune` (see above). Docker Desktop → Troubleshoot also has a "Clean / Purge data" button. |
| PC feels slow, `Vmmem` eats RAM | WSL2 grabs memory. Cap it: create `%UserProfile%\.wslconfig` containing `[wsl2]` and `memory=6GB` on the next line, then run `wsl --shutdown` and restart Docker Desktop. |
| `warning: ... 'version' is obsolete` in compose | Old tutorials start files with `version: "3"` — modern Compose doesn't need it. Delete the line. |
| Weird `\r` / `$'\r': command not found` errors in containers | Windows CRLF line endings inside a Linux container — mostly affects `.sh` files. This repo's `.gitattributes` prevents it; in your own repos, save such files with LF. |
| YAML errors | `docker compose config` and read the line number. See the [YAML primer](../04-docker-compose-and-yaml/yaml-primer.md). |

### Kafka-specific

| Symptom | Cause → fix |
|---|---|
| App in a container: `NoBrokersAvailable` / `Connection refused` to `localhost:9092` | It's using the host address from inside a container → use `kafka:19092`. |
| App on Windows: can't resolve `kafka:19092` (`getaddrinfo failed` / `UnknownHostException`) | Host programs can't see container names → use `localhost:9092`. |
| Client connects, then times out / `Connection to node -1 could not be established` | Broker not ready yet (wait / healthcheck), **or** the advertised listener points somewhere the client can't reach — re-read Lesson 6's listeners section. |
| Broker exits immediately after `up` | `docker compose logs kafka`. Typos in `KAFKA_*` vars are the usual suspect — compare against the lesson's `compose.yaml`. If you changed listener config with an old volume around, `docker compose down -v` and start fresh. |
| Consumer gets nothing | Is the producer running (`docker compose logs producer`)? Same topic name on both ends? For old messages, `--from-beginning` / `auto_offset_reset="earliest"` — and remember a group that has offsets ignores that setting (reset offsets to replay). |
| Everything is broken and you're done debugging | `docker compose down -v && docker compose up -d --build` — the fresh start is a legitimate tool. This is *why* we containerize. |

## Where to go next

- **Multi-broker cluster** — copy the Lesson 6 `kafka` service into `kafka-2` and
  `kafka-3` (new node ids, listener ports, and all three in the quorum voters),
  replication factor 3, and watch a topic survive a broker kill.
- **Schemas** — real teams don't ship raw JSON: look up *Schema Registry* and *Avro*.
- **Kafka Connect** — ready-made connectors that pump data between Kafka and
  databases/files/APIs (pairs beautifully with a Postgres container).
- **Your own language, from Windows** — point any Kafka client at `localhost:9092`
  and build against the Lesson 6 stack; the listeners are already set up for you.
- **Reading** — [kafka.apache.org/documentation](https://kafka.apache.org/documentation/)
  (start with *Getting Started*), [Compose docs](https://docs.docker.com/compose/),
  and the free e-book *Kafka: The Definitive Guide* (Confluent's site).

[← Lesson 7](../07-kafka-app/README.md) · [Back to the start](../README.md)
