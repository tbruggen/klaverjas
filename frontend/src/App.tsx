import { useEffect, useState } from "react";
import { GameSocket, createGame, joinGame } from "./api";
import Lobby from "./components/Lobby";
import GameView from "./components/GameView";
import type { GameState } from "./types";

type Screen = "home" | "lobby" | "game";

export default function App() {
  const [screen, setScreen] = useState<Screen>("home");
  const [name, setName] = useState(localStorage.getItem("kj_name") ?? "");
  const [gameId, setGameId] = useState("");
  const [joinCode, setJoinCode] = useState("");
  const [error, setError] = useState("");
  const [state, setState] = useState<GameState | null>(null);
  const [socket, setSocket] = useState<GameSocket | null>(null);

  useEffect(() => {
    return () => socket?.close();
  }, [socket]);

  function connect(id: string, pid: string) {
    const s = new GameSocket(id, pid, setState, setError);
    setSocket(s);
    setScreen("game");
  }

  async function onCreate() {
    setError("");
    localStorage.setItem("kj_name", name);
    const res = await createGame(name, 1000);
    setGameId(res.game_id);
    connect(res.game_id, res.player_id);
  }

  async function onJoin() {
    setError("");
    localStorage.setItem("kj_name", name);
    const res = await joinGame(joinCode.toUpperCase(), name);
    if (res.error) {
      setError(res.error);
      return;
    }
    setGameId(res.game_id);
    connect(res.game_id, res.player_id);
  }

  if (screen === "game" && state) {
    if (state.phase === "lobby") {
      return (
        <Lobby
          state={state}
          gameId={gameId}
          onStart={() => socket?.start()}
          error={error}
        />
      );
    }
    return (
      <GameView
        state={state}
        onTrump={(suit) => socket?.chooseTrump(suit)}
        onPlay={(card) => socket?.playCard(card)}
        onNextRound={() => socket?.nextRound()}
        error={error}
      />
    );
  }

  return (
    <div className="home">
      <h1>Klaverjas</h1>
      <input
        placeholder="Your name"
        value={name}
        onChange={(e) => setName(e.target.value)}
      />
      <button disabled={!name} onClick={onCreate}>
        Create game
      </button>
      <div className="join-row">
        <input
          placeholder="CODE"
          value={joinCode}
          maxLength={4}
          onChange={(e) => setJoinCode(e.target.value.toUpperCase())}
        />
        <button disabled={!name || joinCode.length !== 4} onClick={onJoin}>
          Join game
        </button>
      </div>
      {error && <p className="error">{error}</p>}
    </div>
  );
}
