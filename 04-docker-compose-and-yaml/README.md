# Lesson 4 — Docker Compose and YAML

**Time: ~60 minutes · Prerequisite: [Lesson 3](../03-volumes-networks-and-env/README.md)**

In Lesson 3 your Postgres command was already a mouthful — and it was *one*
container. Real setups are several containers plus volumes, networks, and env vars.
Nobody retypes that; you write it down **once**, in a file, and Docker Compose runs
it. In this lesson you will:

- Learn to read and write **YAML**, the file format Compose uses
- Describe a two-container app (web + Redis) in a `compose.yaml`
- Learn the Compose lifecycle: `up`, `ps`, `logs`, `down`

This is the biggest lever in the whole tutorial: your Kafka setup in Lessons 6–7 is
"just" a bigger compose file.

## First: YAML

Compose files are written in YAML. If you haven't written YAML before, read the
**[YAML primer](yaml-primer.md)** now — it's 10 minutes, and everything after this
line assumes it. (Short version: `key: value`, nesting by 2-space indentation, lists
with `- `, never tabs, quote your port mappings.)

## The app

In [`counter-app/`](counter-app/) there's a classic two-service app:

- **web** — a small Flask page (like Lesson 2's) that counts visits.
  Code in [`counter-app/web/app.py`](counter-app/web/app.py).
- **redis** — a ready-made in-memory datastore image that keeps the count. (Redis is
  a popular key-value store — think "a dictionary as a server".)

The web container needs to *find* Redis (network), the count should *survive
restarts* (volume), and the app reads the Redis address from an *env var* — all
three doors from Lesson 3, this time declared in a file.

## The Compose file, line by line

Open [`counter-app/compose.yaml`](counter-app/compose.yaml). The whole thing:

```yaml
name: counter-app

services:
  web:
    build: ./web
    ports:
      - "5000:5000"
    environment:
      REDIS_HOST: redis
    depends_on:
      - redis

  redis:
    image: redis:7.4
    command: redis-server --appendonly yes
    volumes:
      - redis-data:/data

volumes:
  redis-data:
```

Decode it with your Lesson 1–3 knowledge — every line is a flag you already know:

| YAML | The `docker run` flag it replaces |
|---|---|
| `name:` | the project name — used to prefix everything Compose creates |
| `services:` | "here come the containers" — each key under it is one service |
| `build: ./web` | `docker build` that folder and use the resulting image |
| `image: redis:7.4` | use a ready-made image (a service has either `build` or `image`) |
| `ports: - "5000:5000"` | `-p 5000:5000` |
| `environment:` | `-e REDIS_HOST=redis` |
| `command:` | the part after the image name — overrides the image's default `CMD` |
| `volumes: - redis-data:/data` | `-v redis-data:/data` |
| `depends_on:` | "start that one first" (start order only — more in Lesson 7) |
| top-level `volumes:` | declares named volumes so Compose manages them |

Two things you *don't* see:

- **No network section.** Compose automatically creates a private network for the
  project and puts every service on it — so `web` can reach `redis` by service name.
  That's why `REDIS_HOST: redis` works.
- **No container names, no long commands.** Declared once, versioned in git,
  identical on any machine. This file *is* the documentation of your setup.

## Run it

```powershell
cd path\to\learning-docker\04-docker-compose-and-yaml\counter-app
docker compose up
```

(The command is `docker compose` with a space. The file name `compose.yaml` is the
modern default; you'll also see `docker-compose.yml` in the wild — same thing.)

Watch what happens: Compose builds `web`, pulls `redis`, creates the network and
volume, starts both containers, and streams **both logs, color-coded, prefixed by
service name**. This foreground mode is great for first runs and debugging.

Open **<http://localhost:5000>** and refresh a few times — the counter climbs.

Now `Ctrl+C` (stops both containers) and start it the everyday way — detached:

```powershell
docker compose up -d
docker compose ps
```

`docker compose ps` is like `docker ps` scoped to this project. Logs work the same:

```powershell
docker compose logs -f web
```

(`Ctrl+C` to stop watching. Omit `web` for all services interleaved.)

## What did Compose actually create?

```powershell
docker network ls
docker volume ls
docker ps
```

You'll spot `counter-app_default` (the network), `counter-app_redis-data` (the
volume), and containers named `counter-app-web-1`, `counter-app-redis-1` — all
prefixed by the project name from `name:`. No magic: the same objects you made by
hand in Lesson 3, now declared instead of typed.

## The lifecycle: `down`, and what survives

Note your current visit count, then:

```powershell
docker compose down
```

`down` stops and **deletes** the containers and network. But refresh your memory of
Lesson 3: what's precious? Bring it back:

```powershell
docker compose up -d
```

Refresh the page — the counter **continues where it left off**. Containers died,
the volume survived. And when you truly want a factory reset:

```powershell
docker compose down -v
docker compose up -d
```

`-v` also deletes the project's volumes — the counter restarts at 1.

| Command | Containers | Network | Volumes |
|---|---|---|---|
| `docker compose stop` | stopped, kept | kept | kept |
| `docker compose down` | **deleted** | **deleted** | kept |
| `docker compose down -v` | **deleted** | **deleted** | **deleted** |

## Changing code

Edit `web/app.py` (change the `<h1>` text), then:

```powershell
docker compose up -d --build
```

`--build` rebuilds images for `build:` services before starting; the layer cache
from Lesson 2 keeps it fast. Without `--build`, Compose happily reuses the old image
— *"I changed the code but nothing happened"* is the classic symptom, and `--build`
is the cure.

## Try it yourself

1. Change the published port to `"5050:5000"` and `docker compose up -d`. Compose
   notices the difference and recreates only the `web` container. Which side of the
   colon did you change, and why not the other one?
2. Break the YAML on purpose (remove the space after `image:`, or mis-indent
   `ports:`), run `docker compose config`, and read the error. Fix it, run again,
   and skim what it prints when valid.
3. Add `restart: unless-stopped` to both services (same level as `image:`/`build:`)
   and re-`up`. Now kill the web container rudely — `docker kill counter-app-web-1`
   — and watch `docker compose ps`: it comes back by itself. That's supervision,
   declared in one line.
4. Add a brand-new service to the file, using an image you know:
   ```yaml
   pg:
     image: postgres:16
     environment:
       POSTGRES_PASSWORD: secret123
     volumes:
       - pgdata:/var/lib/postgresql/data
   ```
   (plus `pgdata:` under top-level `volumes:`), then `docker compose up -d`. You
   just extended a system by editing a text file — that's the workflow you'll use
   with Kafka.

## Clean up

```powershell
docker compose down -v
```

## What you learned

- YAML: mappings, lists, indentation, quoting — and `docker compose config` as your
  validator.
- A compose file declares services (each = a container + its flags), networks and
  volumes included, versionable in git.
- Lifecycle: `up -d`, `ps`, `logs -f`, `down` (add `-v` to wipe data), `--build`
  after code changes.
- Services find each other by name on the project's automatic network.

You now speak Docker *and* YAML. Time for the main event.

[← Lesson 3](../03-volumes-networks-and-env/README.md) · [Next: Lesson 5 — Meet Kafka →](../05-kafka-first-contact/README.md)
