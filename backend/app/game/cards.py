SUITS = ["C", "D", "H", "S"]
SUIT_NAMES = {"C": "clubs", "D": "diamonds", "H": "hearts", "S": "spades"}
SUIT_SYMBOLS = {"C": "\u2663", "D": "\u2666", "H": "\u2665", "S": "\u2660"}

RANKS = ["7", "8", "9", "10", "J", "Q", "K", "A"]
RANK_NAMES = {"7": "7", "8": "8", "9": "9", "10": "10", "J": "J", "Q": "Q", "K": "K", "A": "A"}

TRUMP_ORDER = ["J", "9", "A", "K", "Q", "10", "8", "7"]
NON_TRUMP_ORDER = ["A", "K", "Q", "J", "10", "9", "8", "7"]
CONVENTIONAL_ORDER = ["A", "K", "Q", "J", "10", "9", "8", "7"]

TRUMP_POINTS = {"J": 20, "9": 14, "A": 11, "K": 4, "Q": 3, "10": 10, "8": 0, "7": 0}
NON_TRUMP_POINTS = {"A": 11, "K": 4, "Q": 3, "J": 2, "10": 10, "9": 0, "8": 0, "7": 0}

LAST_TRICK_BONUS = 10
POINTS_PER_ROUND = 162


def full_deck() -> list[str]:
    return [rank + suit for suit in SUITS for rank in RANKS]


def split_card(card: str) -> tuple[str, str]:
    return card[:-1], card[-1]


def card_points(card: str, trump: str) -> int:
    rank, suit = split_card(card)
    if suit == trump:
        return TRUMP_POINTS[rank]
    return NON_TRUMP_POINTS[rank]


def sort_key(card: str, trump: str | None) -> tuple[int, int]:
    rank, suit = split_card(card)
    if trump is not None and suit == trump:
        return (1, -TRUMP_ORDER.index(rank))
    return (0, -NON_TRUMP_ORDER.index(rank))


def trick_winner(trick: list[tuple[int, str]], trump: str) -> int:
    led_suit = split_card(trick[0][1])[1]

    def key(play: tuple[int, str]) -> tuple[int, int, int]:
        seat, card = play
        rank, suit = split_card(card)
        if suit == trump:
            return (2, -TRUMP_ORDER.index(rank), seat)
        if suit == led_suit:
            return (1, -NON_TRUMP_ORDER.index(rank), seat)
        return (0, 0, seat)

    return max(trick, key=key)[0]


def detect_roem(cards: list[str], trump: str) -> list[tuple[str, int]]:
    roem: list[tuple[str, int]] = []
    ranks = [split_card(c)[0] for c in cards]
    if len(set(ranks)) == 1:
        roem.append(("four_of_a_kind", 100))
    by_suit: dict[str, list[str]] = {}
    for c in cards:
        by_suit.setdefault(split_card(c)[1], []).append(split_card(c)[0])
    for suit_ranks in by_suit.values():
        if len(suit_ranks) < 3:
            continue
        idx = sorted(CONVENTIONAL_ORDER.index(r) for r in suit_ranks)
        run = 1
        best = 1
        for a, b in zip(idx, idx[1:]):
            run = run + 1 if b == a + 1 else 1
            best = max(best, run)
        if best >= 4:
            roem.append(("run_of_four", 50))
        elif best == 3:
            roem.append(("run_of_three", 20))
    if f"K{trump}" in cards and f"Q{trump}" in cards:
        roem.append(("trump_marriage", 20))
    return roem
