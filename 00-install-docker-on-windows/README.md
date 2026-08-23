# Lesson 0 — Install Docker on Windows

**Time: ~30–45 minutes (mostly waiting for installers)**

In this lesson you will:

- Understand what Docker is and why you're learning it
- Install WSL 2 (the Linux layer Docker uses on Windows)
- Install Docker Desktop
- Run your very first container to prove everything works

## What is Docker, in plain words?

Docker lets you run software in **containers**: small, isolated boxes that contain an
application *and everything it needs to run* — its runtime, libraries, and config.

Why you should care, especially for your Kafka goal:

- **No more installing servers on Windows.** Kafka is a Java application with fiddly
  setup. With Docker you never install Java, Kafka, or any database directly on your
  PC. You run them in containers and delete them cleanly when you're done.
- **"Works on my machine" goes away.** A container runs the same on your laptop as on
  a server, because the container carries its environment with it.
- **Experiments are free.** Break something inside a container? Delete it and start a
  fresh one in seconds. Your Windows installation is never touched.

A container is **not** a full virtual machine. It's closer to a normal program that is
given its own private filesystem and network. That's why containers start in about a
second, while VMs take minutes.

## Step 1 — Check your machine

You need:

- **Windows 10 (64-bit, version 22H2 or newer) or Windows 11**
- **Hardware virtualization enabled** — it usually is. To check: open Task Manager
  (`Ctrl+Shift+Esc`) → *Performance* tab → *CPU* → look for **Virtualization: Enabled**.
- Roughly **10 GB of free disk space** for images we'll use in this tutorial.

> [!NOTE]
> If Virtualization says *Disabled*, you must enable it in your BIOS/UEFI settings
> (it's called **Intel VT-x**, **AMD-V**, or **SVM Mode** depending on your CPU).
> Search the web for your PC model + "enable virtualization".

## Step 2 — Install WSL 2

WSL (Windows Subsystem for Linux) lets Windows run a real Linux kernel. Docker
Desktop uses it under the hood, because containers are a Linux technology. You won't
have to *use* Linux directly in this tutorial — it just needs to be there.

Open **PowerShell as Administrator** (right-click the Start button → *Terminal (Admin)*
or *Windows PowerShell (Admin)*) and run:

```powershell
wsl --install
```

Then **reboot** when it asks. If it says WSL is already installed, update it instead:

```powershell
wsl --update
```

## Step 3 — Install Docker Desktop

Option A — with winget (built into modern Windows):

```powershell
winget install -e --id Docker.DockerDesktop
```

Option B — download the installer from
<https://www.docker.com/products/docker-desktop/> and run it.

Either way, **accept the defaults** — in particular *"Use WSL 2 instead of Hyper-V"*.
Log out/reboot if the installer asks.

Then start **Docker Desktop** from the Start menu:

- You can **skip signing in** — an account is optional for everything in this tutorial.
- Docker Desktop is free for personal use, education, and small businesses.
- Wait until the whale icon in your system tray stops animating. The whale means the
  Docker **engine** is running and ready for commands.

> [!IMPORTANT]
> Docker Desktop must be **running** for any `docker` command to work. If your PC
> rebooted and you get a weird error later, the #1 cause is simply that Docker
> Desktop isn't started. You can enable *Settings → General → Start Docker Desktop
> when you sign in* to avoid this.

## Step 4 — Verify

Open a **regular PowerShell** window (not admin — you won't need admin again) and run
each of these:

```powershell
docker --version
```

```powershell
docker compose version
```

Both should print version numbers. Now the real test:

```powershell
docker run hello-world
```

Expected output (abbreviated):

```text
Unable to find image 'hello-world:latest' locally
latest: Pulling from library/hello-world
...
Hello from Docker!
This message shows that your installation appears to be working correctly.
```

🎉 That's your first container. Here's what just happened:

1. Docker looked for an **image** called `hello-world` on your machine — not there.
2. It downloaded ("**pulled**") the image from **Docker Hub**, a public library of images.
3. It created a **container** from that image and ran it.
4. The program inside printed a message and exited.

If you saw the message, you're done installing. Everything else in this tutorial
happens in PowerShell and your browser.

## Recommended (optional) tools

- **Windows Terminal** — tabs for PowerShell. We'll often need two terminals side by
  side (e.g. one Kafka producer, one consumer). Install: `winget install Microsoft.WindowsTerminal`
  (already included on Windows 11). New tab: `Ctrl+Shift+T`.
- **VS Code** with the **Docker** extension — syntax highlighting for Dockerfiles and
  YAML, plus a sidebar showing your containers. `winget install Microsoft.VisualStudioCode`

## Troubleshooting

| Symptom | Fix |
|---|---|
| `error during connect: ... The system cannot find the file specified` | Docker Desktop isn't running. Start it and wait for the whale icon. |
| `WSL 2 installation is incomplete` popup | Run `wsl --update` in an admin PowerShell, then restart Docker Desktop. |
| Task Manager shows *Virtualization: Disabled* | Enable VT-x / AMD-V / SVM in your BIOS/UEFI. |
| `docker run hello-world` hangs or can't pull | Check your internet/VPN. Corporate networks sometimes block Docker Hub — try a different network. |
| Installer complains about Hyper-V or containers feature | Make sure you picked the **WSL 2** backend, and that Windows is fully updated. |

## What you learned

- Docker runs apps in **containers** — isolated, disposable, and identical everywhere.
- Docker Desktop + WSL 2 is how containers run on Windows.
- **Images** are downloaded from **Docker Hub**; **containers** are created from images.

Next up: actually working with containers — starting, stopping, poking around inside.

[Next: Lesson 1 — Your first containers →](../01-first-containers/README.md)
