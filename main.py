"""
Main entry point for Gomoku AI Game
"""
import sys
import argparse


def main():
    """Main function with command line options"""
    parser = argparse.ArgumentParser(
        description='Gomoku (Cờ Caro) - AI Game Playing Agent',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py              # Run GUI
  python main.py --gui        # Run GUI (explicit)
  python main.py --evaluate   # Run evaluation tests
  python main.py --help       # Show this help message
        """
    )
    
    parser.add_argument(
        '--gui',
        action='store_true',
        help='Launch the graphical user interface (default)'
    )
    
    parser.add_argument(
        '--evaluate',
        action='store_true',
        help='Run agent evaluation tests'
    )
    
    parser.add_argument(
        '--games',
        type=int,
        default=50,
        help='Number of games to play in evaluation (default: 50)'
    )
    
    args = parser.parse_args()
    
    # If no arguments, default to GUI
    if not args.evaluate:
        args.gui = True
    
    if args.gui:
        print("Starting Gomoku GUI...")
        from gui import main as gui_main
        gui_main()
    
    elif args.evaluate:
        print(f"Running evaluation with {args.games} games per matchup...")
        from evaluate import Evaluator
        from agents import MinimaxAgent, MLAgent, RandomAgent
        
        evaluator = Evaluator(board_size=15)
        
        print("\n" + "="*70)
        print(" "*15 + "GOMOKU AGENT EVALUATION")
        print("="*70)
        
        # Test 1: Minimax vs Random
        print("\nTest 1: Minimax Agent vs Random Agent")
        print("-"*70)
        minimax = MinimaxAgent(1, depth=2)
        random_agent = RandomAgent(-1)
        
        m_wins, r_wins, draws = evaluator.evaluate_agents(
            minimax, random_agent, num_games=args.games, verbose=True
        )
        
        minimax_rate = m_wins / args.games * 100
        print(f"\n{'✓ PASSED' if minimax_rate >= 90 else '✗ FAILED'}: "
              f"Minimax win rate = {minimax_rate:.1f}%")
        
        # Test 2: ML vs Random
        print("\n" + "="*70)
        print("\nTest 2: ML Agent vs Random Agent")
        print("-"*70)
        ml_agent = MLAgent(1)
        random_agent2 = RandomAgent(-1)
        
        ml_wins, r_wins2, draws2 = evaluator.evaluate_agents(
            ml_agent, random_agent2, num_games=args.games, verbose=True
        )
        
        ml_rate = ml_wins / args.games * 100
        print(f"\n{'✓ PASSED' if ml_rate >= 60 else '✗ FAILED'}: "
              f"ML Agent win rate = {ml_rate:.1f}%")
        
        # Summary
        print("\n" + "="*70)
        print(" "*25 + "SUMMARY")
        print("="*70)
        print(f"Minimax vs Random: {minimax_rate:.1f}% - "
              f"{'PASSED ✓' if minimax_rate >= 90 else 'FAILED ✗'}")
        print(f"ML Agent vs Random: {ml_rate:.1f}% - "
              f"{'PASSED ✓' if ml_rate >= 60 else 'FAILED ✗'}")
        print("="*70 + "\n")


if __name__ == "__main__":
    main()

