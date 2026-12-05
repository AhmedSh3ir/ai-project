"""
Connect 4 GUI Game with Minimax AI Algorithm
AI Course Project - Adversarial Search (Bonus GUI Implementation)
2025/2026

This module implements a graphical user interface for Connect 4 game
using tkinter, featuring the same Minimax AI algorithm.
"""

import tkinter as tk
from tkinter import messagebox, ttk
import threading
import time
from connect4_game import Connect4Board, MinimaxAI


class Connect4GUI:
    """
    Graphical User Interface for Connect 4 game using tkinter.
    
    Provides an interactive GUI where players can click to drop pieces
    and compete against an AI using the Minimax algorithm.
    """
    
    def __init__(self):
        """Initialize the Connect 4 GUI application."""
        self.root = tk.Tk()
        self.root.title("Connect 4 - AI Adversarial Search Project")
        self.root.geometry("800x700")
        self.root.configure(bg='#2C3E50')
        self.root.resizable(False, False)
        
        # Game components
        self.board = Connect4Board()
        self.ai = MinimaxAI(depth=5, player=2)
        self.current_player = 1
        self.game_active = False
        self.ai_thinking = False
        
        # GUI components
        self.canvas = None
        self.buttons = []
        self.status_label = None
        self.cell_size = 80
        self.piece_radius = 30
        
        # Colors
        self.colors = {
            'board': '#3498DB',
            'empty': '#ECF0F1',
            'player1': '#E74C3C',  # Red for human
            'player2': '#F39C12',  # Orange for AI
            'background': '#2C3E50',
            'button': '#34495E',
            'text': '#ECF0F1'
        }
        
        self.setup_gui()
    
    def setup_gui(self) -> None:
        """Set up the GUI components."""
        # Title
        title_label = tk.Label(
            self.root,
            text="🔴 CONNECT 4 - AI ADVERSARIAL SEARCH 🟡",
            font=('Arial', 16, 'bold'),
            bg=self.colors['background'],
            fg=self.colors['text']
        )
        title_label.pack(pady=10)
        
        # Control frame
        control_frame = tk.Frame(self.root, bg=self.colors['background'])
        control_frame.pack(pady=5)
        
        # Game mode selection
        mode_frame = tk.Frame(control_frame, bg=self.colors['background'])
        mode_frame.pack(side=tk.LEFT, padx=10)
        
        tk.Label(
            mode_frame,
            text="Game Mode:",
            font=('Arial', 12),
            bg=self.colors['background'],
            fg=self.colors['text']
        ).pack()
        
        self.mode_var = tk.StringVar(value="Human vs AI")
        mode_combo = ttk.Combobox(
            mode_frame,
            textvariable=self.mode_var,
            values=["Human vs AI", "Human vs Human"],
            state="readonly",
            font=('Arial', 10),
            width=15
        )
        mode_combo.pack()
        mode_combo.bind('<<ComboboxSelected>>', self.on_mode_change)
        
        # Difficulty selection
        difficulty_frame = tk.Frame(control_frame, bg=self.colors['background'])
        difficulty_frame.pack(side=tk.LEFT, padx=10)
        
        tk.Label(
            difficulty_frame,
            text="AI Difficulty:",
            font=('Arial', 12),
            bg=self.colors['background'],
            fg=self.colors['text']
        ).pack()
        
        self.difficulty_var = tk.StringVar(value="Medium")
        difficulty_combo = ttk.Combobox(
            difficulty_frame,
            textvariable=self.difficulty_var,
            values=["Easy", "Medium", "Hard", "Expert"],
            state="readonly",
            font=('Arial', 10),
            width=10
        )
        difficulty_combo.pack()
        difficulty_combo.bind('<<ComboboxSelected>>', self.on_difficulty_change)
        
        # Control buttons
        button_frame = tk.Frame(control_frame, bg=self.colors['background'])
        button_frame.pack(side=tk.LEFT, padx=20)
        
        self.new_game_btn = tk.Button(
            button_frame,
            text="New Game",
            command=self.new_game,
            font=('Arial', 12, 'bold'),
            bg=self.colors['button'],
            fg=self.colors['text'],
            relief=tk.RAISED,
            width=10
        )
        self.new_game_btn.pack(side=tk.LEFT, padx=5)
        
        self.hint_btn = tk.Button(
            button_frame,
            text="Hint",
            command=self.show_hint,
            font=('Arial', 12),
            bg=self.colors['button'],
            fg=self.colors['text'],
            relief=tk.RAISED,
            width=8
        )
        self.hint_btn.pack(side=tk.LEFT, padx=5)
        
        # Status label
        self.status_label = tk.Label(
            self.root,
            text="Click 'New Game' to start!",
            font=('Arial', 14, 'bold'),
            bg=self.colors['background'],
            fg=self.colors['text']
        )
        self.status_label.pack(pady=5)
        
        # Column buttons for moves
        button_frame = tk.Frame(self.root, bg=self.colors['background'])
        button_frame.pack(pady=5)
        
        for col in range(7):
            btn = tk.Button(
                button_frame,
                text=f"↓",
                command=lambda c=col: self.make_human_move(c),
                font=('Arial', 16, 'bold'),
                bg=self.colors['button'],
                fg=self.colors['text'],
                width=4,
                state=tk.DISABLED
            )
            btn.pack(side=tk.LEFT, padx=2)
            self.buttons.append(btn)
        
        # Game board canvas
        canvas_frame = tk.Frame(self.root, bg=self.colors['background'])
        canvas_frame.pack(pady=10)
        
        self.canvas = tk.Canvas(
            canvas_frame,
            width=7 * self.cell_size,
            height=6 * self.cell_size,
            bg=self.colors['board'],
            highlightthickness=2,
            highlightbackground=self.colors['text']
        )
        self.canvas.pack()
        
        # Information panel
        info_frame = tk.Frame(self.root, bg=self.colors['background'])
        info_frame.pack(pady=5)
        
        tk.Label(
            info_frame,
            text="🔴 Human Player    🟡 AI Player",
            font=('Arial', 12),
            bg=self.colors['background'],
            fg=self.colors['text']
        ).pack()
        
        # Draw initial board
        self.draw_board()
    
    def draw_board(self) -> None:
        """Draw the Connect 4 board on the canvas."""
        self.canvas.delete("all")
        
        for row in range(6):
            for col in range(7):
                x1 = col * self.cell_size + 10
                y1 = row * self.cell_size + 10
                x2 = x1 + self.cell_size - 10
                y2 = y1 + self.cell_size - 10
                
                # Draw cell background
                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=self.colors['board'],
                    outline=self.colors['text'],
                    width=2
                )
                
                # Draw piece
                center_x = x1 + (self.cell_size - 10) // 2
                center_y = y1 + (self.cell_size - 10) // 2
                
                piece = self.board.board[row][col]
                if piece == 0:
                    # Empty cell
                    color = self.colors['empty']
                elif piece == 1:
                    # Human player
                    color = self.colors['player1']
                else:
                    # AI player
                    color = self.colors['player2']
                
                self.canvas.create_oval(
                    center_x - self.piece_radius,
                    center_y - self.piece_radius,
                    center_x + self.piece_radius,
                    center_y + self.piece_radius,
                    fill=color,
                    outline='#2C3E50' if piece != 0 else self.colors['board'],
                    width=2
                )
    
    def on_mode_change(self, event=None) -> None:
        """Handle game mode change."""
        mode = self.mode_var.get()
        if mode == "Human vs Human":
            self.difficulty_var.set("N/A")
        else:
            self.difficulty_var.set("Medium")
        self.new_game()
    
    def on_difficulty_change(self, event=None) -> None:
        """Handle difficulty change."""
        difficulty_map = {
            "Easy": 3,
            "Medium": 5,
            "Hard": 7,
            "Expert": 9
        }
        difficulty = self.difficulty_var.get()
        if difficulty in difficulty_map:
            self.ai = MinimaxAI(depth=difficulty_map[difficulty], player=2)
    
    def new_game(self) -> None:
        """Start a new game."""
        self.board = Connect4Board()
        self.current_player = 1
        self.game_active = True
        self.ai_thinking = False
        
        # Enable buttons
        for btn in self.buttons:
            btn.config(state=tk.NORMAL)
        
        # Update status
        mode = self.mode_var.get()
        if mode == "Human vs AI":
            self.status_label.config(text="Your turn! (Red pieces)")
        else:
            self.status_label.config(text="Player 1's turn! (Red pieces)")
        
        # Update difficulty if needed
        self.on_difficulty_change()
        
        self.draw_board()
    
    def make_human_move(self, col: int) -> None:
        """
        Handle human player move.
        
        Args:
            col (int): Column number (0-indexed)
        """
        if not self.game_active or self.ai_thinking:
            return
        
        if not self.board.is_valid_move(col):
            messagebox.showwarning("Invalid Move", "That column is full!")
            return
        
        # Make the move
        self.board.make_move(col, self.current_player)
        self.draw_board()
        
        # Check for game end
        if self.board.is_game_over():
            self.handle_game_end()
            return
        
        # Switch players
        self.current_player = 2 if self.current_player == 1 else 1
        
        # Handle next turn
        mode = self.mode_var.get()
        if mode == "Human vs AI" and self.current_player == 2:
            self.make_ai_move()
        else:
            # Human vs Human mode or human turn
            player_name = "Player 1" if self.current_player == 1 else "Player 2"
            color = "Red" if self.current_player == 1 else "Yellow"
            self.status_label.config(text=f"{player_name}'s turn! ({color} pieces)")
    
    def make_ai_move(self) -> None:
        """Handle AI player move in a separate thread."""
        if not self.game_active:
            return
        
        self.ai_thinking = True
        self.status_label.config(text="🤖 AI is thinking...")
        
        # Disable buttons during AI thinking
        for btn in self.buttons:
            btn.config(state=tk.DISABLED)
        
        # Run AI calculation in separate thread
        def ai_thread():
            time.sleep(0.5)  # Small delay for better UX
            move = self.ai.get_best_move(self.board)
            
            # Schedule GUI update in main thread
            self.root.after(0, lambda: self.complete_ai_move(move))
        
        threading.Thread(target=ai_thread, daemon=True).start()
    
    def complete_ai_move(self, move: int) -> None:
        """
        Complete the AI move on the main thread.
        
        Args:
            move (int): Column chosen by AI
        """
        if not self.game_active:
            return
        
        self.board.make_move(move, self.current_player)
        self.draw_board()
        
        self.ai_thinking = False
        
        # Re-enable buttons
        for btn in self.buttons:
            btn.config(state=tk.NORMAL)
        
        # Check for game end
        if self.board.is_game_over():
            self.handle_game_end()
            return
        
        # Switch back to human player
        self.current_player = 1
        self.status_label.config(text="Your turn! (Red pieces)")
    
    def show_hint(self) -> None:
        """Show a hint for the current player."""
        if not self.game_active or self.ai_thinking:
            return
        
        mode = self.mode_var.get()
        if mode == "Human vs AI" and self.current_player == 1:
            # Show hint for human player
            hint_ai = MinimaxAI(depth=4, player=1)
            best_move = hint_ai.get_best_move(self.board)
            messagebox.showinfo("Hint", f"Consider playing in column {best_move + 1}")
        elif mode == "Human vs Human":
            # Show hint for current human player
            hint_ai = MinimaxAI(depth=4, player=self.current_player)
            best_move = hint_ai.get_best_move(self.board)
            messagebox.showinfo("Hint", f"Player {self.current_player}: Consider playing in column {best_move + 1}")
        else:
            messagebox.showinfo("Hint", "Hints are not available during AI turn!")
    
    def handle_game_end(self) -> None:
        """Handle the end of the game."""
        self.game_active = False
        
        # Disable buttons
        for btn in self.buttons:
            btn.config(state=tk.DISABLED)
        
        winner = self.board.check_winner()
        mode = self.mode_var.get()
        
        if winner == 0:
            # Draw
            self.status_label.config(text="🤝 Game ended in a draw!")
            messagebox.showinfo("Game Over", "It's a draw! Great game!")
        else:
            if mode == "Human vs AI":
                if winner == 1:
                    self.status_label.config(text="🎉 You won! Congratulations!")
                    messagebox.showinfo("Game Over", "🏆 Congratulations! You beat the AI!")
                else:
                    self.status_label.config(text="🤖 AI wins! Try again!")
                    messagebox.showinfo("Game Over", "🤖 AI wins! Better luck next time!")
            else:  # Human vs Human
                self.status_label.config(text=f"🎉 Player {winner} wins!")
                messagebox.showinfo("Game Over", f"🏆 Player {winner} wins! Congratulations!")
    
    def run(self) -> None:
        """Start the GUI application."""
        # Show welcome message
        messagebox.showinfo(
            "Welcome to Connect 4!",
            "🔴 Welcome to Connect 4 with AI! 🟡\n\n"
            "Features:\n"
            "• Play against AI with different difficulty levels\n"
            "• Human vs Human mode available\n"
            "• Minimax algorithm with alpha-beta pruning\n"
            "• Hint system to help you improve\n\n"
            "Click 'New Game' to start playing!"
        )
        
        # Start the main loop
        self.root.mainloop()


def main():
    """Main function to run the Connect 4 GUI."""
    try:
        app = Connect4GUI()
        app.run()
    except KeyboardInterrupt:
        print("\nApplication closed by user.")
    except Exception as e:
        print(f"An error occurred: {e}")
        messagebox.showerror("Error", f"An error occurred: {e}")


if __name__ == "__main__":
    main()