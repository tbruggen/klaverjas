import type { GameState } from "../types";

interface Props {
  state: GameState;
  gameId: string;
  onStart: () => void;
  error: string;
}

export default function Lobby({ state, gameId, onStart, error }: Props) {
  const isHost = state.you === 0;
  const full = state.players.every((p) => p.name);
  return (
    <div className="lobby">
      <h1>Lobby</h1>
      <p>
        Share this code with 3 friends: <strong className="code">{gameId}</strong>
      </p>
      <ul>
        {state.players.map((p) => (
          <li key={p.seat}>
            Seat {p.seat + 1}: {p.name || "(open)"}
          </li>
        ))}
      </ul>
      {isHost && (
        <button disabled={!full} onClick={onStart}>
          Start game
        </button>
      )}
      {!isHost && <p>Waiting for the host to start…</p>}
      {error && <p className="error">{error}</p>}
    </div>
  );
}
