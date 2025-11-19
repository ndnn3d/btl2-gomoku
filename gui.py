"""
Gomoku Game GUI using Pygame
Beautiful and modern UI for playing Gomoku
"""
import pygame
import sys
from game import GomokuGame
from agents import RandomAgent, MinimaxAgent, MLAgent, HumanAgent


# Colors
BACKGROUND = (245, 222, 179)  # Wheat
BOARD_COLOR = (210, 180, 140)  # Tan
LINE_COLOR = (139, 69, 19)     # Saddle Brown
BLACK_STONE = (20, 20, 20)
WHITE_STONE = (245, 245, 245)
GRID_HIGHLIGHT = (255, 200, 100)
TEXT_COLOR = (40, 40, 40)
BUTTON_COLOR = (100, 149, 237)  # Cornflower Blue
BUTTON_HOVER = (65, 105, 225)   # Royal Blue
WIN_HIGHLIGHT = (255, 50, 50)


class GomokuGUI:
    """Gomoku game GUI"""
    
    def __init__(self, board_size: int = 15):
        pygame.init()
        
        self.board_size = board_size
        self.cell_size = 40
        self.margin = 50
        self.info_width = 300
        
        self.width = self.cell_size * (board_size + 1) + self.info_width
        self.height = self.cell_size * (board_size + 1) + self.margin
        
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Gomoku (Cờ Caro) - AI Game Playing")
        
        self.game = GomokuGame(board_size)
        self.font = pygame.font.Font(None, 24)
        self.title_font = pygame.font.Font(None, 32)
        self.small_font = pygame.font.Font(None, 20)
        
        # Game state
        self.selected_cell = None
        self.game_mode = None  # Will be set in menu
        self.player1 = None
        self.player2 = None
        self.current_agent = None
        self.thinking = False
        
        # UI elements
        self.buttons = []
        self.show_menu = True
        
    def run(self):
        """Main game loop"""
        clock = pygame.time.Clock()
        
        while True:
            if self.show_menu:
                self.handle_menu()
            else:
                self.handle_game()
            
            clock.tick(60)
    
    def handle_menu(self):
        """Handle menu screen"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                self.check_menu_buttons(mouse_pos)
        
        self.draw_menu()
        pygame.display.flip()
    
    def handle_game(self):
        """Handle game screen"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.MOUSEBUTTONDOWN and not self.thinking:
                mouse_pos = pygame.mouse.get_pos()
                self.handle_click(mouse_pos)
        
        # AI move
        if not self.game.game_over and not self.thinking:
            current_player = self.game.current_player
            agent = self.player1 if current_player == 1 else self.player2
            
            if agent and not isinstance(agent, HumanAgent):
                self.thinking = True
                self.draw_board()
                pygame.display.flip()
                
                move = agent.get_move(self.game)
                if move:
                    self.game.make_move(move[0], move[1])
                
                self.thinking = False
        
        self.draw_board()
        pygame.display.flip()
    
    def draw_menu(self):
        """Draw the menu screen"""
        self.screen.fill(BACKGROUND)
        
        # Title
        title = self.title_font.render("GOMOKU (Caro)", True, TEXT_COLOR)
        title_rect = title.get_rect(center=(self.width // 2, 50))
        self.screen.blit(title, title_rect)
        
        subtitle = self.font.render("AI Game Playing - Assignment 2", True, TEXT_COLOR)
        subtitle_rect = subtitle.get_rect(center=(self.width // 2, 90))
        self.screen.blit(subtitle, subtitle_rect)
        
        # Menu buttons
        button_width = 300
        button_height = 50
        button_x = (self.width - button_width) // 2
        start_y = 150
        spacing = 70
        
        menu_options = [
            ("Human vs Minimax", "human_minimax"),
            ("Human vs ML Agent", "human_ml"),
            ("Minimax vs Random", "minimax_random"),
            ("ML vs Random", "ml_random"),
            ("Minimax vs ML", "minimax_ml"),
        ]
        
        mouse_pos = pygame.mouse.get_pos()
        
        for i, (text, mode) in enumerate(menu_options):
            button_rect = pygame.Rect(button_x, start_y + i * spacing, 
                                     button_width, button_height)
            
            # Check hover
            color = BUTTON_HOVER if button_rect.collidepoint(mouse_pos) else BUTTON_COLOR
            
            pygame.draw.rect(self.screen, color, button_rect, border_radius=10)
            pygame.draw.rect(self.screen, TEXT_COLOR, button_rect, 2, border_radius=10)
            
            text_surf = self.font.render(text, True, TEXT_COLOR)
            text_rect = text_surf.get_rect(center=button_rect.center)
            self.screen.blit(text_surf, text_rect)
            
            # Store button info
            if i >= len(self.buttons):
                self.buttons.append((button_rect, mode))
    
    def check_menu_buttons(self, mouse_pos):
        """Check if a menu button was clicked"""
        for button_rect, mode in self.buttons:
            if button_rect.collidepoint(mouse_pos):
                self.start_game(mode)
                break
    
    def start_game(self, mode: str):
        """Start a game with the selected mode"""
        self.game.reset()
        self.show_menu = False
        self.game_mode = mode
        
        if mode == "human_minimax":
            self.player1 = HumanAgent(1)
            self.player2 = MinimaxAgent(-1, depth=2)
        elif mode == "human_ml":
            self.player1 = HumanAgent(1)
            self.player2 = MLAgent(-1)
        elif mode == "minimax_random":
            self.player1 = MinimaxAgent(1, depth=2)
            self.player2 = RandomAgent(-1)
        elif mode == "ml_random":
            self.player1 = MLAgent(1)
            self.player2 = RandomAgent(-1)
        elif mode == "minimax_ml":
            self.player1 = MinimaxAgent(1, depth=2)
            self.player2 = MLAgent(-1)
    
    def handle_click(self, mouse_pos):
        """Handle mouse click on the board"""
        x, y = mouse_pos
        
        # Check if click is in board area
        board_start = self.margin
        board_end = board_start + self.cell_size * self.board_size
        
        if board_start <= x <= board_end and board_start <= y <= board_end:
            # Convert to board coordinates
            col = round((x - board_start) / self.cell_size)
            row = round((y - board_start) / self.cell_size)
            
            if 0 <= row < self.board_size and 0 <= col < self.board_size:
                # Check if it's human's turn
                current_player = self.game.current_player
                agent = self.player1 if current_player == 1 else self.player2
                
                if isinstance(agent, HumanAgent):
                    if self.game.make_move(row, col):
                        pass  # Move made successfully
        
        # Check buttons
        self.check_ui_buttons(mouse_pos)
    
    def check_ui_buttons(self, mouse_pos):
        """Check if UI buttons were clicked"""
        # Reset button
        reset_button = pygame.Rect(self.width - self.info_width + 20, 
                                   self.height - 60, 120, 40)
        if reset_button.collidepoint(mouse_pos):
            self.game.reset()
        
        # Menu button
        menu_button = pygame.Rect(self.width - self.info_width + 160, 
                                  self.height - 60, 120, 40)
        if menu_button.collidepoint(mouse_pos):
            self.show_menu = True
            self.buttons = []
    
    def draw_board(self):
        """Draw the game board and pieces"""
        self.screen.fill(BACKGROUND)
        
        board_start = self.margin
        
        # Draw board background
        board_rect = pygame.Rect(board_start - 20, board_start - 20,
                                self.cell_size * self.board_size + 40,
                                self.cell_size * self.board_size + 40)
        pygame.draw.rect(self.screen, BOARD_COLOR, board_rect)
        
        # Draw grid lines
        for i in range(self.board_size):
            # Vertical lines
            start_pos = (board_start + i * self.cell_size, board_start)
            end_pos = (board_start + i * self.cell_size, 
                      board_start + (self.board_size - 1) * self.cell_size)
            pygame.draw.line(self.screen, LINE_COLOR, start_pos, end_pos, 2)
            
            # Horizontal lines
            start_pos = (board_start, board_start + i * self.cell_size)
            end_pos = (board_start + (self.board_size - 1) * self.cell_size,
                      board_start + i * self.cell_size)
            pygame.draw.line(self.screen, LINE_COLOR, start_pos, end_pos, 2)
        
        # Draw star points (decorative)
        star_points = [(3, 3), (3, 11), (7, 7), (11, 3), (11, 11)]
        for row, col in star_points:
            x = board_start + col * self.cell_size
            y = board_start + row * self.cell_size
            pygame.draw.circle(self.screen, LINE_COLOR, (x, y), 5)
        
        # Draw pieces
        for i in range(self.board_size):
            for j in range(self.board_size):
                if self.game.board[i][j] != 0:
                    x = board_start + j * self.cell_size
                    y = board_start + i * self.cell_size
                    color = BLACK_STONE if self.game.board[i][j] == 1 else WHITE_STONE
                    
                    # Draw shadow
                    pygame.draw.circle(self.screen, (100, 100, 100), 
                                     (x + 2, y + 2), self.cell_size // 3)
                    # Draw stone
                    pygame.draw.circle(self.screen, color, (x, y), self.cell_size // 3)
                    # Draw highlight
                    if color == WHITE_STONE:
                        pygame.draw.circle(self.screen, color, (x, y), 
                                         self.cell_size // 3, 2)
        
        # Highlight last move
        if self.game.move_history:
            last_row, last_col, _ = self.game.move_history[-1]
            x = board_start + last_col * self.cell_size
            y = board_start + last_row * self.cell_size
            pygame.draw.circle(self.screen, WIN_HIGHLIGHT, (x, y), 
                             self.cell_size // 3, 3)
        
        # Draw info panel
        self.draw_info_panel()
        
        # Draw game over message
        if self.game.game_over:
            self.draw_game_over()
    
    def draw_info_panel(self):
        """Draw the information panel"""
        panel_x = self.cell_size * self.board_size + self.margin + 20
        
        # Title
        title = self.title_font.render("Game Info", True, TEXT_COLOR)
        self.screen.blit(title, (panel_x, 20))
        
        # Current player
        y_offset = 70
        player_text = "Black (X)" if self.game.current_player == 1 else "White (O)"
        text = self.font.render(f"Current: {player_text}", True, TEXT_COLOR)
        self.screen.blit(text, (panel_x, y_offset))
        
        # Player 1 info
        y_offset += 40
        p1_name = self.player1.name if self.player1 else "None"
        text = self.font.render("Black (X):", True, TEXT_COLOR)
        self.screen.blit(text, (panel_x, y_offset))
        text = self.small_font.render(p1_name, True, TEXT_COLOR)
        self.screen.blit(text, (panel_x, y_offset + 25))
        
        # Player 2 info
        y_offset += 60
        p2_name = self.player2.name if self.player2 else "None"
        text = self.font.render("White (O):", True, TEXT_COLOR)
        self.screen.blit(text, (panel_x, y_offset))
        text = self.small_font.render(p2_name, True, TEXT_COLOR)
        self.screen.blit(text, (panel_x, y_offset + 25))
        
        # Move count
        y_offset += 60
        text = self.font.render(f"Moves: {len(self.game.move_history)}", True, TEXT_COLOR)
        self.screen.blit(text, (panel_x, y_offset))
        
        # Thinking indicator
        if self.thinking:
            y_offset += 40
            text = self.font.render("Thinking...", True, (255, 100, 100))
            self.screen.blit(text, (panel_x, y_offset))
        
        # Buttons
        mouse_pos = pygame.mouse.get_pos()
        
        # Reset button
        reset_button = pygame.Rect(panel_x, self.height - 60, 120, 40)
        color = BUTTON_HOVER if reset_button.collidepoint(mouse_pos) else BUTTON_COLOR
        pygame.draw.rect(self.screen, color, reset_button, border_radius=5)
        pygame.draw.rect(self.screen, TEXT_COLOR, reset_button, 2, border_radius=5)
        text = self.font.render("Reset", True, TEXT_COLOR)
        text_rect = text.get_rect(center=reset_button.center)
        self.screen.blit(text, text_rect)
        
        # Menu button
        menu_button = pygame.Rect(panel_x + 140, self.height - 60, 120, 40)
        color = BUTTON_HOVER if menu_button.collidepoint(mouse_pos) else BUTTON_COLOR
        pygame.draw.rect(self.screen, color, menu_button, border_radius=5)
        pygame.draw.rect(self.screen, TEXT_COLOR, menu_button, 2, border_radius=5)
        text = self.font.render("Menu", True, TEXT_COLOR)
        text_rect = text.get_rect(center=menu_button.center)
        self.screen.blit(text, text_rect)
    
    def draw_game_over(self):
        """Draw game over overlay"""
        # Semi-transparent overlay
        overlay = pygame.Surface((self.width, self.height))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        # Winner message
        if self.game.winner == 1:
            message = "Black (X) Wins!"
        elif self.game.winner == -1:
            message = "White (O) Wins!"
        else:
            message = "Draw!"
        
        text = self.title_font.render(message, True, (255, 255, 0))
        text_rect = text.get_rect(center=(self.width // 2, self.height // 2))
        self.screen.blit(text, text_rect)
        
        # Instructions
        instruction = self.font.render("Click Reset or Menu", True, (255, 255, 255))
        inst_rect = instruction.get_rect(center=(self.width // 2, self.height // 2 + 50))
        self.screen.blit(instruction, inst_rect)


def main():
    """Main function"""
    gui = GomokuGUI(board_size=15)
    gui.run()


if __name__ == "__main__":
    main()

