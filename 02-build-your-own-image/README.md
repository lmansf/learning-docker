# Lesson 2 — Build your own image

**Time: ~45 minutes · Prerequisite: [Lesson 1](../01-first-containers/README.md)**

So far you've run *other people's* images. In this lesson you will:

- Package a tiny web app of your own into an image using a **Dockerfile**
- Understand **layers** and why builds are fast the second time
- Learn about **tags** and the **build context**

You do **not** need Python installed on Windows for this — that's the whole point.
The Python lives inside the image.

## The app we're packaging

Open [`app/app.py`](app/app.py). It's a ~15-line web app (using Flask, a popular
Python web library) that says hello and reports its own hostname:

```python
@app.route("/")
def home():
    return (
        "<h1>Hello from inside a container!</h1>"
        f"<p>My hostname is <b>{socket.gethostname()}</b>.</p>"
    )
```

Note the comment in the file about `host="0.0.0.0"` — apps inside containers must
listen on all interfaces, not just `127.0.0.1`, or the port mapping won't reach them.
This is a classic beginner trap when containerizing your own apps.

## The Dockerfile, line by line

A **Dockerfile** is a recipe for building an image. Open [`app/Dockerfile`](app/Dockerfile):

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
EXPOSE 5000
CMD ["python", "app.py"]
```

| Line | Meaning |
|---|---|
| `FROM python:3.12-slim` | Start from an existing image that already has Python. (`-slim` = smaller variant.) You almost never build from scratch. |
| `WORKDIR /app` | `cd` into `/app` inside the image (creating it), for all following lines. |
| `COPY requirements.txt .` | Copy a file from *your folder* into the image. |
| `RUN pip install ...` | Run a command *while building*, and save the result into the image. |
| `COPY app.py .` | Copy the app code in. |
| `EXPOSE 5000` | Pure documentation: "this app listens on 5000". You still need `-p` when running. |
| `CMD ["python", "app.py"]` | The default command a container from this image runs at startup. |

The build folder also contains a `.dockerignore` file — like `.gitignore`, it lists
files that should never be copied into the image (caches, virtualenvs, secrets).

## Build it

In PowerShell, go to this lesson's `app` folder and build:

```powershell
cd path\to\learning-docker\02-build-your-own-image\app
docker build -t hello-web:1.0 .
```

- `-t hello-web:1.0` = **tag** (name) the image `hello-web`, version `1.0`
- `.` = the **build context**: "send *this folder* to Docker" — it's what `COPY` can
  copy from. This is why the Dockerfile lives next to the app files.

Watch the output: Docker executes your Dockerfile top to bottom, each line producing
a **layer**. When it finishes:

```powershell
docker images hello-web
```

There it is — your own image, a couple hundred MB (mostly the Python base).

## Run it

Exactly like any other image:

```powershell
docker run -d --name hello -p 5000:5000 hello-web:1.0
```

Browse to **<http://localhost:5000>** — your app, in a container. The hostname it
prints is the container's ID (compare with `docker ps`).

Because a container is an instance, you can prove it's disposable:

```powershell
docker rm -f hello
docker run -d --name hello -p 5000:5000 hello-web:1.0
```

Refresh the browser — **different hostname**. New container, same image.

## Layers and the cache (why order matters)

Change the app: edit `app/app.py` and make the `<h1>` say something else. Rebuild
with a new version tag:

```powershell
docker build -t hello-web:1.1 .
```

Look closely at the output: the `FROM`, `COPY requirements.txt`, and `RUN pip install`
steps say **CACHED** and finish instantly. Only the steps from `COPY app.py .` down
were redone.

Docker caches every layer and reuses it if nothing that feeds it changed. That's why
the Dockerfile copies `requirements.txt` and installs dependencies **before** copying
the code: your code changes daily, your dependencies rarely — so the slow `pip
install` layer almost always comes from cache. This one trick makes rebuilds take
seconds instead of minutes; you'll see it in virtually every real Dockerfile.

Run the new version on another port and compare:

```powershell
docker run -d --name hello2 -p 5001:5000 hello-web:1.1
```

Both versions are now live (`localhost:5000` and `localhost:5001`) — versioned
images make rollbacks trivial: the old image still exists, untouched.

> [!NOTE]
> If you omit the version (`docker build -t hello-web .`), Docker uses the tag
> `latest`. Despite the name, `latest` is *not* magically kept up to date — it's
> just a default label. Real projects pin versions, like our `python:3.12-slim`.

## Try it yourself

1. Add a second page to the app: a route `/time` that returns the current time
   (`from datetime import datetime`, then `return datetime.now().isoformat()`).
   Rebuild as `hello-web:1.2` and check both routes work.
2. Rebuild `1.2` again *without changing anything* and watch every step come from
   cache.
3. In `docker images`, note the sizes of `python:3.12-slim` vs your `hello-web` tags.
   Your three versions share their base layers on disk — tags are cheap.
4. Break it on purpose: change `CMD ["python", "app.py"]` to a wrong filename,
   rebuild, run it, and use `docker logs` on the (instantly exited) container to see
   the error. This is exactly how you'll debug real startup failures.

## Clean up

```powershell
docker rm -f hello hello2
docker container prune
```

(Keep the `hello-web` images if you like your creations, or `docker rmi hello-web:1.0 hello-web:1.1 hello-web:1.2`.)

## What you learned

- A **Dockerfile** turns your app + its dependencies into an image with `docker build`.
- Images are stacked **layers**; ordering the Dockerfile well makes rebuilds nearly instant.
- **Tags** (`name:version`) let many versions coexist; `latest` is just a default, not magic.
- Containerized apps must listen on `0.0.0.0`, and `EXPOSE` documents while `-p` publishes.

[← Lesson 1](../01-first-containers/README.md) · [Next: Lesson 3 — Volumes, networks, and environment variables →](../03-volumes-networks-and-env/README.md)
