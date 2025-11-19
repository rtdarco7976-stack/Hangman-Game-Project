import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import string


# -----------------------------------------------------
#                HANGMAN GAME LOGIC (OOP)
# -----------------------------------------------------
class HangmanGame:
    def __init__(self):
        self.words = [
            "python", "hangman", "computer", "college", "project",
            "keyboard", "monitor", "internet", "science", "network"
        ]
        self.max_wrong = 8
        self.reset()

    def reset(self):
        self.word = random.choice(self.words).upper()
        self.display = ["_" if ch.isalpha() else ch for ch in self.word]
        self.wrong = 0
        self.guessed = set()
        self.game_over = False

    def guess(self, ch):
        ch = ch.upper()
        if ch in self.guessed or self.game_over:
            return

        self.guessed.add(ch)

        if ch in self.word:
            for i, c in enumerate(self.word):
                if c == ch:
                    self.display[i] = ch
            if "_" not in self.display:
                self.game_over = True
                return "win"
        else:
            self.wrong += 1
            if self.wrong >= self.max_wrong:
                self.game_over = True
                return "lose"

        return "ok"

    def hint(self):
        """ Reveal ONE random hidden letter """
        if self.game_over:
            return False

        hidden = [i for i, ch in enumerate(self.display) if ch == "_"]
        if not hidden:
            return False

        index = random.choice(hidden)
        letter = self.word[index]

        for i, ch in enumerate(self.word):
            if ch == letter:
                self.display[i] = letter

        self.guessed.add(letter)

        # Hint adds +1 mistake (optional)
        self.wrong += 1
        if self.wrong >= self.max_wrong:
            self.game_over = True
            return "lose"

        if "_" not in self.display:
            self.game_over = True
            return "win"

        return "ok"


