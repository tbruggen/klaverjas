from __future__ import annotations

import random
from enum import Enum

from .cards import (
    LAST_TRICK_BONUS,
    SUITS,
    card_points,
    detect_roem,
    full_deck,
    split_card,
    trick_winner,
)

TEAM_OF_SEAT = {0: 0, 1: 1, 2: 0, 3: 1}


class Phase(str, Enum):
    LOBBY = "lobby"
    CHOOSE_TRUMP = "choose_trump"
    PLAY = "play"
    ROUND_END = "round_end"
    MATCH_END = "match_end"


class GameError(Exception):
    pass


class KlaverjasEngine:
    def __init__(
        self,
        names: list[str],
        target_points: int = 1000,
        must_trump: bool = True,
        seed: int | None = None,
    ):
        if len(names) != 4:
            raise GameError("Klaverjassen is played with exactly 4 players")
        self.names = list(names)
        self.target_points = target_points
        self.must_trump = must_trump
        self.rng = random.Random(seed)
        self.phase = Phase.LOBBY
        self.scores = [0, 0]
        self.round_no = 0
        self.dealer = 3
        self.hands: list[list[str]] = [[], [], [], []]
        self.trump: str | None = None
        self.trump_chooser: int | None = None
        self.turn: int | None = None
        self.trick: list[tuple[int, str]] = []
        self.last_trick: list[tuple[int, str]] = []
        self.round_points = [0, 0]
        self.round_roem: list[dict] = []
        self.winner: int | None = None

    def start_match(self) -> None:
        if self.phase != Phase.LOBBY:
            raise GameError("match already started")
        self._start_round()

    def _start_round(self) -> None:
        self.round_no += 1
        self.dealer = (self.dealer + 1) % 4
        deck = full_deck()
        self.rng.shuffle(deck)
        self.hands = [sorted(deck[i::4]) for i in range(4)]
        self.trump = None
        self.trump_chooser = (self.dealer + 1) % 4
        self.turn = self.trump_chooser
        self.trick = []
        self.last_trick = []
        self.round_points = [0, 0]
        self.round_roem = []
        self.winner = None
        self.phase = Phase.CHOOSE_TRUMP

    def choose_trump(self, seat: int, suit: str) -> None:
        if self.phase != Phase.CHOOSE_TRUMP:
            raise GameError("trump can only be chosen at the start of a round")
        if seat != self.trump_chooser:
            raise GameError("only the player left of the dealer may choose trump")
        if suit not in SUITS:
            raise GameError(f"invalid suit: {suit}")
        self.trump = suit
        self.phase = Phase.PLAY
        self.turn = seat

    def legal_plays(self, seat: int) -> list[str]:
        if self.phase != Phase.PLAY or seat != self.turn:
            return []
        hand = self.hands[seat]
        if not self.trick:
            return list(hand)
        led_suit = split_card(self.trick[0][1])[1]
        follow = [c for c in hand if split_card(c)[1] == led_suit]
        if follow:
            return follow
        if self.must_trump and self.trump is not None:
            trumps = [c for c in hand if split_card(c)[1] == self.trump]
            if trumps:
                return trumps
        return list(hand)

    def play_card(self, seat: int, card: str) -> None:
        legal = self.legal_plays(seat)
        if not legal:
            raise GameError("it is not your turn")
        if card not in legal:
            raise GameError(f"illegal card {card}; you must follow the rules")
        self.hands[seat].remove(card)
        self.trick.append((seat, card))
        if len(self.trick) == 4:
            self._resolve_trick()
        else:
            self.turn = (seat + 1) % 4

    def _resolve_trick(self) -> None:
        assert self.trump is not None
        winner = trick_winner(self.trick, self.trump)
        team = TEAM_OF_SEAT[winner]
        points = sum(card_points(c, self.trump) for _, c in self.trick)
        roem = detect_roem([c for _, c in self.trick], self.trump)
        roem_points = sum(p for _, p in roem)
        self.round_points[team] += points + roem_points
        for name, pts in roem:
            self.round_roem.append({"seat": winner, "kind": name, "points": pts})
        self.last_trick = list(self.trick)
        self.trick = []
        if all(not hand for hand in self.hands):
            self.round_points[team] += LAST_TRICK_BONUS
            self.scores[0] += self.round_points[0]
            self.scores[1] += self.round_points[1]
            self.phase = Phase.ROUND_END
            if max(self.scores) >= self.target_points:
                self.winner = 0 if self.scores[0] > self.scores[1] else 1
                self.phase = Phase.MATCH_END
        else:
            self.turn = winner

    def next_round(self) -> None:
        if self.phase != Phase.ROUND_END:
            raise GameError("round is not over yet")
        self._start_round()

    def state_for(self, seat: int) -> dict:
        return {
            "phase": self.phase.value,
            "round": self.round_no,
            "dealer": self.dealer,
            "trump": self.trump,
            "trump_chooser": self.trump_chooser,
            "turn": self.turn,
            "you": seat,
            "hand": sorted(self.hands[seat]) if self.phase not in (Phase.LOBBY,) else [],
            "players": [
                {"seat": i, "name": self.names[i], "card_count": len(self.hands[i])}
                for i in range(4)
            ],
            "trick": [{"seat": s, "card": c} for s, c in self.trick],
            "last_trick": [{"seat": s, "card": c} for s, c in self.last_trick],
            "round_points": list(self.round_points),
            "round_roem": list(self.round_roem),
            "scores": list(self.scores),
            "target": self.target_points,
            "teams": [[0, 2], [1, 3]],
            "winner": self.winner,
        }
