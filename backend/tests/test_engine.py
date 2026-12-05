import pytest

from app.game.cards import (
    LAST_TRICK_BONUS,
    POINTS_PER_ROUND,
    card_points,
    detect_roem,
    full_deck,
    trick_winner,
)
from app.game.engine import KlaverjasEngine, GameError, Phase


def make_engine(seed=42, **kwargs):
    engine = KlaverjasEngine(["ann", "bob", "cat", "dan"], seed=seed, **kwargs)
    engine.start_match()
    return engine


def test_deck_has_32_unique_cards():
    deck = full_deck()
    assert len(deck) == 32
    assert len(set(deck)) == 32


def test_deal_gives_eight_cards_each():
    engine = make_engine()
    assert engine.phase == Phase.CHOOSE_TRUMP
    assert all(len(hand) == 8 for hand in engine.hands)
    assert sum(len(h) for h in engine.hands) == 32


def test_only_forehand_may_choose_trump():
    engine = make_engine()
    with pytest.raises(GameError):
        engine.choose_trump((engine.trump_chooser + 1) % 4, "H")
    engine.choose_trump(engine.trump_chooser, "H")
    assert engine.phase == Phase.PLAY
    assert engine.turn == engine.trump_chooser


def test_follow_suit_is_enforced():
    engine = make_engine(seed=1)
    engine.choose_trump(engine.trump_chooser, "S")
    seat = engine.turn
    engine.play_card(seat, engine.hands[seat][0])
    led_suit = engine.trick[0][1][-1]
    next_seat = engine.turn
    follow = [c for c in engine.hands[next_seat] if c[-1] == led_suit]
    if follow:
        illegal = next(c for c in engine.hands[next_seat] if c[-1] != led_suit)
        with pytest.raises(GameError):
            engine.play_card(next_seat, illegal)
        assert set(engine.legal_plays(next_seat)) == set(follow)


def test_must_trump_when_void_in_led_suit():
    engine = make_engine(seed=1, must_trump=True)
    engine.choose_trump(engine.trump_chooser, "S")
    seat = engine.turn
    engine.play_card(seat, engine.hands[seat][0])
    led_suit = engine.trick[0][1][-1]
    next_seat = engine.turn
    hand = engine.hands[next_seat]
    if not any(c[-1] == led_suit for c in hand) and any(c[-1] == "S" for c in hand):
        assert all(c[-1] == "S" for c in engine.legal_plays(next_seat))


def test_trick_winner_trump_beats_led_suit():
    trick = [(0, "AH"), (1, "KH"), (2, "7S"), (3, "9S")]
    assert trick_winner(trick, "S") == 3


def test_trick_winner_highest_trump_wins():
    trick = [(0, "7C"), (1, "9S"), (2, "JS"), (3, "AS")]
    assert trick_winner(trick, "S") == 2


def test_trick_winner_led_suit_highest_wins_without_trump():
    trick = [(0, "7H"), (1, "KH"), (2, "AH"), (3, "QH")]
    assert trick_winner(trick, "S") == 2


def test_full_round_distributes_162_points():
    engine = make_engine(seed=7)
    engine.choose_trump(engine.trump_chooser, "S")
    while engine.phase == Phase.PLAY:
        engine.play_card(engine.turn, engine.legal_plays(engine.turn)[0])
    assert engine.phase in (Phase.ROUND_END, Phase.MATCH_END)
    roem_total = sum(r["points"] for r in engine.round_roem)
    assert sum(engine.round_points) == POINTS_PER_ROUND + roem_total
    assert engine.scores == engine.round_points


def test_last_trick_bonus_goes_to_last_trick_winner():
    engine = KlaverjasEngine(["a", "b", "c", "d"], seed=3)
    engine.start_match()
    engine.choose_trump(engine.trump_chooser, "C")
    while engine.phase == Phase.PLAY:
        engine.play_card(engine.turn, engine.legal_plays(engine.turn)[0])
    from app.game.cards import card_points, trick_winner
    from app.game.engine import TEAM_OF_SEAT

    card_pts = sum(card_points(c, engine.trump) for _, c in engine.last_trick)
    winner_team = TEAM_OF_SEAT[trick_winner(engine.last_trick, engine.trump)]
    assert engine.round_points[winner_team] >= card_pts + LAST_TRICK_BONUS


def test_roem_four_of_a_kind():
    assert ("four_of_a_kind", 100) in detect_roem(["7C", "7D", "7H", "7S"], "S")


def test_roem_trump_marriage():
    assert ("trump_marriage", 20) in detect_roem(["KS", "QS", "7C", "8D"], "S")
    assert ("trump_marriage", 20) not in detect_roem(["KH", "QH", "7C", "8D"], "S")


def test_roem_run_of_three_and_four():
    assert ("run_of_three", 20) in detect_roem(["9H", "10H", "JH", "7C"], "S")
    assert ("run_of_four", 50) in detect_roem(["9H", "10H", "JH", "QH"], "S")


def test_card_points_sum_to_152():
    assert sum(card_points(c, "S") for c in full_deck()) == POINTS_PER_ROUND - LAST_TRICK_BONUS


def test_next_round_rotates_dealer():
    engine = make_engine(seed=11, target_points=10**9)
    engine.choose_trump(engine.trump_chooser, "D")
    first_dealer = engine.dealer
    while engine.phase == Phase.PLAY:
        engine.play_card(engine.turn, engine.legal_plays(engine.turn)[0])
    engine.next_round()
    assert engine.dealer == (first_dealer + 1) % 4
    assert engine.phase == Phase.CHOOSE_TRUMP


def test_match_end_at_target():
    engine = KlaverjasEngine(["a", "b", "c", "d"], target_points=100, seed=5)
    engine.start_match()
    engine.choose_trump(engine.trump_chooser, "H")
    while engine.phase == Phase.PLAY:
        engine.play_card(engine.turn, engine.legal_plays(engine.turn)[0])
    assert engine.phase == Phase.MATCH_END
    assert engine.winner in (0, 1)
