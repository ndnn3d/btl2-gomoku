"""
Game Playing Agents
- Random Agent
- Minimax Agent with Alpha-Beta Pruning
- Machine Learning Agent
"""
import random
import numpy as np
from typing import Tuple, Optional, List
from game import GomokuGame
import time


class Agent:
    """Base class for all agents"""
    
    def __init__(self, player: int):
        self.player = player
        self.name = "Base Agent"
    
    def get_move(self, game: GomokuGame) -> Tuple[int, int]:
        """Get the next move"""
        raise NotImplementedError


class RandomAgent(Agent):
    """Agent that plays randomly"""
    
    def __init__(self, player: int):
        super().__init__(player)
        self.name = "Random Agent"
    
    def get_move(self, game: GomokuGame) -> Tuple[int, int]:
        """Get a random valid move"""
        valid_moves = game.get_valid_moves()
        if not valid_moves:
            return None
        return random.choice(valid_moves)


class MinimaxAgent(Agent):
    """Agent using Minimax with Alpha-Beta Pruning"""
    
    def __init__(self, player: int, depth: int = 3):
        super().__init__(player)
        self.name = f"Minimax Agent (depth={depth})"
        self.depth = depth
        self.nodes_explored = 0
    
    def get_move(self, game: GomokuGame) -> Tuple[int, int]:
        """Get the best move using Minimax with Alpha-Beta pruning"""
        self.player = game.current_player
        self.nodes_explored = 0
        start_time = time.time()
        
        # Use smart moves for efficiency
        possible_moves = game.get_smart_moves(radius=1)
        
        if not possible_moves:
            return None
        
        if len(possible_moves) == 1:
            return possible_moves[0]
        
        best_move = None
        best_score = float('-inf')
        alpha = float('-inf')
        beta = float('inf')
        
        # Try each possible move
        for move in possible_moves:
            # Make move
            game_copy = game.clone()
            game_copy.make_move(move[0], move[1])
            
            # Evaluate with minimax
            score = self._minimax(game_copy, self.depth - 1, alpha, beta, False)
            
            # Update best move
            if score > best_score:
                best_score = score
                best_move = move
            
            alpha = max(alpha, best_score)
        
        elapsed_time = time.time() - start_time
        print(f"Minimax explored {self.nodes_explored} nodes in {elapsed_time:.2f}s")
        
        return best_move
    
    def _minimax(self, game: GomokuGame, depth: int, alpha: float, beta: float, 
                 is_maximizing: bool) -> float:
        """
        Minimax algorithm with alpha-beta pruning
        """
        self.nodes_explored += 1
        
        # Terminal conditions
        if game.game_over:
            if game.winner == self.player:
                return 100000 + depth  # Prefer faster wins
            elif game.winner == -self.player:
                return -100000 - depth  # Avoid faster losses
            else:
                return 0  # Draw
        
        if depth == 0:
            return self._evaluate_board(game)
        
        # Get possible moves
        possible_moves = game.get_smart_moves(radius=1)
        
        if not possible_moves:
            return 0
        
        if is_maximizing:
            max_eval = float('-inf')
            for move in possible_moves:
                game_copy = game.clone()
                game_copy.make_move(move[0], move[1])
                eval_score = self._minimax(game_copy, depth - 1, alpha, beta, False)
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break  # Beta cutoff
            return max_eval
        else:
            min_eval = float('inf')
            for move in possible_moves:
                game_copy = game.clone()
                game_copy.make_move(move[0], move[1])
                eval_score = self._minimax(game_copy, depth - 1, alpha, beta, True)
                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break  # Alpha cutoff
            return min_eval
    
    def _evaluate_board(self, game: GomokuGame) -> float:
        """Evaluate the current board position from self.player's perspective"""
        return game.evaluate_position(self.player)


