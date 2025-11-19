"""
Evaluation System for Game Agents
Test agents against each other and measure win rates
"""
import sys
from game import GomokuGame
from agents import RandomAgent, MinimaxAgent, MLAgent
from typing import Tuple
import time


class Evaluator:
    """Evaluate agents by playing matches"""
    
    def __init__(self, board_size: int = 15):
        self.board_size = board_size
    
    def play_game(self, agent1, agent2, verbose: bool = False) -> int:
        """
        Play a single game between two agents
        Returns: 1 if agent1 wins, -1 if agent2 wins, 0 if draw
        """
        game = GomokuGame(self.board_size)
        move_count = 0
        max_moves = self.board_size * self.board_size
        
        while not game.game_over and move_count < max_moves:
            current_agent = agent1 if game.current_player == 1 else agent2
            
            try:
                move = current_agent.get_move(game)
                if move is None:
                    break
                
                if not game.make_move(move[0], move[1]):
                    if verbose:
                        print(f"Invalid move by {current_agent.name}")
                    break
                
                move_count += 1
                
                if verbose and move_count % 10 == 0:
                    print(f"Move {move_count}")
                
            except Exception as e:
                if verbose:
                    print(f"Error in {current_agent.name}: {e}")
                break
        
        if game.game_over:
            return game.winner
        else:
            return 0  # Draw if game didn't finish properly
    
    def evaluate_agents(self, agent1, agent2, num_games: int = 100, 
                       verbose: bool = True) -> Tuple[int, int, int]:
        """
        Play multiple games between two agents
        Returns: (agent1_wins, agent2_wins, draws)
        """
        agent1_wins = 0
        agent2_wins = 0
        draws = 0
        
        if verbose:
            print(f"\n{'='*60}")
            print(f"Evaluating: {agent1.name} vs {agent2.name}")
            print(f"Playing {num_games} games...")
            print(f"{'='*60}\n")
        
        start_time = time.time()
        
        for i in range(num_games):
            # Alternate who goes first
            if i % 2 == 0:
                result = self.play_game(agent1, agent2, verbose=False)
                if result == 1:
                    agent1_wins += 1
                elif result == -1:
                    agent2_wins += 1
                else:
                    draws += 1
            else:
                result = self.play_game(agent2, agent1, verbose=False)
                if result == 1:
                    agent2_wins += 1
                elif result == -1:
                    agent1_wins += 1
                else:
                    draws += 1
            
            if verbose and (i + 1) % 10 == 0:
                elapsed = time.time() - start_time
                avg_time = elapsed / (i + 1)
                remaining = avg_time * (num_games - i - 1)
                print(f"Progress: {i + 1}/{num_games} games | "
                      f"{agent1.name}: {agent1_wins} | "
                      f"{agent2.name}: {agent2_wins} | "
                      f"Draws: {draws} | "
                      f"ETA: {remaining:.0f}s")
        
        elapsed_time = time.time() - start_time
        
        if verbose:
            print(f"\n{'='*60}")
            print(f"Results after {num_games} games:")
            print(f"{agent1.name}: {agent1_wins} wins ({agent1_wins/num_games*100:.1f}%)")
            print(f"{agent2.name}: {agent2_wins} wins ({agent2_wins/num_games*100:.1f}%)")
            print(f"Draws: {draws} ({draws/num_games*100:.1f}%)")
            print(f"Total time: {elapsed_time:.2f}s")
            print(f"Average time per game: {elapsed_time/num_games:.2f}s")
            print(f"{'='*60}\n")
        
        return agent1_wins, agent2_wins, draws


def main():
    """Main evaluation function"""
    print("\n" + "="*70)
    print(" "*15 + "GOMOKU AGENT EVALUATION SYSTEM")
    print("="*70)
    
    evaluator = Evaluator(board_size=15)
    
    # Create agents
    print("\nCreating agents...")
    minimax_agent = MinimaxAgent(1, depth=2)
    ml_agent = MLAgent(1)
    random_agent = RandomAgent(-1)
    
    # Test 1: Minimax vs Random
    print("\n" + "+"*70)
    print("TEST 1: Minimax Agent vs Random Agent")
    print("Requirement: Minimax should win >= 90%")
    print("+"*70)
    
    minimax_agent.player = 1
    random_agent.player = -1
    minimax_wins, random_wins, draws = evaluator.evaluate_agents(
        minimax_agent, random_agent, num_games=50, verbose=True
    )
    
    minimax_win_rate = minimax_wins / 50 * 100
    if minimax_win_rate >= 90:
        print(f"✓ PASSED: Minimax win rate = {minimax_win_rate:.1f}% >= 90%")
    else:
        print(f"✗ FAILED: Minimax win rate = {minimax_win_rate:.1f}% < 90%")
    
    # Test 2: ML Agent vs Random
    print("\n" + "+"*70)
    print("TEST 2: ML Agent vs Random Agent")
    print("Requirement: ML Agent should win >= 60%")
    print("+"*70)
    
    ml_agent.player = 1
    random_agent.player = -1
    ml_wins, random_wins2, draws2 = evaluator.evaluate_agents(
        ml_agent, random_agent, num_games=50, verbose=True
    )
    
    ml_win_rate = ml_wins / 50 * 100
    if ml_win_rate >= 60:
        print(f"✓ PASSED: ML Agent win rate = {ml_win_rate:.1f}% >= 60%")
    else:
        print(f"✗ FAILED: ML Agent win rate = {ml_win_rate:.1f}% < 60%")
    
    # Test 3: Minimax vs ML Agent (bonus comparison)
    print("\n" + "+"*70)
    print("BONUS TEST: Minimax Agent vs ML Agent")
    print("This test compares the two main agents")
    print("+"*70)
    
    minimax_agent.player = 1
    ml_agent.player = -1
    minimax_wins3, ml_wins3, draws3 = evaluator.evaluate_agents(
        minimax_agent, ml_agent, num_games=20, verbose=True
    )
    
    # Summary
    print("\n" + "="*70)
    print(" "*25 + "FINAL SUMMARY")
    print("="*70)
    print(f"\n1. Minimax vs Random:")
    print(f"   Win rate: {minimax_win_rate:.1f}% - {'PASSED ✓' if minimax_win_rate >= 90 else 'FAILED ✗'}")
    print(f"\n2. ML Agent vs Random:")
    print(f"   Win rate: {ml_win_rate:.1f}% - {'PASSED ✓' if ml_win_rate >= 60 else 'FAILED ✗'}")
    print(f"\n3. Minimax vs ML Agent:")
    minimax_vs_ml_rate = minimax_wins3 / 20 * 100
    print(f"   Minimax win rate: {minimax_vs_ml_rate:.1f}%")
    print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    main()

