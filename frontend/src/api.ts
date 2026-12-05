import type { GameState } from "./types";

export async function createGame(name: string, targetPoints: number) {
  const res = await fetch("/api/games", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, target_points: targetPoints }),
  });
  return res.json();
}

export async function joinGame(gameId: string, name: string) {
  const res = await fetch(`/api/games/${gameId}/join`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name }),
  });
  return res.json();
}

export class GameSocket {
  private ws: WebSocket;

  constructor(
    gameId: string,
    playerId: string,
    onState: (state: GameState) => void,
    onError: (message: string) => void,
  ) {
    const proto = location.protocol === "https:" ? "wss" : "ws";
    this.ws = new WebSocket(
      `${proto}://${location.host}/ws/${gameId}?player_id=${playerId}`,
    );
    this.ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      if (msg.type === "state") onState(msg.state as GameState);
      else if (msg.type === "error") onError(msg.message as string);
    };
  }

  private send(msg: object) {
    if (this.ws.readyState === WebSocket.OPEN) this.ws.send(JSON.stringify(msg));
  }

  start() {
    this.send({ type: "start" });
  }

  chooseTrump(suit: string) {
    this.send({ type: "choose_trump", suit });
  }

  playCard(card: string) {
    this.send({ type: "play_card", card });
  }

  nextRound() {
    this.send({ type: "next_round" });
  }

  close() {
    this.ws.close();
  }
}
