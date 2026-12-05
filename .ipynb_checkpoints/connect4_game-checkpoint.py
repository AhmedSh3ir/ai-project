"""
Connect 4 Game with Minimax AI Algorithm
AI Course Project - Adversarial Search
2025/2026

This module implements a Connect 4 game where a human player can compete against
an AI agent using the Minimax algorithm for optimal move selection.
"""

import copy
import math
from typing import List, Tuple, Optional, Union


class Connect4Board:
    """
    Represents the Connect 4 game board and handles game logic.
    
    The board is represented as a 6x7 grid (6 rows, 7 columns) where:
    - 0 represents empty cell
    - 1 represents player 1 (human)
    - 2 represents player 2 (AI)
    """
    
    def __init__(self, rows: int = 6, cols: int = 7):
        """
        Initialize the Connect 4 board.
        
        Args:
            rows (int): Number of rows (default 6)
            cols (int): Number of columns (default 7)
        """
        self.rows = rows
        self.cols = cols
        self.board = [[0 for _ in range(cols)] for _ in range(rows)]
        self.last_move = None
    
    def display_board(self) -> None:
        """Display the current state of the board."""
        print("\n  " + "   ".join([str(i+1) for i in range(self.cols)]))
        print("  " + "━━━━" * self.cols)
        
        for row in self.board:
            print("│", end="")
            for cell in row:
                if cell == 0:
                    print("   ", end="│")
                elif cell == 1:
                    print(" ● ", end="│")  # Human player
                else:
                    print(" ◯ ", end="│")  # AI player
            print()
        print("  " + "━━━━" * self.cols)
    
    def is_valid_move(self, col: int) -> bool:
        """
        Check if a move in the specified column is valid.
        
        Args:
            col (int): Column number (0-indexed)
            
        Returns:
            bool: True if move is valid, False otherwise
        """
        if col < 0 or col >= self.cols:
            return False
        return self.board[0][col] == 0
    
    def make_move(self, col: int, player: int) -> bool:
        """
        Make a move by dropping a piece in the specified column.
        
        Args:
            col (int): Column number (0-indexed)
            player (int): Player number (1 or 2)
            
        Returns:
            bool: True if move was successful, False otherwise
        """
        if not self.is_valid_move(col):
            return False
        
        # Drop the piece to the lowest available row in the column
        for row in range(self.rows - 1, -1, -1):
            if self.board[row][col] == 0:
                self.board[row][col] = player
                self.last_move = (row, col)
                return True
        
        return False
    
    def undo_move(self, col: int) -> bool:
        """
        Undo the last move in the specified column.
        
        Args:
            col (int): Column number (0-indexed)
            
        Returns:
            bool: True if undo was successful, False otherwise
        """
        # Find the topmost piece in the column and remove it
        for row in range(self.rows):
            if self.board[row][col] != 0:
                self.board[row][col] = 0
                return True
        return False
    
    def get_valid_moves(self) -> List[int]:
        """
        Get list of valid column indices for moves.
        
        Returns:
            List[int]: List of valid column indices
        """
        return [col for col in range(self.cols) if self.is_valid_move(col)]
    
    def check_winner(self) -> int:
        """
        Check if there's a winner on the board.
        
        Returns:
            int: 0 if no winner, 1 if player 1 wins, 2 if player 2 wins
        """
        # Check horizontal, vertical, and diagonal connections
        for row in range(self.rows):
            for col in range(self.cols):
                if self.board[row][col] != 0:
                    player = self.board[row][col]
                    
                    # Check horizontal (right)
                    if col + 3 < self.cols:
                        if all(self.board[row][col + i] == player for i in range(4)):
                            return player
                    
                    # Check vertical (down)
                    if row + 3 < self.rows:
                        if all(self.board[row + i][col] == player for i in range(4)):
                            return player
                    
                    # Check diagonal (down-right)
                    if row + 3 < self.rows and col + 3 < self.cols:
                        if all(self.board[row + i][col + i] == player for i in range(4)):
                            return player
                    
                    # Check diagonal (down-left)
                    if row + 3 < self.rows and col - 3 >= 0:
                        if all(self.board[row + i][col - i] == player for i in range(4)):
                            return player
        
        return 0
    
    def is_board_full(self) -> bool:
        """
        Check if the board is completely full.
        
        Returns:
            bool: True if board is full, False otherwise
        """
        return all(self.board[0][col] != 0 for col in range(self.cols))
    
    def is_game_over(self) -> bool:
        """
        Check if the game is over (winner found or board full).
        
        Returns:
            bool: True if game is over, False otherwise
        """
        return self.check_winner() != 0 or self.is_board_full()
    
    def get_board_copy(self) -> List[List[int]]:
        """
        Get a deep copy of the current board state.
        
        Returns:
            List[List[int]]: Copy of the board
        """
        return copy.deepcopy(self.board)


