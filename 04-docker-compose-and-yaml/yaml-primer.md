# YAML in 10 minutes

YAML is the file format Docker Compose (and later Kubernetes, CI pipelines, and half
of modern infrastructure) uses for configuration. Good news: **YAML is not a
programming language.** It's just a way to write down structured data — labels,
lists, and values. If you can write a shopping list with categories, you can write
YAML.

## The three shapes

Everything in YAML is built from three shapes.

**1. Key–value pairs (a "mapping")** — `key: value`, one per line. The space after
the colon is required.

```yaml
name: kafka-lab
threads: 4
debug: false
```

**2. Nesting** — indent with spaces to put things "inside" other things:

```yaml
kafka:
  image: apache/kafka
  restart: always
```

Here `image` and `restart` belong to `kafka`. **Indentation *is* the structure** —
there are no braces like `{ }`. Use **2 spaces** per level (the convention), and
**never tabs** — tabs are a syntax error in YAML. Any decent editor (VS Code)
inserts spaces automatically.

**3. Lists (a "sequence")** — each item starts with `- ` (dash + space):

```yaml
ports:
  - "8080:80"
  - "8443:443"
depends_on:
  - kafka
```

Combine the three shapes and you can describe anything. This is a complete, valid
Compose file — read it as sentences: *"There are services. One is called `web`. Its
image is nginx. It has one port mapping."*

```yaml
services:
  web:
    image: nginx
    ports:
      - "8080:80"
```

## If you know JSON

YAML is the same data model with less punctuation. These two are identical:

```yaml
services:
  web:
    image: nginx
    ports:
      - "8080:80"
```

```json
{ "services": { "web": { "image": "nginx", "ports": ["8080:80"] } } }
```

## Values: strings, numbers, booleans — and when to quote

YAML guesses the type of unquoted values: `4` is a number, `true`/`false` are
booleans, most other things are strings. Quotes are optional for plain strings —
`image: nginx` and `image: "nginx"` are the same.

But the guessing has famous traps, so learn the two quoting rules:

**Rule 1 — always quote port mappings and other `x:y` values.**

```yaml
ports:
  - "8080:80"    # ✅ a string, always safe
  - 22:22        # ❌ old YAML parsers read this as the number 1342 (22×60+22 — "sexagesimal")
```

**Rule 2 — quote anything that YAML might "helpfully" convert.** Values like
`yes`, `no`, `on`, `off` become booleans in older YAML; `3.10` becomes the number
3.1; a country code like `NO` (Norway) becomes `false` — a real bug so common it's
called *the Norway problem*.

```yaml
environment:
  DEBUG: "true"          # you want the string "true", not a boolean
  PYTHON_VERSION: "3.10" # not the number 3.1
  COUNTRY: "NO"          # not false 🇳🇴
```

When in doubt, quote it — quoting a string is never wrong.

## Comments

Everything from `#` to the end of the line is a comment:

```yaml
services:
  kafka:
    image: apache/kafka:4.0.0   # pin versions, future-you says thanks
```

Comment generously. Compose files are read far more often than written.

## Two spellings you'll meet for environment variables

Compose accepts environment variables as a mapping **or** a list — both mean the
same; pick one style per file and stick to it (this tutorial uses the mapping):

```yaml
environment:
  POSTGRES_PASSWORD: secret123     # mapping style: KEY: value

environment:
  - POSTGRES_PASSWORD=secret123    # list style: - KEY=value  (note the = !)
```

## Multi-line strings (you'll rarely need them)

`|` keeps line breaks, `>` folds them into spaces:

```yaml
description: |
  Line one.
  Line two, still part of the value.
```

## The errors everyone makes

| You wrote | YAML says | Fix |
|---|---|---|
| `image:nginx` | key named `image:nginx` or a weird error | space after colon: `image: nginx` |
| a tab character | `found character '\t' that cannot start any token` | use spaces |
| item indented 3 spaces under siblings at 2 | `mapping values are not allowed here` or wrong nesting | align consistently, 2 spaces per level |
| `- 8080:80` unquoted | sometimes fine, sometimes not | quote: `- "8080:80"` |
| `ports:` under the wrong parent | Compose: `additional properties are not allowed` | check what the line is indented *under* |

## Your safety net: `docker compose config`

You never have to eyeball-debug YAML. From a folder with a `compose.yaml`:

```powershell
docker compose config
```

- If the file is valid, it prints the fully-resolved configuration.
- If not, it prints the **line number** and what's wrong.

Break things on purpose while learning and run `docker compose config` — reading a
few error messages now buys you calm later.

That's genuinely all the YAML you need for Docker, Kafka — and most of Kubernetes
too. Head back to [the Compose lesson](README.md#the-compose-file-line-by-line).
