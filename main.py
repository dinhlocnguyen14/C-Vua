import arcade
import os
from engine import *

WIDTH = 640
TILE = WIDTH // 8

COLOR_LIGHT = (240, 217, 181)
COLOR_DARK = (181, 136, 99)
COLOR_SELECTED = (255, 255, 0, 120)
COLOR_CHECK = (255, 0, 0)

class ChessGame(arcade.Window):
    def __init__(self):
        super().__init__(WIDTH, WIDTH, "Chess AI - Arcade 3.0 Optimized")
        self.base_path = os.path.dirname(__file__)
        self.board = [
            ["br","bn","bb","bq","bk","bb","bn","br"],
            ["bp","bp","bp","bp","bp","bp","bp","bp"],
            ["","","","","","","",""], ["","","","","","","",""],
            ["","","","","","","",""], ["","","","","","","",""],
            ["wp","wp","wp","wp","wp","wp","wp","wp"],
            ["wr","wn","wb","wq","wk","wb","wn","wr"]
        ]
        self.move_log, self.selected, self.valid_moves = [], None, []
        self.game_over, self.winner = False, None
        
        # Khởi tạo SpriteList - Đây là cách Arcade 3.x quản lý việc vẽ
        self.piece_sprite_list = arcade.SpriteList()
        self.update_sprites()

    def update_sprites(self):
        """Cập nhật lại SpriteList dựa trên trạng thái hiện tại của bàn cờ"""
        self.piece_sprite_list.clear()
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece:
                    path = os.path.join(self.base_path, "assets", f"{piece}.png")
                    if os.path.exists(path):
                        sprite = arcade.Sprite(path)
                        sprite.width = TILE
                        sprite.height = TILE
                        sprite.center_x = c * TILE + TILE // 2
                        sprite.center_y = (7 - r) * TILE + TILE // 2
                        self.piece_sprite_list.append(sprite)

    def on_draw(self):
        self.clear()
        
        # 1. Vẽ bàn cờ
        for r in range(8):
            for c in range(8):
                current_color = COLOR_LIGHT if (r + c) % 2 == 0 else COLOR_DARK
                l, b = c * TILE, (7 - r) * TILE
                arcade.draw_lrbt_rectangle_filled(l, l + TILE, b, b + TILE, current_color)

        # 2. Highlight ô đang chọn và gợi ý
        if self.selected:
            r, c = self.selected
            l, b = c * TILE, (7 - r) * TILE
            arcade.draw_lrbt_rectangle_filled(l, l + TILE, b, b + TILE, COLOR_SELECTED)

        for _, _, r, c in self.valid_moves:
            cx, cy = c * TILE + TILE // 2, (7 - r) * TILE + TILE // 2
            if self.board[r][c] == "":
                arcade.draw_circle_filled(cx, cy, 10, (0, 200, 0))
            else:
                l, b = c * TILE, (7 - r) * TILE
                arcade.draw_lrbt_rectangle_outline(l, l + TILE, b, b + TILE, (255, 0, 0), 3)

        # 3. Vẽ tất cả quân cờ
        self.piece_sprite_list.draw()

        # 4. Hiển thị thông báo
        if is_in_check(self.board, "w", self.move_log) and not self.game_over:
            arcade.draw_text("CHECK!", WIDTH // 2, WIDTH - 40, COLOR_CHECK, 30, anchor_x="center", bold=True)

        if self.game_over:
            arcade.draw_lrbt_rectangle_filled(0, WIDTH, 0, WIDTH, (0, 0, 0, 150))
            msg = "YOU WIN" if self.winner == "w" else "YOU LOST" if self.winner == "b" else "DRAW"
            msg_color = (0, 255, 0) if self.winner == "w" else (255, 0, 0) if self.winner == "b" else (150, 150, 150)
            arcade.draw_text(msg, WIDTH // 2, WIDTH // 2, msg_color, 60, anchor_x="center", bold=True)

    def on_mouse_press(self, x, y, button, modifiers):
        if self.game_over: return
        c, r = int(x // TILE), int(7 - (y // TILE))
        if not (0 <= r < 8 and 0 <= c < 8): return

        move_made = False
        if self.selected is None:
            if self.board[r][c] and self.board[r][c][0] == "w":
                self.selected = (r, c)
                self.valid_moves = [m for m in get_valid_moves(self.board, "w", self.move_log) if m[0] == r and m[1] == c]
        else:
            move = (self.selected[0], self.selected[1], r, c)
            if move in self.valid_moves:
                self.move_log.append((move, self.board[move[0]][move[1]]))
                self.board = make_move(self.board, move)
                move_made = True
                

                # --- Chọn AI ---
                AI_TYPE = "hybrid"  # "random", "minimax", hoặc "hybrid"
                ai_move = None
                if not is_checkmate(self.board, "b", self.move_log) and not is_stalemate(self.board, "b", self.move_log):
                    if AI_TYPE == "random":
                        ai_move = random_ai(self.board, "b", self.move_log)
                    elif AI_TYPE == "minimax":
                        ai_move = minimax_ai(self.board, "b", self.move_log, depth=2)
                    elif AI_TYPE == "hybrid":
                        ai_move = ai_hybrid(self.board, "b", self.move_log, depth=2, top_n=3)
                    if ai_move:
                        self.move_log.append((ai_move, self.board[ai_move[0]][ai_move[1]]))
                        self.board = make_move(self.board, ai_move)

                # Kiểm tra kết thúc game
                if is_checkmate(self.board, "w", self.move_log): self.game_over, self.winner = True, "b"
                elif is_checkmate(self.board, "b", self.move_log): self.game_over, self.winner = True, "w"
                elif is_stalemate(self.board, "w", self.move_log) or is_stalemate(self.board, "b", self.move_log): 
                    self.game_over, self.winner = True, "draw"
            
            self.selected, self.valid_moves = None, []
        
        # Cập nhật lại hình ảnh quân cờ sau mỗi nước đi
        if move_made or self.selected is None:
            self.update_sprites()

if __name__ == "__main__":
    ChessGame()
    arcade.run()