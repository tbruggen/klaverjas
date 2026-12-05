from __future__ import annotations

import secrets

from fastapi import WebSocket

from .game.engine import KlaverjasEngine, GameError


def new_code() -> str:
    return "".join(secrets.choice("ABCDEFGHJKMNPQRSTUVWXYZ23456789") for _ in range(4))


class Room:
    def __init__(self, game_id: str, engine: KlaverjasEngine):
        self.game_id = game_id
        self.engine = engine
        self.connections: dict[int, WebSocket] = {}


class Manager:
    def __init__(self):
        self.rooms: dict[str, Room] = {}
        self.player_seat: dict[str, tuple[str, int]] = {}

    def create_game(self, name: str, target_points: int = 1000) -> tuple[str, str, int]:
        game_id = new_code()
        while game_id in self.rooms:
            game_id = new_code()
        engine = KlaverjasEngine([name, "", "", ""])
        engine.target_points = target_points
        room = Room(game_id, engine)
        self.rooms[game_id] = room
        player_id = secrets.token_hex(8)
        self.player_seat[player_id] = (game_id, 0)
        return game_id, player_id, 0

    def join_game(self, game_id: str, name: str) -> tuple[str, int]:
        room = self.rooms.get(game_id)
        if room is None:
            raise GameError("game not found")
        if room.engine.phase.value != "lobby":
            raise GameError("game already started")
        free = [s for s in range(4) if room.engine.names[s] == ""]
        if not free:
            raise GameError("game is full")
        seat = free[0]
        room.engine.names[seat] = name
        player_id = secrets.token_hex(8)
        self.player_seat[player_id] = (game_id, seat)
        return player_id, seat

    def seat_for(self, game_id: str, player_id: str) -> int | None:
        entry = self.player_seat.get(player_id)
        if entry is None or entry[0] != game_id:
            return None
        return entry[1]

    def handle(self, room: Room, seat: int, msg: dict) -> None:
        engine = room.engine
        kind = msg.get("type")
        if kind == "start":
            engine.start_match()
        elif kind == "choose_trump":
            engine.choose_trump(seat, msg["suit"])
        elif kind == "play_card":
            engine.play_card(seat, msg["card"])
        elif kind == "next_round":
            engine.next_round()
        else:
            raise GameError(f"unknown message type: {kind}")

    async def broadcast(self, room: Room) -> None:
        for seat, ws in list(room.connections.items()):
            try:
                await ws.send_json({"type": "state", "state": room.engine.state_for(seat)})
            except Exception:
                room.connections.pop(seat, None)
