# Klaverjas

A web app for playing the Dutch card game Klaverjassen (4 players, 2 teams) over the browser.

## Stack

- **Backend**: Python 3.11+ with FastAPI and WebSockets. The game rules live in a pure,
  server-authoritative engine (`backend/app/game/engine.py`) — clients only send intents
  (`choose_trump`, `play_card`), the server validates and broadcasts state.
- **Frontend**: Vite + React + TypeScript.

## Rules implemented (standard / Rotterdams variant)

- 32 cards (7–A of each suit), 8 cards per player, 8 tricks per round, partners sit opposite.
- Trump order: **J (20) > 9 (14) > A (11) > K (4) > Q (3) > 10 (10) > 8 > 7**.
  Non-trump order: **A > K > Q > J > 10 > 9 > 8 > 7**.
- 162 points per round: 152 card points + 10 for the last trick.
- Following suit is mandatory; if you cannot follow suit you must trump if possible (Rotterdams).
- Roem (honours), auto-awarded to the trick winner: four of a kind 100, run of 4 in a suit 50,
  run of 3 in a suit 20, trump K+Q ("stuk") 20.
- The player left of the dealer chooses trump and leads the first trick. Dealer rotates each round.
- The match ends when a team reaches the target score (default 1000, configurable at creation).

## Running locally

Backend:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173, create a game, share the 4-letter code with 3 friends.

## Tests

```bash
cd backend
pytest
```
