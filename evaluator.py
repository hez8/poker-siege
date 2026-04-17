# evaluator.py
from collections import Counter

class HandEvaluator:
    # 牌型名称改为中文
    HAND_NAMES = [
        "高牌", "对子", "两对", "三条",
        "顺子", "同花", "葫芦", "四条",
        "同花顺", "皇家同花顺"
    ]

    @staticmethod
    def evaluate(cards):
        if not cards or len(cards) != 5:
            return (-1, [])
            
        ranks = sorted([c.rank for c in cards], reverse=True)
        suits = [c.suit for c in cards]
        rank_counts = Counter(ranks)
        counts = sorted(rank_counts.values(), reverse=True)
        
        is_flush = len(set(suits)) == 1
        is_straight = len(set(ranks)) == 5 and (max(ranks) - min(ranks) == 4)
        
        # 特殊处理 A-2-3-4-5 顺子
        if set(ranks) == {14, 2, 3, 4, 5}:
            is_straight = True
            ranks = [5, 4, 3, 2, 1]

        # 判定手牌级别 (0-9)
        if is_flush and is_straight and max(ranks) == 14: return (9, ranks)
        if is_flush and is_straight: return (8, ranks)
        if counts == [4, 1]: return (7, [r for r, _ in rank_counts.most_common()])
        if counts == [3, 2]: return (6, [r for r, _ in rank_counts.most_common()])
        if is_flush: return (5, ranks)
        if is_straight: return (4, ranks)
        if counts == [3, 1, 1]: return (3, [r for r, _ in rank_counts.most_common()])
        if counts == [2, 2, 1]: return (2, [r for r, _ in rank_counts.most_common()])
        if counts == [2, 1, 1, 1]: return (1, [r for r, _ in rank_counts.most_common()])
        return (0, ranks)