class MLAgent(Agent):
    """
    Machine Learning Agent using Neural Network
    Uses pattern recognition and learned evaluation
    """
    
    def __init__(self, player: int, model_path: Optional[str] = None):
        super().__init__(player)
        self.name = "ML Agent"
        self.model = None
        self.model_path = model_path
        
        # Pattern-based evaluation weights (will be learned)
        self.patterns = {
            'five': 100000,
            'open_four': 50000,
            'four': 10000,
            'open_three': 5000,
            'three': 1000,
            'open_two': 500,
            'two': 100,
        }
    
    def get_move(self, game: GomokuGame) -> Tuple[int, int]:
        """Get move using ML-based evaluation"""
        possible_moves = game.get_smart_moves(radius=1)
        
        if not possible_moves:
            return None
        
        if len(possible_moves) == 1:
            return possible_moves[0]
        
        # Evaluate each move
        best_move = None
        best_score = float('-inf')
        
        for move in possible_moves:
            score = self._evaluate_move(game, move)
            if score > best_score:
                best_score = score
                best_move = move
        
        return best_move
    
    def _evaluate_move(self, game: GomokuGame, move: Tuple[int, int]) -> float:
        """Evaluate a single move using pattern recognition"""
        row, col = move
        score = 0
        
        # Simulate the move
        game_copy = game.clone()
        game_copy.make_move(row, col)
        
        # Check if this move wins
        if game_copy.game_over and game_copy.winner == self.player:
            return float('inf')
        
        # Evaluate patterns for our player
        score += self._count_patterns(game_copy.board, row, col, self.player)
        
        # Check opponent's threats
        # Simulate opponent's best response
        opponent_threats = self._find_threats(game_copy, -self.player)
        score -= opponent_threats * 0.8
        
        # Add some randomness for exploration
        score += random.random() * 10
        
        return score
    
    def _count_patterns(self, board: np.ndarray, row: int, col: int, player: int) -> float:
        """Count and score patterns around the move"""
        score = 0
        board_size = board.shape[0]
        
        # Check 4 directions
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        
        for dr, dc in directions:
            # Count consecutive pieces in this direction
            count = 1
            open_ends = 0
            
            # Check positive direction
            r, c = row + dr, col + dc
            while (0 <= r < board_size and 0 <= c < board_size and 
                   board[r][c] == player):
                count += 1
                r += dr
                c += dc
            if 0 <= r < board_size and 0 <= c < board_size and board[r][c] == 0:
                open_ends += 1
            
            # Check negative direction
            r, c = row - dr, col - dc
            while (0 <= r < board_size and 0 <= c < board_size and 
                   board[r][c] == player):
                count += 1
                r -= dr
                c -= dc
            if 0 <= r < board_size and 0 <= c < board_size and board[r][c] == 0:
                open_ends += 1
            
            # Score based on pattern
            if count >= 5:
                score += self.patterns['five']
            elif count == 4:
                if open_ends == 2:
                    score += self.patterns['open_four']
                else:
                    score += self.patterns['four']
            elif count == 3:
                if open_ends == 2:
                    score += self.patterns['open_three']
                else:
                    score += self.patterns['three']
            elif count == 2:
                if open_ends == 2:
                    score += self.patterns['open_two']
                else:
                    score += self.patterns['two']
        
        return score
    
    def _find_threats(self, game: GomokuGame, player: int) -> float:
        """Find and score opponent threats"""
        threat_score = 0
        possible_moves = game.get_smart_moves(radius=1)
        
        for move in possible_moves:
            game_copy = game.clone()
            if game_copy.make_move(move[0], move[1]):
                if game_copy.game_over and game_copy.winner == player:
                    threat_score += 100000  # Winning threat
                else:
                    # Count patterns
                    patterns = self._count_patterns(game_copy.board, move[0], move[1], player)
                    threat_score += patterns * 0.5
        
        return threat_score


class HumanAgent(Agent):
    """Human player (for UI)"""
    
    def __init__(self, player: int):
        super().__init__(player)
        self.name = "Human Player"
        self.next_move = None
    
    def set_move(self, row: int, col: int):
        """Set the next move (called by UI)"""
        self.next_move = (row, col)
    
    def get_move(self, game: GomokuGame) -> Tuple[int, int]:
        """Get the move set by human"""
        move = self.next_move
        self.next_move = None
        return move

