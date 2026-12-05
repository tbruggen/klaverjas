import type { GameState } from "../types";
import { SUIT_SYMBOLS, cardLabel, isRed } from "../types";

interface Props {
  state: GameState;
  onTrump: (suit: string) => void;
  onPlay: (card: string) => void;
  onNextRound: () => void;
  error: string;
}

const ROEM_LABELS: Record<string, string> = {
  four_of_a_kind: "Four of a kind",
  run_of_four: "Run of 4",
  run_of_three: "Run of 3",
  trump_marriage: "Trump marriage (stuk)",
};

export default function GameView({ state, onTrump, onPlay, onNextRound, error }: Props) {
  const you = state.players.find((p) => p.seat === state.you);
  const myTurn = state.phase === "play" && state.turn === state.you;
  const chooseTrump = state.phase === "choose_trump" && state.trump_chooser === state.you;

  function relativeSeat(seat: number): string {
    const rel = (seat - state.you + 4) % 4;
    return ["bottom", "left", "top", "right"][rel];
  }

  return (
    <div className="game">
      <header className="scoreboard">
        <span>Round {state.round}</span>
        <span>
          Team 1 (seats 1+3): <strong>{state.scores[0]}</strong>
        </span>
        <span>
          Team 2 (seats 2+4): <strong>{state.scores[1]}</strong>
        </span>
        <span>Target: {state.target}</span>
        {state.trump && (
          <span>
            Trump: <strong>{SUIT_SYMBOLS[state.trump]}</strong>
          </span>
        )}
      </header>

      {state.phase === "match_end" && (
        <div className="banner">
          Match over — team {state.winner === 0 ? "1" : "2"} wins!
        </div>
      )}

      {state.phase === "round_end" && (
        <div className="banner">
          <div>
            Round {state.round} finished: {state.round_points[0]} –{" "}
            {state.round_points[1]} points.
          </div>
          {state.round_roem.map((r, i) => (
            <div key={i}>
              {state.players[r.seat]?.name}: {ROEM_LABELS[r.kind] ?? r.kind} (+{r.points})
            </div>
          ))}
          <button onClick={onNextRound}>Next round</button>
        </div>
      )}

      {chooseTrump && (
        <div className="trump-picker">
          <p>You choose the trump:</p>
          {(["C", "D", "H", "S"] as const).map((suit) => (
            <button key={suit} onClick={() => onTrump(suit)}>
              {SUIT_SYMBOLS[suit]}
            </button>
          ))}
        </div>
      )}

      <div className="table">
        {state.trick.map((play) => (
          <div key={play.seat} className={`played ${relativeSeat(play.seat)}`}>
            <span className="player-name">{state.players[play.seat]?.name}</span>
            <span className={`card ${isRed(play.card) ? "red" : ""}`}>
              {cardLabel(play.card)}
            </span>
          </div>
        ))}
      </div>

      <div className="status">
        {myTurn && <strong>Your turn — play a card</strong>}
        {!myTurn && state.phase === "play" && (
          <span>Waiting for {state.players.find((p) => p.seat === state.turn)?.name}…</span>
        )}
        {state.phase === "choose_trump" && !chooseTrump && <span>Waiting for trump…</span>}
        {error && <span className="error"> {error}</span>}
      </div>

      <div className="hand">
        {state.hand.map((card) => (
          <button
            key={card}
            className={`card ${isRed(card) ? "red" : ""}`}
            disabled={!myTurn}
            onClick={() => onPlay(card)}
          >
            {cardLabel(card)}
          </button>
        ))}
      </div>
      <p className="hand-label">{you?.name}, your hand</p>
    </div>
  );
}
