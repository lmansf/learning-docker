# Lesson 1 — Your first containers

**Time: ~45 minutes · Prerequisite: [Lesson 0](../00-install-docker-on-windows/README.md), Docker Desktop running**

In this lesson you will:

- Get a working mental model of **images vs containers**
- Step *inside* a Linux container interactively
- Run a real web server and reach it from your browser (**port mapping**)
- Learn the everyday commands: `ps`, `logs`, `exec`, `stop`, `rm`

All commands go into a regular PowerShell window.

## The mental model

Two words you must keep apart:

- An **image** is a frozen template: a snapshot of a filesystem plus a startup
  command. Think *blueprint*, or *installer that never needs installing*. Images are
  what you download from Docker Hub. `hello-world`, `nginx`, `postgres`, and
  `apache/kafka` are all images.
- A **container** is a *running instance* of an image. From one image you can start
  ten containers, the way one blueprint can build ten identical houses. Each container
  gets its own private filesystem (a scratch copy of the image), its own network
  address, and its own lifecycle.

One more thing that surprises people: **a container only lives as long as its main
process.** `hello-world` printed a message and exited — so its container stopped
immediately. A web server runs forever — so its container keeps running.

## Step inside a container

Let's run Ubuntu Linux — interactively:

```powershell
docker run -it ubuntu bash
```

- `-it` = interactive + terminal, i.e. "connect my keyboard to it"
- `ubuntu` = the image
- `bash` = the program to run inside (a Linux shell)

Your prompt changes to something like `root@f4a1b2c3d4e5:/#`. **You are now typing
inside the container.** Try a few Linux commands:

```bash
ls /
cat /etc/os-release
echo "I was here" > /note.txt
cat /note.txt
```

Now leave:

```bash
exit
```

You're back in PowerShell, and the container has stopped (its main process — bash —
ended). Run a **fresh** one and look for your file:

```bash
docker run -it ubuntu bash
cat /note.txt     # -> No such file or directory
exit
```

**The file is gone.** Not because it was deleted — because this is a *different
container*, started fresh from the clean image. This is the most important lesson in
Docker:

> [!IMPORTANT]
> Every `docker run` creates a **brand-new container** from the image. Changes made
> inside a container stay in *that* container and die with it. In Lesson 3 you'll
> learn how to store data that survives (volumes).

Your first container still exists, by the way — stopped, not erased:

```powershell
docker ps -a
```

`docker ps` lists *running* containers; `-a` includes stopped ones. You'll see both
ubuntu containers with auto-generated names like `nostalgic_hopper`. You could
restart one with `docker start -ai <name>` — your `note.txt` would still be in that
specific container. But mostly, stopped one-off containers are just litter. Delete them:

```powershell
docker container prune
```

(Answer `y`. It removes all *stopped* containers, never running ones.)

## Run a real web server

Now something useful — the nginx web server, running in the background:

```powershell
docker run -d --name web -p 8080:80 nginx
```

New flags:

- `-d` = **detached**: run in the background and give my terminal back
- `--name web` = name it `web` so we don't have to use generated names or IDs
- `-p 8080:80` = **port mapping**, explained below

Open your browser at **<http://localhost:8080>** — you should see
**"Welcome to nginx!"**. There is a Linux web server running on your Windows machine,
and you didn't install anything.

### Port mapping: `-p 8080:80`

A container's network is private. The nginx *inside* listens on its port 80, but
your browser lives *outside*. `-p HOST:CONTAINER` pokes a hole:

```text
Your browser ──► localhost:8080 ──► (Docker forwards) ──► container port 80 ──► nginx
```

- The **left** number is on *your Windows machine* — pick anything free.
- The **right** number is *inside the container* — decided by the app (nginx uses 80).

If port 8080 is busy on your machine, use `-p 9000:80` and browse to `localhost:9000`.
This left/right distinction will matter a lot with Kafka later, so file it away.

### Watch it work

```powershell
docker ps
```

Shows the running container, its status and its ports (`0.0.0.0:8080->80/tcp`). Now
watch its logs live:

```powershell
docker logs -f web
```

`-f` = follow. Refresh the browser page a few times — each refresh prints an access
log line. `Ctrl+C` stops *watching* (the container keeps running — `docker ps` to
reassure yourself).

### Go inside a *running* container

`docker exec` runs an extra command inside a container that's already running:

```powershell
docker exec -it web bash
```

Look at the page nginx is serving, then leave:

```bash
cat /usr/share/nginx/html/index.html
exit
```

`exec` is your everyday "SSH into the box" equivalent — you'll use it constantly with
Kafka to run its command-line tools.

## Stopping, starting, deleting

```powershell
docker stop web      # graceful stop (container still exists)
docker ps            # gone from the running list...
docker ps -a         # ...but still here, status "Exited"
docker start web     # bring it back (page works again)
docker rm -f web     # -f = stop AND delete in one go
```

And the images you've collected so far:

```powershell
docker images
```

Images stay cached on disk so the next `docker run` is instant. Remove one with
`docker rmi <name>` if you want the space back (only works when no container uses it).

## Command summary

| Command | What it does |
|---|---|
| `docker run IMAGE` | create + start a new container |
| `docker run -d -p H:C --name N IMAGE` | ...in background, with a port and a name |
| `docker ps` / `docker ps -a` | list running / all containers |
| `docker logs -f NAME` | stream a container's output |
| `docker exec -it NAME bash` | open a shell inside a running container |
| `docker stop NAME` / `docker start NAME` | stop / restart it |
| `docker rm -f NAME` | delete it (force = even if running) |
| `docker images` / `docker rmi IMAGE` | list / delete downloaded images |
| `docker container prune` | delete all stopped containers |

## Try it yourself

1. Run a second web server from the `httpd` image (Apache) on host port **8081**,
   named `web2`. Check both `localhost:8080` (start `web` again if you deleted it)
   and `localhost:8081` work at the same time. Two servers, zero installs, no
   conflicts — that's the isolation.
2. Run `docker run -d -p 8082:80 --name whoami traefik/whoami`, then open
   `localhost:8082`. It's a tiny server that describes its own container — note the
   `Hostname` line, then compare with `docker ps`: it's the container's ID.
3. Deliberately cause a port conflict: try to run another container with
   `-p 8080:80` while `web` is using 8080. Read the error message — you'll meet it
   again someday, so make it a friend.

## Clean up

```powershell
docker rm -f web web2 whoami
docker container prune
```

## What you learned

- Images are templates; containers are disposable running instances of them.
- Containers are ephemeral — files inside die with the container.
- `-p host:container` publishes a container's port to your machine.
- `ps`, `logs`, `exec`, `stop`, `rm` are your daily drivers.

[← Lesson 0](../00-install-docker-on-windows/README.md) · [Next: Lesson 2 — Build your own image →](../02-build-your-own-image/README.md)