class MinimaxAI:
    """
    Implements the Minimax algorithm for Connect 4 AI decision making.
    
    The AI uses the Minimax algorithm with alpha-beta pruning for optimal
    move selection in adversarial gameplay.
    """
    
    def __init__(self, depth: int = 5, player: int = 2):
        """
        Initialize the Minimax AI.
        
        Args:
            depth (int): Maximum search depth
            player (int): AI player number (default 2)
        """
        self.depth = depth
        self.player = player
        self.opponent = 1 if player == 2 else 2
    
    def evaluate_window(self, window: List[int], player: int) -> int:
        """
        Evaluate a window of 4 positions for scoring.
        
        Args:
            window (List[int]): List of 4 board positions
            player (int): Player to evaluate for
            
        Returns:
            int: Score for the window
        """
        score = 0
        opponent = 1 if player == 2 else 2
        
        player_count = window.count(player)
        opponent_count = window.count(opponent)
        empty_count = window.count(0)
        
        # Scoring based on piece count in window
        if player_count == 4:
            score += 100
        elif player_count == 3 and empty_count == 1:
            score += 10
        elif player_count == 2 and empty_count == 2:
            score += 2
        
        # Penalty for opponent advantages
        if opponent_count == 3 and empty_count == 1:
            score -= 80
        elif opponent_count == 2 and empty_count == 2:
            score -= 5
        
        return score
    
    def evaluate_board(self, board: Connect4Board, player: int) -> int:
        """
        Evaluate the current board state for a player.
        
        Args:
            board (Connect4Board): The game board
            player (int): Player to evaluate for
            
        Returns:
            int: Board evaluation score
        """
        score = 0
        
        # Check winner
        winner = board.check_winner()
        if winner == player:
            return 10000
        elif winner != 0:
            return -10000
        
        # Center column preference
        center_col = board.cols // 2
        center_count = sum(1 for row in range(board.rows) if board.board[row][center_col] == player)
        score += center_count * 3
        
        # Horizontal evaluation
        for row in range(board.rows):
            for col in range(board.cols - 3):
                window = [board.board[row][col + i] for i in range(4)]
                score += self.evaluate_window(window, player)
        
        # Vertical evaluation
        for row in range(board.rows - 3):
            for col in range(board.cols):
                window = [board.board[row + i][col] for i in range(4)]
                score += self.evaluate_window(window, player)
        
        # Diagonal evaluation (positive slope)
        for row in range(board.rows - 3):
            for col in range(board.cols - 3):
                window = [board.board[row + i][col + i] for i in range(4)]
                score += self.evaluate_window(window, player)
        
        # Diagonal evaluation (negative slope)
        for row in range(board.rows - 3):
            for col in range(3, board.cols):
                window = [board.board[row + i][col - i] for i in range(4)]
                score += self.evaluate_window(window, player)
        
        return score
    
    def minimax(self, board: Connect4Board, depth: int, alpha: float, 
                beta: float, maximizing_player: bool) -> Tuple[int, int]:
        """
        Minimax algorithm with alpha-beta pruning.
        
        Args:
            board (Connect4Board): The game board
            depth (int): Current search depth
            alpha (float): Alpha value for pruning
            beta (float): Beta value for pruning
            maximizing_player (bool): True if maximizing, False if minimizing
            
        Returns:
            Tuple[int, int]: (best_score, best_column)
        """
        valid_moves = board.get_valid_moves()
        is_terminal = board.is_game_over()
        
        if depth == 0 or is_terminal:
            if is_terminal:
                winner = board.check_winner()
                if winner == self.player:
                    return (10000, None)
                elif winner == self.opponent:
                    return (-10000, None)
                else:  # Draw
                    return (0, None)
            else:
                return (self.evaluate_board(board, self.player), None)
        
        if maximizing_player:
            max_eval = -math.inf
            best_col = valid_moves[0] if valid_moves else None
            
            for col in valid_moves:
                board.make_move(col, self.player)
                eval_score, _ = self.minimax(board, depth - 1, alpha, beta, False)
                board.undo_move(col)
                
                if eval_score > max_eval:
                    max_eval = eval_score
                    best_col = col
                
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break  # Alpha-beta pruning
            
            return (max_eval, best_col)
        else:
            min_eval = math.inf
            best_col = valid_moves[0] if valid_moves else None
            
            for col in valid_moves:
                board.make_move(col, self.opponent)
                eval_score, _ = self.minimax(board, depth - 1, alpha, beta, True)
                board.undo_move(col)
                
                if eval_score < min_eval:
                    min_eval = eval_score
                    best_col = col
                
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break  # Alpha-beta pruning
            
            return (min_eval, best_col)
    
    def get_best_move(self, board: Connect4Board) -> int:
        """
        Get the best move for the AI using Minimax algorithm.
        
        Args:
            board (Connect4Board): The current game board
            
        Returns:
            int: Best column to play (0-indexed)
        """
        _, best_col = self.minimax(board, self.depth, -math.inf, math.inf, True)
        return best_col


