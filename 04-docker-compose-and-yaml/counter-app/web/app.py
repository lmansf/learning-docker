import os

import redis
from flask import Flask

app = Flask(__name__)

# "redis" is not a magic word: it's the *service name* from compose.yaml,
# which Docker's internal DNS resolves to that container.
db = redis.Redis(host=os.environ.get("REDIS_HOST", "redis"), port=6379)


@app.route("/")
def home():
    visits = db.incr("visits")  # atomic "add 1 and return the new value"
    return f"<h1>Hello from Docker Compose!</h1><p>This page has been visited <b>{visits}</b> times.</p>"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
