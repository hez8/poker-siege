# card.py
class Card:
    def __init__(self, rank, suit):
        self.rank = rank  # 2-14 (14 is Ace)
        self.suit = suit  # 0:♥, 1:♦, 2:♣, 3:♠

    def __eq__(self, other):
        if not isinstance(other, Card): return False
        return self.rank == other.rank and self.suit == other.suit

    def get_color(self):
        # 红桃(0)和方块(1)为红色，梅花(2)和黑桃(3)为黑色
        return (200, 30, 30) if self.suit < 2 else (20, 20, 20)

    def get_symbol(self):
        return ["♥", "♦", "♣", "♠"][self.suit]

    def get_rank_str(self):
        mapping = {11: "J", 12: "Q", 13: "K", 14: "A"}
        return mapping.get(self.rank, str(self.rank))
