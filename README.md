# Learning Docker on Windows — from zero to running Kafka

A hands-on tutorial for complete Docker beginners on **Windows**. It starts at
"what even is a container?" and ends with you running and managing an **Apache
Kafka** setup in Docker: a broker, a web management UI, and your own producer and
consumer apps — defined in YAML files you understand line by line.

**No prior setup needed.** No databases, no servers, no Python or Java installs —
providing those is Docker's job, and that's the first thing you'll learn.

## The path

Each lesson is a folder with a `README.md` and any files it needs. They build on
each other, so go in order.

| Lesson | You learn | Time |
|---|---|---|
| [0 — Install Docker on Windows](00-install-docker-on-windows/README.md) | WSL 2, Docker Desktop, first `hello-world` | ~30–45 min |
| [1 — Your first containers](01-first-containers/README.md) | images vs containers, ports, logs, exec, lifecycle | ~45 min |
| [2 — Build your own image](02-build-your-own-image/README.md) | Dockerfiles, layers & caching, tags | ~45 min |
| [3 — Volumes, networks, env vars](03-volumes-networks-and-env/README.md) | persistent data, container-to-container networking, config — incl. a real Postgres in one command | ~45–60 min |
| [4 — Docker Compose and YAML](04-docker-compose-and-yaml/README.md) | **writing YAML**, describing multi-container apps, the compose lifecycle | ~60 min |
| [5 — Meet Kafka](05-kafka-first-contact/README.md) | topics, partitions, offsets, consumer groups; first broker + CLI messages | ~45–60 min |
| [6 — Kafka with Compose + a UI](06-kafka-with-compose/README.md) | a persistent broker and the Kafka UI, and the famous **listeners** explained | ~45–60 min |
| [7 — Your first Kafka application](07-kafka-app/README.md) | producer & consumer apps in containers, healthchecks, scaling consumers | ~60–75 min |
| [8 — Cheatsheet & troubleshooting](08-cheatsheet-and-troubleshooting/README.md) | the reference you'll keep coming back to | — |

Done in order, that's a comfortable weekend — or one lesson per evening for a week.

## How to follow along

1. **Get this repo onto your PC** — either `git clone <this repo's URL>` or GitHub's
   *Code → Download ZIP*. (Lessons 2, 3, 4, and 7 use files from it; lessons 0, 1,
   and 5 are read-along.)
2. **Read the lessons on GitHub or in an editor** (VS Code renders Markdown nicely
   with `Ctrl+Shift+V`).
3. **Type the commands into PowerShell** — a regular window, no admin needed after
   installation. Commands are written for PowerShell; they're on one line so you can
   paste them as-is.
4. **Docker Desktop must be running** (whale icon in the tray) for any `docker`
   command to work. If a command fails mysteriously, check that first.

## Conventions

- `powershell` blocks = type into PowerShell. `bash` blocks = you're inside a
  container at that moment. `yaml`/`python` blocks = file contents.
- Callouts mark the load-bearing ideas:
  > [!IMPORTANT]
  > like this — the sentences worth remembering after you close the tab.
- Every lesson ends with **Try it yourself** (do them — reading is not learning),
  **Clean up**, and **What you learned**.

## FAQ

**Do I need to know Linux?** No. You'll pick up the five shell commands you need
(`ls`, `cat`, `echo`, `exit`...) as you go.

**Do I need to know Python?** No. Two lessons use small Python programs as cargo —
you'll read them with full explanations, but writing Python isn't the subject, and
it never gets installed on your PC.

**Why is Kafka only in lessons 5–7?** Because after lessons 0–4, Kafka stops being
scary: it's "just" another container with interesting configuration. That's the
point of the course.

**Something broke.** Every lesson has expected outputs, and
[Lesson 8](08-cheatsheet-and-troubleshooting/README.md) is a symptom-indexed
troubleshooting table. The universal reset: `docker compose down -v` and start the
lesson's stack fresh.
