from flask import Flask, send_from_directory, request
from flask_socketio import SocketIO, emit

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

players = {}
names = {}

@app.route("/")
def home():
    return send_from_directory(".", "game.html")

@app.route("/manifest.json")
def manifest():
    return send_from_directory(".", "manifest.json")

@app.route("/icon.svg")
def icon():
    return send_from_directory(".", "icon.svg")

@app.route("/icon.png")
def icon_png():
    return send_from_directory(".", "icon.png")

@socketio.on("connect")
def connect():
    if "X" not in players.values():
        role = "X"
    elif "O" not in players.values():
        role = "O"
    else:
        role = "Spectator"
    players[request.sid] = role
    emit("role", role)
    emit("names", names)

@socketio.on("disconnect")
def disconnect():
    role = players.pop(request.sid, None)
    if role in names:
        del names[role]
        emit("names", names, broadcast=True)

@socketio.on("name")
def handle_name(name):
    role = players.get(request.sid)
    if role in ("X", "O"):
        names[role] = name
        emit("names", names, broadcast=True)

@socketio.on("move")
def handle_move(i):
    emit("move", i, broadcast=True, include_self=False)

@socketio.on("reset")
def handle_reset():
    emit("reset", broadcast=True, include_self=False)

@socketio.on("chat")
def handle_chat(msg):
    emit("chat", msg, broadcast=True, include_self=False)

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=int(__import__("os").environ.get("PORT",5000)))
