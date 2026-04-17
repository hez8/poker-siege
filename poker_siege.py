# poker_siege.py
import pygame
import sys
import os
import random
from card import Card
from evaluator import HandEvaluator

# --- 视觉常量 ---
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 800
CARD_W, CARD_H = 55, 80
BG_COLOR = (15, 30, 25)
GRID_BG = (25, 50, 40)
HIGHLIGHT = (255, 215, 0)
RED, WHITE, GOLD = (200, 30, 30), (250, 250, 250), (255, 223, 0)
GREEN, GRAY = (40, 180, 40), (60, 60, 60)

class PokerSiege:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Poker Siege - 德州突围战")
        
        # 1. 文本字体：优先使用中文字体
        chinese_fonts = ["microsoftyahei", "simhei", "simsun", "arial"]
        self.font = pygame.font.SysFont(chinese_fonts, 18, bold=True)
        self.big_font = pygame.font.SysFont(chinese_fonts, 45, bold=True)
        self.mid_font = pygame.font.SysFont(chinese_fonts, 28, bold=True)
        
        # 2. 花色专用字体：使用对符号支持更好的西文字体
        symbol_fonts = ["segoeuisymbol", "arial", "lucidasansunicode", "dejavusans"]
        self.suit_font = pygame.font.SysFont(symbol_fonts, 32) # 稍微加大花色
        
        self.full_deck = [Card(r, s) for r in range(2, 15) for s in range(4)]
        self.hi_score, self.hi_level = self.load_highscore()
        self.reset_game()

    def load_highscore(self):
        if os.path.exists("highscore.txt"):
            try:
                with open("highscore.txt", "r") as f:
                    data = f.read().split(",")
                    return int(data[0]), int(data[1])
            except: return 0, 1
        return 0, 1

    def save_highscore(self):
        if self.score > self.hi_score or self.level > self.hi_level:
            self.hi_score = max(self.hi_score, self.score)
            self.hi_level = max(self.hi_level, self.level)
            with open("highscore.txt", "w") as f:
                f.write(f"{self.hi_score},{self.hi_level}")

    def reset_game(self):
        self.available_cards = list(self.full_deck)
        random.shuffle(self.available_cards)
        self.wave, self.level, self.score = 1, 1, 0
        self.game_over = False
        self.in_transition = False
        self.transition_timer = 0
        self.post_attack_delay = 0
        self.grid = []
        self.selected_indices = []
        self.enemy_hand = []
        self.enemy_x = SCREEN_WIDTH + 100
        self.init_level_grid()
        self.new_enemy()

    def init_level_grid(self):
        self.rows, self.cols = self.get_grid_config()
        self.grid = [[None for _ in range(self.cols)] for _ in range(self.rows)]
        for r in range(self.rows):
            for c in range(self.cols):
                cards = self.draw_cards(1)
                if cards: self.grid[r][c] = cards[0]

    def get_grid_config(self):
        if self.level == 3: return 3, 5
        if self.level >= 4: return 2, 6
        return 3, 6

    def new_enemy(self):
        self.timer_max = 15.0 if self.level == 1 else 12.0
        self.timer_current = self.timer_max
        self.enemy_hand = self.draw_cards(5)
        self.enemy_eval = HandEvaluator.evaluate(self.enemy_hand)
        self.enemy_x = SCREEN_WIDTH + 100
        self.selected_indices = []

    def draw_cards(self, count):
        drawn = []
        for _ in range(count):
            if not self.available_cards:
                used = [c for row in self.grid for c in row if c] + self.enemy_hand
                self.available_cards = [c for c in self.full_deck if c not in used]
                random.shuffle(self.available_cards)
            if self.available_cards: drawn.append(self.available_cards.pop())
        return drawn

    def refill_consumed_cards(self):
        for r, c in self.selected_indices: self.grid[r][c] = None
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] is None:
                    cards = self.draw_cards(1)
                    if cards: self.grid[r][c] = cards[0]

    def handle_click(self, pos):
        if self.game_over:
            if pygame.Rect(SCREEN_WIDTH//2-120, 480, 110, 50).collidepoint(pos): self.reset_game()
            elif pygame.Rect(SCREEN_WIDTH//2+10, 480, 110, 50).collidepoint(pos): pygame.quit(); sys.exit()
            return
        if self.in_transition or self.post_attack_delay > 0: return
        start_x = (SCREEN_WIDTH - self.cols * (CARD_W + 10)) // 2
        grid_y_start = 450 
        for r in range(self.rows):
            for c in range(self.cols):
                rect = pygame.Rect(start_x + c * (CARD_W+10), grid_y_start + r * (CARD_H+10), CARD_W, CARD_H)
                if rect.collidepoint(pos):
                    if (r, c) in self.selected_indices: self.selected_indices.remove((r, c))
                    elif len(self.selected_indices) < 5:
                        self.selected_indices.append((r, c))
                        if len(self.selected_indices) == 5: self.post_attack_delay = 30
                    return

    def attack(self):
        player_cards = [self.grid[r][c] for r, c in self.selected_indices]
        p_eval = HandEvaluator.evaluate(player_cards)
        if p_eval > self.enemy_eval:
            self.score += 1
            self.wave += 1
            self.refill_consumed_cards()
            if self.wave > 5: self.level_up()
            else: self.new_enemy()
        else:
            # 失败：不替换手牌（保留在棋盘上）
            pass
        self.selected_indices = []

    def level_up(self):
        self.level += 1
        self.wave, self.in_transition, self.transition_timer = 1, True, 150

    def draw_card(self, x, y, card, is_selected=False, hidden=False):
        rect = pygame.Rect(x, y, CARD_W, CARD_H)
        if hidden:
            pygame.draw.rect(self.screen, (40, 60, 100), rect, 0, 6)
            pygame.draw.rect(self.screen, WHITE, rect, 2, 6)
            pygame.draw.line(self.screen, (60, 80, 120), (x, y), (x+CARD_W, y+CARD_H), 1)
            return
        pygame.draw.rect(self.screen, WHITE, rect, 0, 6)
        if is_selected: pygame.draw.rect(self.screen, HIGHLIGHT, rect, 4, 6)
        color = card.get_color()
        self.screen.blit(self.font.render(card.get_rank_str(), True, color), (x + 4, y + 2))
        s_img = self.suit_font.render(card.get_symbol(), True, color)
        self.screen.blit(s_img, (x + CARD_W//2 - s_img.get_width()//2, y + CARD_H//2 - s_img.get_height()//2))

    def run(self):
        clock = pygame.time.Clock()
        while True:
            for e in pygame.event.get():
                if e.type == pygame.QUIT: self.save_highscore(); return
                if e.type == pygame.MOUSEBUTTONDOWN: self.handle_click(e.pos)
            
            if self.in_transition:
                self.transition_timer -= 1
                if self.transition_timer <= 0:
                    self.in_transition = False
                    self.init_level_grid()
                    self.new_enemy()
            elif self.post_attack_delay > 0:
                self.post_attack_delay -= 1
                if self.post_attack_delay <= 0: self.attack()
            elif not self.game_over:
                target_x = (SCREEN_WIDTH - 5*(CARD_W+15))//2
                self.enemy_x += (target_x - self.enemy_x) * 0.1
                self.timer_current -= 1/60
                if self.timer_current <= 0: 
                    self.game_over = True
                    self.save_highscore()
            
            self.render()
            clock.tick(60)

    def render(self):
        self.screen.fill(BG_COLOR)
        # UI 顶部
        info = self.font.render(f"当前: L{self.level}-W{self.wave} | 得分: {self.score}", True, WHITE)
        hi_info = self.font.render(f"最高: L{self.hi_level} | 得分: {self.hi_score}", True, GOLD)
        self.screen.blit(info, (20, 10))
        self.screen.blit(hi_info, (SCREEN_WIDTH - hi_info.get_width() - 20, 10))
        
        # 倒计时
        pygame.draw.rect(self.screen, (40, 40, 40), (100, 50, 400, 15), 0, 7)
        timer_w = int(400 * (self.timer_current / self.timer_max))
        if timer_w > 0: pygame.draw.rect(self.screen, RED if self.timer_current < 3 else GREEN, (100, 50, timer_w, 15), 0, 7)

        # 区域绘制
        pygame.draw.rect(self.screen, (40, 20, 20), (20, 90, 560, 140), 0, 12)
        # 仅在攻击瞬间或游戏结束时显示怪物牌型名称
        if self.post_attack_delay > 0 or self.game_over:
            e_name = HandEvaluator.HAND_NAMES[self.enemy_eval[0]]
            e_label = self.font.render(f"怪物牌型: {e_name}", True, RED)
            self.screen.blit(e_label, (40, 95))
        else:
            e_label = self.font.render("怪物正在逼近...", True, RED)
            self.screen.blit(e_label, (40, 95))

        for i, card in enumerate(self.enemy_hand):
            is_hidden = (self.level >= 5 and i == 4 and not self.game_over and self.post_attack_delay <= 0)
            self.draw_card(self.enemy_x + i*(CARD_W+15), 130, card, hidden=is_hidden)
            
        pygame.draw.rect(self.screen, (20, 40, 60), (20, 250, 560, 140), 0, 12)
        selected_cards = [self.grid[r][c] for r, c in self.selected_indices]
        p_eval = HandEvaluator.evaluate(selected_cards)
        # 仅在攻击瞬间显示我的牌型名称
        if self.post_attack_delay > 0:
            p_name = HandEvaluator.HAND_NAMES[p_eval[0]]
            p_label = self.font.render(f"我的牌型: {p_name}", True, GOLD)
            self.screen.blit(p_label, (40, 255))
        else:
            p_label = self.font.render(f"已选卡牌 ({len(selected_cards)}/5)", True, GOLD)
            self.screen.blit(p_label, (40, 255))
        for i, card in enumerate(selected_cards):
            self.draw_card((SCREEN_WIDTH - 5*(CARD_W+15))//2 + i*(CARD_W+15), 290, card, True)
            
        grid_x = (SCREEN_WIDTH - self.cols * (CARD_W + 10)) // 2
        grid_y = 450
        pygame.draw.rect(self.screen, GRID_BG, (grid_x-10, grid_y-10, self.cols*(CARD_W+10)+10, self.rows*(CARD_H+10)+10), 0, 10)
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c]: self.draw_card(grid_x + c*(CARD_W+10), grid_y + r*(CARD_H+10), self.grid[r][c], (r,c) in self.selected_indices)

        if self.in_transition:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0,0,0,200)); self.screen.blit(overlay, (0,0))
            self.screen.blit(self.big_font.render(f"LEVEL {self.level} 开启!", True, GOLD), (180, 300))
            # 难度说明
            diff_text = ""
            if self.level == 2: diff_text = "难度增加: 思考时间缩短 (15s -> 12s)"
            elif self.level == 3: diff_text = "难度增加: 资源减少 (牌库缩小至 3x5)"
            elif self.level == 4: diff_text = "难度增加: 资源严控 (牌库缩小至 2x6)"
            elif self.level == 5: diff_text = "难度增加: 终极博弈 (怪物暗牌模式)"
            t_surf = self.font.render(diff_text, True, WHITE)
            self.screen.blit(t_surf, (SCREEN_WIDTH//2 - t_surf.get_width()//2, 380))
            
        elif self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0,0,0,220)); self.screen.blit(overlay, (0,0))
            self.screen.blit(self.big_font.render("时间耗尽!", True, RED), (200, 250))
            self.screen.blit(self.mid_font.render(f"最终得分: {self.score}", True, WHITE), (200, 330))
            # 按钮
            btn_again = pygame.Rect(SCREEN_WIDTH//2 - 120, 480, 110, 50); pygame.draw.rect(self.screen, GREEN, btn_again, 0, 10)
            self.screen.blit(self.font.render("再来一次", True, WHITE), (btn_again.centerx-35, btn_again.centery-10))
            btn_quit = pygame.Rect(SCREEN_WIDTH//2 + 10, 480, 110, 50); pygame.draw.rect(self.screen, RED, btn_quit, 0, 10)
            self.screen.blit(self.font.render("退出游戏", True, WHITE), (btn_quit.centerx-35, btn_quit.centery-10))
        
        pygame.display.flip()

def main():
    PokerSiege().run()

if __name__ == "__main__":
    main()
