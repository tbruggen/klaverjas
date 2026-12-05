from __future__ import annotations

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .game.engine import GameError
from .rooms import Manager

app = FastAPI(title="Klaverjas")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

manager = Manager()


class CreateGame(BaseModel):
    name: str
    target_points: int = 1000


class JoinGame(BaseModel):
    name: str


@app.post("/api/games")
async def create_game(body: CreateGame):
    game_id, player_id, seat = manager.create_game(body.name, body.target_points)
    return {"game_id": game_id, "player_id": player_id, "seat": seat}


@app.post("/api/games/{game_id}/join")
async def join_game(game_id: str, body: JoinGame):
    try:
        player_id, seat = manager.join_game(game_id, body.name)
    except GameError as exc:
        return {"error": str(exc)}
    return {"game_id": game_id, "player_id": player_id, "seat": seat}


@app.get("/api/games/{game_id}")
async def game_info(game_id: str):
    room = manager.rooms.get(game_id)
    if room is None:
        return {"error": "game not found"}
    return {
        "game_id": game_id,
        "phase": room.engine.phase.value,
        "players": [n or "(open)" for n in room.engine.names],
    }


@app.websocket("/ws/{game_id}")
async def websocket_endpoint(websocket: WebSocket, game_id: str, player_id: str):
    seat = manager.seat_for(game_id, player_id)
    if seat is None:
        await websocket.close(code=4401)
        return
    room = manager.rooms[game_id]
    await websocket.accept()
    room.connections[seat] = websocket
    await manager.broadcast(room)
    try:
        while True:
            msg = await websocket.receive_json()
            try:
                manager.handle(room, seat, msg)
            except GameError as exc:
                await websocket.send_json({"type": "error", "message": str(exc)})
            await manager.broadcast(room)
    except WebSocketDisconnect:
        room.connections.pop(seat, None)
