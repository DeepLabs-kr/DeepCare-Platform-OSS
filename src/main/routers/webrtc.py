import socketio
sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins="*")
socket_app = socketio.ASGIApp(sio, socketio_path="ws")

ROOMS: dict[str, dict[str, str]] = {}           # room_id -> {'viewer': sid, 'device': sid}

def peer_of(room: str, role: str) -> str | None:
    return ROOMS.get(room, {}).get("device" if role == "viewer" else "viewer")


@sio.event
async def connect(sid, environ):
    print("📡 Socket connected:", sid)


@sio.event
async def join(sid, data):
    """
    data = {'room': 'xyz', 'role': 'viewer'|'device'}
    """
    room, role = data["room"], data["role"]
    ROOMS.setdefault(room, {})[role] = sid
    await sio.save_session(sid, {"room": room, "role": role})
    await sio.enter_room(sid, room)
    await sio.emit("ready", {"role": role}, room=room)
    print(f"🔔 {role} joined room {room}")


@sio.event
async def signal(sid, data):
    """
    data = {'type': 'offer'|'answer'|'candidate', 'payload': {...}}
    """
    sess = await sio.get_session(sid)
    peer_sid = peer_of(sess["room"], sess["role"])
    if peer_sid:
        await sio.emit("signal", data, to=peer_sid)


@sio.event
async def disconnect(sid):
    sess = await sio.get_session(sid)
    if sess:
        room, role = sess["room"], sess["role"]
        ROOMS.get(room, {}).pop(role, None)
        await sio.emit("bye", {}, room=room)
    print("🛑 Socket disconnected:", sid)