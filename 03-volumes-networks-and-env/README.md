# Lesson 3 — Volumes, networks, and environment variables

**Time: ~45–60 minutes · Prerequisite: [Lesson 2](../02-build-your-own-image/README.md)**

Containers are isolated boxes. This lesson is about the three doors in the box —
exactly the three things every real deployment (including your future Kafka stack)
is made of:

- **Volumes** — data that survives after the container dies
- **Environment variables** — configuration you pass in at startup
- **Networks** — containers talking to *each other*

As a finale, you'll run a real PostgreSQL database with all three — without
installing a database.

## Volumes: data that outlives containers

In Lesson 1 you saw that files inside a container die with it. A **volume** is a
piece of storage managed by Docker that exists *independently of any container* —
you plug it into containers with `-v volumename:/path`.

Try it. Start a container with a volume called `notes` mounted at `/notes`:

```powershell
docker run -it --name keeper -v notes:/notes ubuntu bash
```

Inside, write something into the volume, then leave and *delete the container*:

```bash
echo "docker will remember this" > /notes/todo.txt
exit
```

```powershell
docker rm keeper
```

The container is gone forever. Now start a **completely new** container, attaching
the same volume:

```powershell
docker run -it --rm -v notes:/notes ubuntu cat /notes/todo.txt
```

Output: `docker will remember this` — the data survived. (The `--rm` flag means
"auto-delete this container when it exits" — handy for one-off commands.)

Volumes have their own commands:

```powershell
docker volume ls
docker volume inspect notes
docker volume rm notes      # only when no container uses it — data gone for real
```

> [!IMPORTANT]
> The rule of thumb: **containers are disposable, volumes are precious.** Databases,
> Kafka message logs, uploaded files — anything that must survive goes in a volume.
> The app in the container can then be deleted, upgraded, or recreated freely.

## Bind mounts: sharing a Windows folder with a container

A volume is Docker-managed storage. A **bind mount** instead maps a *folder of
yours* into the container — great for feeding files in during development.

In PowerShell, `cd` into this lesson's folder (`03-volumes-networks-and-env`), which
contains a `site/` folder with an `index.html`, and run:

```powershell
docker run -d --name liveweb -p 8080:80 -v "${PWD}\site:/usr/share/nginx/html:ro" nginx
```

- `${PWD}` is PowerShell for "the folder I'm standing in" (bind mounts need full paths)
- `:ro` = read-only: the container may read your files but not change them

Open **<http://localhost:8080>** — nginx is serving the page from your Windows disk.
Now open `site\index.html` in any editor (Notepad works), change the headline, save,
and refresh the browser. **Instant.** No rebuild, no restart — the container sees
your folder directly.

| | Named volume (`notes:/notes`) | Bind mount (`${PWD}\site:/...`) |
|---|---|---|
| Who owns the files | Docker | You (a normal Windows folder) |
| Best for | Databases, app state, Kafka data | Source code & config during development |
| Survives container deletion | Yes | Yes (it's just your folder) |

## Environment variables: configuration at startup

Images are frozen, but almost every image accepts **environment variables** to
configure each container at startup — passwords, ports, feature flags. That's the
`-e NAME=value` flag:

```powershell
docker run --rm -e GREETING=hello -e MOOD=curious ubuntu printenv GREETING MOOD
```

The container printed the values you injected. Trivial here — but this is *the*
configuration mechanism for real images: you tell Postgres its password, and later
you'll configure the entire Kafka broker, purely through `-e` variables. Which
variables an image understands is listed on its Docker Hub page — that page is
always your first stop with a new image.

## Finale part 1: a real database in one command

You said you don't have any databases set up. Let's fix that in one line — volume
and env vars included:

```powershell
docker run -d --name pg -e POSTGRES_PASSWORD=secret123 -v pgdata:/var/lib/postgresql/data -p 5432:5432 postgres:16
```

Reading it left to right, you can now decode everything: detached, named `pg`, a
required env var (the image *refuses to start* without a password — check
`docker logs pg` if curious), a volume for the database files mounted where Postgres
keeps its data, a published port, a pinned version.

Talk to it using `psql`, the Postgres command-line client — which you also don't
have to install, because it's inside the container (`exec` from Lesson 1):

```powershell
docker exec -it pg psql -U postgres
```

At the `postgres=#` prompt, do some actual SQL:

```sql
CREATE TABLE pets (name TEXT, species TEXT);
INSERT INTO pets VALUES ('Bella', 'dog'), ('Mochi', 'cat');
SELECT * FROM pets;
\q
```

Now the punchline. Destroy the database server... and resurrect it:

```powershell
docker rm -f pg
docker run -d --name pg -e POSTGRES_PASSWORD=secret123 -v pgdata:/var/lib/postgresql/data -p 5432:5432 postgres:16
docker exec -it pg psql -U postgres -c "SELECT * FROM pets;"
```

Bella and Mochi are still there. Container disposable, volume precious. This
container/volume split is exactly how your Kafka broker will keep its messages.

## Networks: containers talking to each other

Your browser reached containers via `localhost` + published ports. But how does one
container talk to *another* — an app to its database, Kafka UI to Kafka? Through a
**Docker network**:

```powershell
docker network create demo-net
docker run -d --name web --network demo-net nginx
docker run --rm --network demo-net curlimages/curl -s http://web
```

The second command starts nginx **with no `-p` at all**. The third runs `curl` (a
command-line web client) in another container on the same network, fetching
`http://web` — and prints the familiar "Welcome to nginx!" HTML.

Two things just happened, and both are foundational:

1. **Name = address.** On a shared Docker network, every container is reachable by
   its name (Docker runs a tiny internal DNS). `web` resolves to the nginx container.
2. **No published port needed.** Publishing (`-p`) is only for reaching containers
   *from Windows*. Container-to-container traffic flows over the Docker network
   directly.

> [!WARNING]
> The flip side, and the #1 confusion in all of container-land: **inside a container,
> `localhost` means the container itself** — not your PC, not the other containers.
> If a container wants the `web` container, it must use `http://web`, never
> `http://localhost`. Remember this warning when we configure Kafka's listeners in
> Lesson 6 — it's the whole reason that configuration exists.

## Try it yourself

1. Start a second Postgres (`pg2`) with a *different* volume name and host port
   (`-v pgdata2:... -p 5433:5432`). Confirm it has no `pets` table — separate
   volume, separate universe.
2. Attach the running `pg` to the demo network (`docker network connect demo-net pg`),
   then from a throwaway container ping it by name:
   `docker run --rm --network demo-net postgres:16 pg_isready -h pg`.
3. Look at `docker network ls`. Every container so far without `--network` landed on
   the default network called `bridge` — on that one, name-based DNS doesn't work
   (try exercise 2's command with `--network bridge`); user-created networks are the
   good ones.

## Clean up

```powershell
docker rm -f liveweb pg pg2 web
docker network rm demo-net
docker volume rm notes pgdata pgdata2
```

## What you learned

- **Volumes** hold precious data; containers stay disposable. Bind mounts share your
  own folders for development.
- **`-e` environment variables** configure a container at startup; every image
  documents its variables on Docker Hub.
- Containers on a shared **network** reach each other by container name; `-p` is
  only for you on the outside; `localhost` inside a container is the container itself.

You now know every ingredient. Next: stop typing heroic one-line commands and start
*writing them down* — in YAML.

[← Lesson 2](../02-build-your-own-image/README.md) · [Next: Lesson 4 — Docker Compose and YAML →](../04-docker-compose-and-yaml/README.md)
