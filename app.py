import streamlit as st
import random
from collections import Counter
import pandas as pd

# Moves and rules
MOVES = ["rock", "paper", "scissors"]
BEATS = {
    "rock": "scissors",
    "paper": "rock",
    "scissors": "paper",
}
ICONS = {
    "rock": "🪨",
    "paper": "📄",
    "scissors": "✂️"
}

# Session state for scores and AI memory
if "user_score" not in st.session_state:
    st.session_state.user_score = 0
if "ai_score" not in st.session_state:
    st.session_state.ai_score = 0
if "draws" not in st.session_state:
    st.session_state.draws = 0
if "history" not in st.session_state:
    st.session_state.history = []
if "user_counts" not in st.session_state:
    st.session_state.user_counts = Counter()

# Functions


def random_ai():
    return random.choice(MOVES)


def learning_ai():
    if not st.session_state.user_counts:
        return random_ai()
    most_common = st.session_state.user_counts.most_common()
    top_count = most_common[0][1]
    top_moves = [m for m, c in most_common if c == top_count]
    predicted_user_move = random.choice(top_moves)
    for move, beats in BEATS.items():
        if beats == predicted_user_move:
            return move
    return random_ai()


def decide_winner(user_move, ai_move):
    if user_move == ai_move:
        return "draw"
    if BEATS[user_move] == ai_move:
        return "user"
    return "ai"


# --- UI ---
st.set_page_config(page_title="Rock-Paper-Scissors",
                   page_icon="🎮", layout="centered")
st.markdown("<h1 style='text-align:center;'>🎮 Rock-Paper-Scissors — AI Opponent</h1>",
            unsafe_allow_html=True)
st.markdown("<p style='text-align:center;'>Play against an AI — choose Random or Learning mode!</p>",
            unsafe_allow_html=True)

# Mode selection
mode = st.selectbox("Choose AI Mode:", ["Random AI", "Learning AI"])

# Scoreboard metrics
col1, col2, col3 = st.columns(3)
col1.metric("You 🧑", st.session_state.user_score)
col2.metric("Draws 🤝", st.session_state.draws)
col3.metric("AI 🤖", st.session_state.ai_score)

# Win percentage
total_games = st.session_state.user_score + \
    st.session_state.ai_score + st.session_state.draws
if total_games > 0:
    win_pct = round((st.session_state.user_score / total_games) * 100, 2)
else:
    win_pct = 0
st.progress(int(win_pct))
st.caption(f"🏆 Your Win Rate: {win_pct}%")

# Player move buttons
st.write("### Your Move:")
c1, c2, c3 = st.columns(3)
with c1:
    rock_btn = st.button("🪨 Rock")
with c2:
    paper_btn = st.button("📄 Paper")
with c3:
    scissors_btn = st.button("✂️ Scissors")

user_move = None
if rock_btn:
    user_move = "rock"
elif paper_btn:
    user_move = "paper"
elif scissors_btn:
    user_move = "scissors"

if user_move:
    ai_move = random_ai() if mode == "Random AI" else learning_ai()
    if mode == "Learning AI":
        st.session_state.user_counts[user_move] += 1
    winner = decide_winner(user_move, ai_move)
    st.session_state.history.append((user_move, ai_move, winner))

    if winner == "user":
        st.session_state.user_score += 1
        st.success(
            f"You {ICONS[user_move]} beat AI {ICONS[ai_move]} — You win! 🎉")
    elif winner == "ai":
        st.session_state.ai_score += 1
        st.error(f"AI {ICONS[ai_move]} beat You {ICONS[user_move]} — AI wins.")
    else:
        st.session_state.draws += 1
        st.info(f"Both chose {ICONS[user_move]} — It's a draw.")

# Game history table
if st.session_state.history:
    st.subheader("📜 Game History")
    df = pd.DataFrame(st.session_state.history,
                      columns=["You", "AI", "Winner"])
    st.table(df)

    # Chart
    st.subheader("📊 Results Overview")
    chart_df = pd.DataFrame({
        "Result": ["You", "AI", "Draws"],
        "Count": [st.session_state.user_score, st.session_state.ai_score, st.session_state.draws]
    })
    st.bar_chart(chart_df.set_index("Result"))

# Reset
if st.button("🔄 Reset Game"):
    st.session_state.user_score = 0
    st.session_state.ai_score = 0
    st.session_state.draws = 0
    st.session_state.history = []
    st.session_state.user_counts = Counter()
    st.experimental_rerun()