# -----------------------------------------------------
#                 HANGMAN GUI APP
# -----------------------------------------------------
class HangmanApp:
    def __init__(self, master):
        self.master = master
        master.title("Hangman Game")
        master.resizable(False, False)

        self.game = HangmanGame()
        self.player_name = "Player"
        self.hint_used = False

        # Title
        tk.Label(master, text="HANGMAN", font=("Arial", 22, "bold")).pack(pady=5)

        # Canvas
        self.canvas = tk.Canvas(master, width=300, height=320, bg="#f5f5f5")
        self.canvas.pack(pady=5)
        self.draw_base()

        # Word Display
        self.word_var = tk.StringVar()
        tk.Label(master, textvariable=self.word_var, font=("Consolas", 28)).pack()

        # Info
        self.info_var = tk.StringVar()
        tk.Label(master, textvariable=self.info_var, font=("Arial", 12)).pack()

        # Status
        self.status_var = tk.StringVar()
        tk.Label(master, textvariable=self.status_var, font=("Arial", 11)).pack(pady=3)

        # Buttons
        btn_frame = tk.Frame(master)
        btn_frame.pack(pady=5)

        tk.Button(btn_frame, text="New Game", width=12,
                  command=self.new_game).grid(row=0, column=0, padx=5)

        tk.Button(btn_frame, text="Change Player Name", width=18,
                  command=self.change_player_name).grid(row=0, column=1, padx=5)

        self.hint_btn = tk.Button(btn_frame, text="Hint (1 time)", width=12,
                                  command=self.use_hint)
        self.hint_btn.grid(row=0, column=2, padx=5)

        # Keyboard Buttons
        kb = tk.Frame(master)
        kb.pack(pady=10)

        self.letter_buttons = {}
        rows = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]

        for row in rows:
            rf = tk.Frame(kb)
            rf.pack()
            for ch in row:
                b = tk.Button(rf, text=ch, width=4,
                              command=lambda ch=ch: self.handle_guess(ch))
                b.pack(side="left", padx=2, pady=3)
                self.letter_buttons[ch] = b

        # Keyboard binding
        master.bind("<Key>", self.key_press)

        self.update_display()

        # Ask name at start
        self.change_player_name(startup=True)

    # -----------------------------------------------------
    #                  PLAYER NAME
    # -----------------------------------------------------
    def change_player_name(self, startup=False):
        name = simpledialog.askstring("Player Name", "Enter your name:")

        if name is None:
            if startup:
                self.player_name = "Player"
            return

        name = name.strip()
        if name == "":
            name = "Player"

        self.player_name = name
        self.info_var.set(f"Welcome, {self.player_name}!")
        self.update_status()

    # -----------------------------------------------------
    #                  NEW GAME
    # -----------------------------------------------------
    def new_game(self):
        self.game.reset()
        self.hint_used = False
        self.hint_btn.config(state=tk.NORMAL)

        for btn in self.letter_buttons.values():
            btn.config(state=tk.NORMAL)

        self.info_var.set("New game started!")
        self.draw_base()
        self.update_display()

    # -----------------------------------------------------
    #                HINT FEATURE
    # -----------------------------------------------------
    def use_hint(self):
        if self.hint_used:
            return

        result = self.game.hint()
        self.hint_used = True
        self.hint_btn.config(state=tk.DISABLED)

        self.update_display()
        self.draw_step(self.game.wrong)

        if result == "win":
            self.win()
        elif result == "lose":
            self.lose()

    # -----------------------------------------------------
    #                INPUT HANDLING
    # -----------------------------------------------------
    def key_press(self, event):
        ch = event.char.upper()
        if ch in string.ascii_uppercase:
            self.handle_guess(ch)

    def handle_guess(self, ch):
        result = self.game.guess(ch)

        btn = self.letter_buttons.get(ch)
        if btn:
            btn.config(state=tk.DISABLED)

        self.update_display()
        self.draw_step(self.game.wrong)

        if result == "win":
            self.win()
        elif result == "lose":
            self.lose()

    # -----------------------------------------------------
    #                WIN / LOSE
    # -----------------------------------------------------
    def win(self):
        self.info_var.set("You won! 🎉")
        messagebox.showinfo("Hangman", f"Congratulations {self.player_name}!\nYou guessed the word:\n\n{self.game.word}")
        self.disable_keyboard()

    def lose(self):
        self.info_var.set("You lost 😔")
        messagebox.showinfo("Hangman", f"The word was:\n\n{self.game.word}")
        self.disable_keyboard()

    def disable_keyboard(self):
        for btn in self.letter_buttons.values():
            btn.config(state=tk.DISABLED)
        self.hint_btn.config(state=tk.DISABLED)

    # -----------------------------------------------------
    #                    DRAWING
    # -----------------------------------------------------
    def draw_base(self):
        self.canvas.delete("all")
        self.canvas.create_line(20, 300, 280, 300, width=4)
        self.canvas.create_line(60, 300, 60, 40, width=6)
        self.canvas.create_line(60, 40, 200, 40, width=6)
        self.canvas.create_line(200, 40, 200, 80, width=3)

    def draw_step(self, step):
        if step >= 1: self.canvas.create_oval(170, 80, 230, 140, width=3)
        if step >= 2: self.canvas.create_line(200, 140, 200, 220, width=3)
        if step >= 3: self.canvas.create_line(200, 160, 160, 190, width=3)
        if step >= 4: self.canvas.create_line(200, 160, 240, 190, width=3)
        if step >= 5: self.canvas.create_line(200, 220, 170, 270, width=3)
        if step >= 6: self.canvas.create_line(200, 220, 230, 270, width=3)
        if step >= 7: self.canvas.create_line(185, 100, 195, 110, width=2)
        if step >= 8: self.canvas.create_line(205, 100, 215, 110, width=2)

    # -----------------------------------------------------
    #               DISPLAY UPDATE
    # -----------------------------------------------------
    def update_display(self):
        self.word_var.set(" ".join(self.game.display))
        self.update_status()

    def update_status(self):
        self.status_var.set(
            f"Player: {self.player_name} | Wrong: {self.game.wrong}/{self.game.max_wrong}"
        )


# -----------------------------------------------------
#                      RUN APP
# -----------------------------------------------------
def main():
    root = tk.Tk()
    HangmanApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