class Connect4Game:
    """
    Main game controller that manages the Connect 4 gameplay.
    
    Handles game flow, player interactions, and coordinates between
    the board, AI, and user interface.
    """
    
    def __init__(self, ai_difficulty: int = 5):
        """
        Initialize the Connect 4 game.
        
        Args:
            ai_difficulty (int): AI search depth (higher = more difficult)
        """
        self.board = Connect4Board()
        self.ai = MinimaxAI(depth=ai_difficulty, player=2)
        self.current_player = 1  # Human starts first
        self.game_mode = None
    
    def display_menu(self) -> None:
        """Display the main game menu."""
        print("\n" + "="*50)
        print("🔴 CONNECT 4 - AI ADVERSARIAL SEARCH PROJECT 🟡")
        print("="*50)
        print("Choose game mode:")
        print("1. Human vs AI")
        print("2. Human vs Human")
        print("3. AI vs AI (Demo)")
        print("4. Exit")
        print("="*50)
    
    def get_user_input(self, prompt: str, valid_range: range = None) -> int:
        """
        Get validated user input.
        
        Args:
            prompt (str): Input prompt message
            valid_range (range): Valid range for input
            
        Returns:
            int: Validated user input
        """
        while True:
            try:
                user_input = input(prompt).strip()
                value = int(user_input)
                
                if valid_range and value not in valid_range:
                    print(f"Please enter a number between {valid_range.start} and {valid_range.stop - 1}")
                    continue
                
                return value
            except ValueError:
                print("Invalid input! Please enter a valid number.")
            except KeyboardInterrupt:
                print("\nGame interrupted by user.")
                exit()
    
    def get_human_move(self) -> int:
        """
        Get a valid move from human player.
        
        Returns:
            int: Column number (0-indexed)
        """
        while True:
            try:
                self.board.display_board()
                print(f"\nPlayer {self.current_player}'s turn")
                col = self.get_user_input(
                    "Enter column number (1-7): ", 
                    range(1, self.board.cols + 1)
                ) - 1  # Convert to 0-indexed
                
                if self.board.is_valid_move(col):
                    return col
                else:
                    print("That column is full! Please choose another column.")
            except KeyboardInterrupt:
                print("\nGame interrupted by user.")
                return None
    
    def play_human_vs_ai(self) -> None:
        """Play Human vs AI game mode."""
        print("\n🎮 Human vs AI Mode")
        print("You are Player 1 (●), AI is Player 2 (◯)")
        
        while not self.board.is_game_over():
            if self.current_player == 1:  # Human turn
                move = self.get_human_move()
                if move is None:  # Game interrupted
                    return
                self.board.make_move(move, self.current_player)
                print(f"Human plays column {move + 1}")
            else:  # AI turn
                print("\n🤖 AI is thinking...")
                move = self.ai.get_best_move(self.board)
                self.board.make_move(move, self.current_player)
                print(f"AI plays column {move + 1}")
            
            # Switch players
            self.current_player = 2 if self.current_player == 1 else 1
        
        self.display_game_result()
    
    def play_human_vs_human(self) -> None:
        """Play Human vs Human game mode."""
        print("\n👥 Human vs Human Mode")
        print("Player 1 is (●), Player 2 is (◯)")
        
        while not self.board.is_game_over():
            move = self.get_human_move()
            if move is None:  # Game interrupted
                return
            self.board.make_move(move, self.current_player)
            print(f"Player {self.current_player} plays column {move + 1}")
            
            # Switch players
            self.current_player = 2 if self.current_player == 1 else 1
        
        self.display_game_result()
    
    def play_ai_vs_ai(self) -> None:
        """Play AI vs AI demo mode."""
        print("\n🤖 AI vs AI Demo Mode")
        print("AI 1 is (●), AI 2 is (◯)")
        
        ai1 = MinimaxAI(depth=4, player=1)
        ai2 = MinimaxAI(depth=4, player=2)
        
        move_count = 0
        while not self.board.is_game_over():
            move_count += 1
            print(f"\nMove {move_count}:")
            
            if self.current_player == 1:
                print("AI 1 is thinking...")
                move = ai1.get_best_move(self.board)
                self.board.make_move(move, self.current_player)
                print(f"AI 1 plays column {move + 1}")
            else:
                print("AI 2 is thinking...")
                move = ai2.get_best_move(self.board)
                self.board.make_move(move, self.current_player)
                print(f"AI 2 plays column {move + 1}")
            
            self.board.display_board()
            
            # Switch players
            self.current_player = 2 if self.current_player == 1 else 1
            
            # Pause for better viewing
            input("Press Enter to continue...")
        
        self.display_game_result()
    
    def display_game_result(self) -> None:
        """Display the final game result."""
        self.board.display_board()
        
        winner = self.board.check_winner()
        if winner == 0:
            print("\n🤝 Game ended in a draw!")
        else:
            print(f"\n🎉 Player {winner} wins!")
            if self.game_mode == 1:  # Human vs AI
                if winner == 1:
                    print("🏆 Congratulations! You beat the AI!")
                else:
                    print("🤖 AI wins! Better luck next time!")
        
        print("="*50)
    
    def reset_game(self) -> None:
        """Reset the game for a new round."""
        self.board = Connect4Board()
        self.current_player = 1
    
    def run(self) -> None:
        """Main game loop."""
        print("Welcome to Connect 4 with AI!")
        
        while True:
            self.display_menu()
            
            choice = self.get_user_input("Enter your choice (1-4): ", range(1, 5))
            
            if choice == 1:
                self.game_mode = 1
                self.reset_game()
                self.play_human_vs_ai()
            elif choice == 2:
                self.game_mode = 2
                self.reset_game()
                self.play_human_vs_human()
            elif choice == 3:
                self.game_mode = 3
                self.reset_game()
                self.play_ai_vs_ai()
            elif choice == 4:
                print("Thanks for playing Connect 4! 👋")
                break
            
            # Ask if player wants to play again
            play_again = input("\nWould you like to play another game? (y/n): ").lower().strip()
            if play_again not in ['y', 'yes']:
                print("Thanks for playing Connect 4! 👋")
                break


if __name__ == "__main__":
    # Run the Connect 4 game
    game = Connect4Game()
    game.run()