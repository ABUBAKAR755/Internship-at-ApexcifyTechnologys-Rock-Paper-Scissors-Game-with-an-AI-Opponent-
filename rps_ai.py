"""
rps_ai.py
Rock-Paper-Scissors with AI opponent (random + simple learning AI)

Usage:
    python rps_ai.py
"""

import random
import json
from collections import Counter

MOVES = ["rock", "paper", "scissors"]
BEATS = {
    "rock": "scissors",
    "paper": "rock",
    "scissors": "paper",
}


def normalize_move(s: str):
    """Return normalized move or None if invalid."""
    if not s:
        return None
    s = s.strip().lower()
    # allow shortcuts r/p/s
    if s in ("r", "rock"):
        return "rock"
    if s in ("p", "paper"):
        return "paper"
    if s in ("s", "scissors", "scissor", "sc"):
        return "scissors"
    return None


def random_ai():
    """Random AI: chooses uniformly at random."""
    return random.choice(MOVES)


class LearningAI:
    """
    Very simple learning AI:
    - Tracks the user's prior moves (frequency).
    - Predicts the user's next move as their most frequent move so far.
    - Chooses the move that beats that predicted move.
    - If no history (or tie), falls back to random.
    """

    def __init__(self):
        self.user_counts = Counter()

    def record_user_move(self, user_move: str):
        if user_move in MOVES:
            self.user_counts[user_move] += 1

    def choose(self):
        if not self.user_counts:
            return random_ai()
        # find most common user move(s)
        most_common = self.user_counts.most_common()
        top_count = most_common[0][1]
        top_moves = [m for m, c in most_common if c == top_count]
        # if tie between user moves, pick randomly among them
        predicted_user_move = random.choice(top_moves)
        # choose the move that beats predicted_user_move
        # e.g. if user likely plays rock, AI should play paper
        for move, beats in BEATS.items():
            if beats == predicted_user_move:
                return move
        # fallback
        return random_ai()


def decide_winner(user_move: str, ai_move: str):
    """Return 'user', 'ai', or 'draw'."""
    if user_move == ai_move:
        return "draw"
    if BEATS[user_move] == ai_move:
        return "user"
    return "ai"


def pretty(m):
    return m.capitalize()


def main():
    print("🎮 Rock-Paper-Scissors — AI Opponent")
    print("Choose mode:")
    print("1) Random AI")
    print("2) Learning AI (tracks your moves and tries to counter)")
    mode = input("Select 1 or 2 (default 1): ").strip()
    ai_mode = "random"
    if mode == "2":
        ai_mode = "learning"
    print(f"Selected: {ai_mode} AI")
    rounds_input = input(
        "How many rounds? (enter a number, or Enter for unlimited until you type 'quit'): ").strip()
    try:
        rounds_left = int(rounds_input) if rounds_input else None
    except ValueError:
        rounds_left = None

    learning_ai = LearningAI() if ai_mode == "learning" else None

    stats = {"user": 0, "ai": 0, "draw": 0, "history": []}

    round_no = 0
    while True:
        if rounds_left is not None and rounds_left <= 0:
            break
        round_no += 1
        print("\n" + "-" * 32)
        print(f"Round {round_no} — type rock/paper/scissors or 'quit' to stop")
        user_raw = input("Your move: ")
        if user_raw.lower().strip() in ("quit", "q", "exit"):
            print("Quitting...")
            break
        user_move = normalize_move(user_raw)
        if user_move is None:
            print("Invalid move. Try 'rock', 'paper' or 'scissors' (or r/p/s).")
            continue

        # AI chooses
        if ai_mode == "random":
            ai_move = random_ai()
        else:
            ai_move = learning_ai.choose()

        # record user's move for learning AI
        if learning_ai:
            learning_ai.record_user_move(user_move)

        winner = decide_winner(user_move, ai_move)
        stats[winner] += 1
        stats["history"].append(
            {"round": round_no, "user": user_move, "ai": ai_move, "winner": winner})

        # print result
        if winner == "draw":
            print(f"Both chose {pretty(user_move)} — it's a draw.")
        elif winner == "user":
            print(
                f"Your {pretty(user_move)} beats AI's {pretty(ai_move)} — You win this round! 🎉")
        else:
            print(
                f"AI's {pretty(ai_move)} beats your {pretty(user_move)} — AI wins this round.")

        print(
            f"Score -> You: {stats['user']} | AI: {stats['ai']} | Draws: {stats['draw']}")

        if rounds_left is not None:
            rounds_left -= 1

    # summary
    print("\n" + "=" * 40)
    print("Final summary:")
    print(f"Rounds played: {len(stats['history'])}")
    print(f"You won: {stats['user']}")
    print(f"AI won: {stats['ai']}")
    print(f"Draws: {stats['draw']}")
    # optional: save history
    save = input("Save match history to file? (y/N): ").strip().lower()
    if save == "y":
        filename = input("Enter filename (default match_history.json): ").strip(
        ) or "match_history.json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(stats, f, indent=2)
        print(f"Saved to {filename}")

    print("Thanks for playing — bye! 👋")


if __name__ == "__main__":
    main()
