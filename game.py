"""
Gomoku Game Logic
Cờ Caro 5 ô - Board 15x15
"""
import numpy as np
from typing import List, Tuple, Optional


class GomokuGame:
    """Gomoku game implementation"""
    
    def __init__(self, board_size: int = 15):
        self.board_size = board_size
        self.board = np.zeros((board_size, board_size), dtype=int)
        self.current_player = 1  # 1 for Black, -1 for White
        self.move_history = []
        self.game_over = False
        self.winner = None
        
    def reset(self):
        """Reset the game"""
        self.board = np.zeros((self.board_size, self.board_size), dtype=int)
        self.current_player = 1
        self.move_history = []
        self.game_over = False
        self.winner = None
        
    def get_valid_moves(self) -> List[Tuple[int, int]]:
        """Get all valid moves (empty cells)"""
        if self.game_over:
            return []
        moves = []
        for i in range(self.board_size):
            for j in range(self.board_size):
                if self.board[i][j] == 0:
                    moves.append((i, j))
        return moves
    
    def get_smart_moves(self, radius: int = 2) -> List[Tuple[int, int]]:
        """
        Get valid moves near existing pieces (for optimization)
        Returns moves within radius of any existing piece
        """
        if len(self.move_history) == 0:
            # First move: return center area
            center = self.board_size // 2
            return [(center, center)]
        
        valid_moves = set()
        for i in range(self.board_size):
            for j in range(self.board_size):
                if self.board[i][j] != 0:
                    # Add empty cells around this piece
                    for di in range(-radius, radius + 1):
                        for dj in range(-radius, radius + 1):
                            ni, nj = i + di, j + dj
                            if (0 <= ni < self.board_size and 
                                0 <= nj < self.board_size and 
                                self.board[ni][nj] == 0):
                                valid_moves.add((ni, nj))
        
        return list(valid_moves) if valid_moves else self.get_valid_moves()
    
    def make_move(self, row: int, col: int) -> bool:
        """
        Make a move at the specified position
        Returns True if move was valid, False otherwise
        """
        if self.game_over:
            return False
        
        if not (0 <= row < self.board_size and 0 <= col < self.board_size):
            return False
        
        if self.board[row][col] != 0:
            return False
        
        # Make the move
        self.board[row][col] = self.current_player
        self.move_history.append((row, col, self.current_player))
        
        # Check for win
        if self.check_win(row, col):
            self.game_over = True
            self.winner = self.current_player
        # Check for draw
        elif len(self.get_valid_moves()) == 0:
            self.game_over = True
            self.winner = 0
        else:
            # Switch player
            self.current_player = -self.current_player
        
        return True
    
    def check_win(self, row: int, col: int) -> bool:
        """Check if the last move at (row, col) resulted in a win"""
        player = self.board[row][col]
        
        # Check all 4 directions: horizontal, vertical, diagonal, anti-diagonal
        directions = [
            (0, 1),   # horizontal
            (1, 0),   # vertical
            (1, 1),   # diagonal
            (1, -1)   # anti-diagonal
        ]
        
        for dr, dc in directions:
            count = 1  # Count the current piece
            
            # Check positive direction
            r, c = row + dr, col + dc
            while (0 <= r < self.board_size and 
                   0 <= c < self.board_size and 
                   self.board[r][c] == player):
                count += 1
                r += dr
                c += dc
            
            # Check negative direction
            r, c = row - dr, col - dc
            while (0 <= r < self.board_size and 
                   0 <= c < self.board_size and 
                   self.board[r][c] == player):
                count += 1
                r -= dr
                c -= dc
            
            if count >= 5:
                return True
        
        return False
    
    def get_board_copy(self) -> np.ndarray:
        """Get a copy of the board"""
        return self.board.copy()
    
    def clone(self) -> 'GomokuGame':
        """Create a deep copy of the game state"""
        new_game = GomokuGame(self.board_size)
        new_game.board = self.board.copy()
        new_game.current_player = self.current_player
        new_game.move_history = self.move_history.copy()
        new_game.game_over = self.game_over
        new_game.winner = self.winner
        return new_game
    
    def undo_move(self):
        """Undo the last move"""
        if not self.move_history:
            return
        
        row, col, player = self.move_history.pop()
        self.board[row][col] = 0
        self.current_player = player
        self.game_over = False
        self.winner = None
    
    def evaluate_position(self, player: int) -> float:
        """
        Đánh giá toàn bàn cờ cho 'player'.
        Điểm dương: tốt cho player.
        Điểm âm: tốt cho đối thủ.
        """
        score = 0
        dirs = [(0, 1), (1, 0), (1, 1), (1, -1)]  # ngang, dọc, chéo, chéo ngược
        
        for i in range(self.board_size):
            for j in range(self.board_size):
                for dr, dc in dirs:
                    end_i = i + 4 * dr
                    end_j = j + 4 * dc
                    # Chỉ xét các đoạn 5 ô nằm trọn trong bàn
                    if not (0 <= end_i < self.board_size and 0 <= end_j < self.board_size):
                        continue
                    
                    line = [self.board[i + k * dr][j + k * dc] for k in range(5)]
                    score += self._score_line(line, player)
        
        return score

    def _score_line(self, line: list, player: int) -> float:
        """
        Cho điểm một đoạn 5 ô.
        """
        player_count = line.count(player)
        opp_count = line.count(-player)
        empty_count = line.count(0)
        
        # Nếu cả 2 bên đều có quân trong đoạn này → không ai tạo được 5 liên tiếp ở đây
        if player_count > 0 and opp_count > 0:
            return 0
        
        s = 0
        
        # Điểm cho player
        if player_count == 5:
            s += 100000
        elif player_count == 4 and empty_count == 1:
            s += 50000
        elif player_count == 3 and empty_count == 2:
            s += 5000
        elif player_count == 2 and empty_count == 3:
            s += 500
        elif player_count == 1 and empty_count == 4:
            s += 50
        
        # Đe doạ từ đối thủ (trừ điểm mạnh hơn để Minimax ưu tiên chặn)
        if opp_count == 5:
            s -= 100000
        elif opp_count == 4 and empty_count == 1:
            s -= 80000
        elif opp_count == 3 and empty_count == 2:
            s -= 6000
        elif opp_count == 2 and empty_count == 3:
            s -= 400
        
        return s
    
    def __str__(self) -> str:
        """String representation of the board"""
        result = "  "
        for i in range(self.board_size):
            result += f"{i:2d} "
        result += "\n"
        
        for i in range(self.board_size):
            result += f"{i:2d} "
            for j in range(self.board_size):
                if self.board[i][j] == 1:
                    result += "X  "
                elif self.board[i][j] == -1:
                    result += "O  "
                else:
                    result += ".  "
            result += "\n"
        
        return result

