import socket

from flask import Flask

app = Flask(__name__)


@app.route("/")
def home():
    return (
        "<h1>Hello from inside a container!</h1>"
        f"<p>My hostname is <b>{socket.gethostname()}</b>.</p>"
    )


if __name__ == "__main__":
    # 0.0.0.0 = listen on all network interfaces. Inside a container this is
    # essential: 127.0.0.1 would only accept traffic from inside the container
    # itself, and your -p port mapping would appear "broken".
    app.run(host="0.0.0.0", port=5000)
