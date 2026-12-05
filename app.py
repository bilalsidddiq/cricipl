
import streamlit as st
import sqlite3
import random
import json
from datetime import datetime
import pandas as pd

# =====================================================
# IPL CRICKET ARENA - COMPLETE SINGLE FILE GAME
# =====================================================

st.set_page_config(
    page_title="IPL Cricket Arena",
    page_icon="🏏",
    layout="wide"
)

DB = "ipl_game.db"
OVERS = 5
MAX_BALLS = OVERS * 6
BUDGET = 120.0
MAX_SQUAD = 25
INCREMENT = 0.25

TEAMS = {
    "CSK": "Chennai Super Kings",
    "MI": "Mumbai Indians",
    "RCB": "Royal Challengers Bengaluru",
    "KKR": "Kolkata Knight Riders",
    "SRH": "Sunrisers Hyderabad",
    "RR": "Rajasthan Royals",
    "DC": "Delhi Capitals",
    "PBKS": "Punjab Kings",
    "GT": "Gujarat Titans",
    "LSG": "Lucknow Super Giants"
}

# Game player pool. Base prices are illustrative game values,
# NOT official IPL auction prices or confirmed 2027 availability.
RAW_PLAYERS = [
    ("Virat Kohli", "Batter", "India", 2.0),
    ("Rohit Sharma", "Batter", "India", 2.0),
    ("MS Dhoni", "Wicketkeeper", "India", 1.5),
    ("Jasprit Bumrah", "Bowler", "India", 2.0),
    ("Hardik Pandya", "All-rounder", "India", 2.0),
    ("Suryakumar Yadav", "Batter", "India", 2.0),
    ("Shubman Gill", "Batter", "India", 2.0),
    ("Rishabh Pant", "Wicketkeeper", "India", 2.0),
    ("KL Rahul", "Wicketkeeper", "India", 2.0),
    ("Ravindra Jadeja", "All-rounder", "India", 2.0),
    ("Sanju Samson", "Wicketkeeper", "India", 1.5),
    ("Yashasvi Jaiswal", "Batter", "India", 2.0),
    ("Ruturaj Gaikwad", "Batter", "India", 1.5),
    ("Shreyas Iyer", "Batter", "India", 2.0),
    ("Rinku Singh", "Batter", "India", 1.5),
    ("Axar Patel", "All-rounder", "India", 1.5),
    ("Kuldeep Yadav", "Bowler", "India", 1.5),
    ("Mohammed Siraj", "Bowler", "India", 1.5),
    ("Arshdeep Singh", "Bowler", "India", 1.5),
    ("Yuzvendra Chahal", "Bowler", "India", 1.5),
    ("Travis Head", "Batter", "Australia", 2.0),
    ("David Warner", "Batter", "Australia", 1.5),
    ("Glenn Maxwell", "All-rounder", "Australia", 2.0),
    ("Pat Cummins", "Bowler", "Australia", 2.0),
    ("Mitchell Starc", "Bowler", "Australia", 2.0),
    ("Jos Buttler", "Wicketkeeper", "England", 2.0),
    ("Ben Stokes", "All-rounder", "England", 2.0),
    ("Phil Salt", "Wicketkeeper", "England", 1.5),
    ("Liam Livingstone", "All-rounder", "England", 1.5),
    ("Sam Curran", "All-rounder", "England", 2.0),
    ("Babar Azam", "Batter", "Pakistan", 2.0),
    ("Shaheen Afridi", "Bowler", "Pakistan", 2.0),
    ("Kane Williamson", "Batter", "New Zealand", 1.5),
    ("Trent Boult", "Bowler", "New Zealand", 2.0),
    ("Rashid Khan", "Bowler", "Afghanistan", 2.0),
    ("Sunil Narine", "All-rounder", "West Indies", 2.0),
    ("Andre Russell", "All-rounder", "West Indies", 2.0),
    ("Nicholas Pooran", "Wicketkeeper", "West Indies", 2.0),
    ("Faf du Plessis", "Batter", "South Africa", 1.5),
    ("Kagiso Rabada", "Bowler", "South Africa", 2.0),
    ("Heinrich Klaasen", "Wicketkeeper", "South Africa", 2.0),
    ("Aiden Markram", "All-rounder", "South Africa", 1.5),
    ("Quinton de Kock", "Wicketkeeper", "South Africa", 1.5),
    ("Mitchell Marsh", "All-rounder", "Australia", 1.5),
    ("Tim David", "Batter", "Australia", 1.0),
    ("Jofra Archer", "Bowler", "England", 1.5),
    ("Devon Conway", "Wicketkeeper", "New Zealand", 1.5),
    ("Rachin Ravindra", "All-rounder", "New Zealand", 1.5),
    ("Matheesha Pathirana", "Bowler", "Sri Lanka", 1.5),
    ("Wanindu Hasaranga", "All-rounder", "Sri Lanka", 1.5),
    ("Ishan Kishan", "Wicketkeeper", "India", 1.5),
    ("Tilak Varma", "Batter", "India", 1.5),
    ("Varun Chakravarthy", "Bowler", "India", 1.5),
    ("Abhishek Sharma", "All-rounder", "India", 1.5),
    ("Harshal Patel", "Bowler", "India", 1.0),
    ("Deepak Chahar", "Bowler", "India", 1.0),
    ("Washington Sundar", "All-rounder", "India", 1.0),
]

# =====================================================
# DATABASE
# =====================================================

def db_init():
    with sqlite3.connect(DB) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS auction_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player TEXT,
                team TEXT,
                price REAL,
                status TEXT,
                time TEXT
            )
        """)
        con.execute("""
            CREATE TABLE IF NOT EXISTS match_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                team1 TEXT,
                team2 TEXT,
                score1 TEXT,
                score2 TEXT,
                result TEXT,
                time TEXT
            )
        """)

def db_auction(player, team, price, status):
    with sqlite3.connect(DB) as con:
        con.execute(
            "INSERT INTO auction_log VALUES (NULL,?,?,?,?,?)",
            (player, team, price, status, datetime.now().isoformat())
        )

def db_match(t1, t2, s1, s2, result):
    with sqlite3.connect(DB) as con:
        con.execute(
            "INSERT INTO match_log VALUES (NULL,?,?,?,?,?,?)",
            (t1, t2, s1, s2, result, datetime.now().isoformat())
        )

db_init()

# =====================================================
# SESSION STATE
# =====================================================

def initialize():
    defaults = {
        "user_team": "RCB",
        "budgets": {t: BUDGET for t in TEAMS},
        "squads": {t: [] for t in TEAMS},
        "pool": [
            {
                "name": p[0],
                "role": p[1],
                "country": p[2],
                "base": p[3],
                "status": "Available"
            }
            for p in RAW_PLAYERS
        ],
        "auction_player": None,
        "auction_bid": 0.0,
        "auction_bidder": None,
        "auction_active": False,
        "auction_log": [],
        "points": {t: 0 for t in TEAMS},
        "played": {t: 0 for t in TEAMS},
        "won": {t: 0 for t in TEAMS},
        "match_started": False,
        "match_finished": False,
        "innings": 1,
        "score": 0,
        "wickets": 0,
        "balls": 0,
        "first_score": 0,
        "first_wickets": 0,
        "target": 0,
        "bat_team": None,
        "bowl_team": None,
        "match_opponent": None,
        "selected_xi": {},
        "ball_log": [],
        "last_message": "",
        "match_saved": False,
        "captain": {},
        "keeper": {}
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

initialize()

# =====================================================
# DESIGN
# =====================================================

st.markdown("""
<style>
.stApp {
 background:linear-gradient(140deg,#061525,#102d43,#061525);
 color:white;
}
section[data-testid="stSidebar"] {
 background:#081a2b;
}
h1,h2,h3,p,label {color:white !important;}
.hero {
 background:linear-gradient(120deg,#082f49,#075985,#166534);
 border:1px solid #38bdf8;
 padding:25px;
 border-radius:20px;
 text-align:center;
}
.hero h1 {font-size:42px;}
.scorecard {
 background:linear-gradient(120deg,#064e3b,#164e63);
 border:1px solid #4ade80;
 padding:20px;
 border-radius:15px;
 text-align:center;
}
.bigscore {
 font-size:40px;
 font-weight:bold;
 color:#fde047;
}
.playercard {
 background:#102b40;
 border:1px solid #28516b;
 padding:14px;
 border-radius:12px;
}
div.stButton>button {
 background:linear-gradient(90deg,#16a34a,#0284c7);
 color:white;
 border:0;
 border-radius:10px;
 min-height:42px;
 font-weight:bold;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>🏏 IPL CRICKET ARENA</h1>
<p>FRANCHISE • AUCTION • BUILD YOUR TEAM • PLAY TO WIN</p>
<h3>🏆 THE ULTIMATE CRICKET EXPERIENCE</h3>
</div>
""", unsafe_allow_html=True)

# =====================================================
# HELPERS
# =====================================================

def get_player(name):
    return next((p for p in st.session_state.pool if p["name"] == name), None)

def user_squad():
    return st.session_state.squads[st.session_state.user_team]

def available_players():
    return [p for p in st.session_state.pool if p["status"] == "Available"]

def team_short(team):
    return team

def format_overs(balls):
    return f"{balls // 6}.{balls % 6}"

def match_over():
    return (
        st.session_state.balls >= MAX_BALLS
        or st.session_state.wickets >= 10
        or (
            st.session_state.innings == 2
            and st.session_state.score >= st.session_state.target
        )
    )

def start_match(opponent):
    team = st.session_state.user_team
    if len(st.session_state.squads[team]) < 11:
        st.error("You need at least 11 auctioned players to play.")
        return
    st.session_state.match_started = True
    st.session_state.match_finished = False
    st.session_state.match_saved = False
    st.session_state.innings = 1
    st.session_state.score = 0
    st.session_state.wickets = 0
    st.session_state.balls = 0
    st.session_state.first_score = 0
    st.session_state.first_wickets = 0
    st.session_state.target = 0
    st.session_state.ball_log = []
    st.session_state.bat_team = team
    st.session_state.bowl_team = opponent
    st.session_state.match_opponent = opponent

def add_ball(runs=0, wicket=False):
    if match_over() or st.session_state.match_finished:
        return

    st.session_state.balls += 1
    if wicket:
        st.session_state.wickets += 1
        label = "W"
    else:
        st.session_state.score += runs
        label = str(runs)

    st.session_state.ball_log.append(label)

    if st.session_state.innings == 2 and match_over():
        st.session_state.match_finished = True

def start_second_innings():
    st.session_state.first_score = st.session_state.score
    st.session_state.first_wickets = st.session_state.wickets
    st.session_state.target = st.session_state.score + 1
    st.session_state.innings = 2
    st.session_state.score = 0
    st.session_state.wickets = 0
    st.session_state.balls = 0
    st.session_state.ball_log = []

def match_result():
    if st.session_state.score >= st.session_state.target:
        return f"{st.session_state.bowl_team} won by {10-st.session_state.wickets} wickets!"
    if st.session_state.score == st.session_state.first_score:
        return "Match tied!"
    return f"{st.session_state.bat_team} won by {st.session_state.first_score-st.session_state.score} runs!"

def save_match():
    if st.session_state.match_saved:
        return

    result = match_result()
    t1 = st.session_state.bat_team
    t2 = st.session_state.bowl_team

    if st.session_state.score > st.session_state.first_score:
        winner = t2
        loser = t1
    elif st.session_state.score < st.session_state.first_score:
        winner = t1
        loser = t2
    else:
        winner = None
        loser = None

    st.session_state.played[t1] += 1
    st.session_state.played[t2] += 1

    if winner:
        st.session_state.points[winner] += 2
        st.session_state.won[winner] += 1
    else:
        st.session_state.points[t1] += 1
        st.session_state.points[t2] += 1

    db_match(
        t1, t2,
        f"{st.session_state.first_score}/{st.session_state.first_wickets}",
        f"{st.session_state.score}/{st.session_state.wickets}",
        result
    )
    st.session_state.match_saved = True

def auction_sell():
    name = st.session_state.auction_player
    bidder = st.session_state.auction_bidder
    price = st.session_state.auction_bid

    if bidder:
        p = get_player(name)
        if p:
            p["status"] = "Sold"
            st.session_state.squads[bidder].append({
                **p, "price": price
            })
            st.session_state.budgets[bidder] -= price
            db_auction(name, bidder, price, "Sold")
            st.session_state.auction_log.append(
                f"{name} SOLD to {bidder} for ₹{price:.2f} Cr"
            )
    else:
        p = get_player(name)
        if p:
            p["status"] = "Unsold"
            db_auction(name, "-", p["base"], "Unsold")
            st.session_state.auction_log.append(
                f"{name} UNSOLD"
            )

    st.session_state.auction_player = None
    st.session_state.auction_bid = 0
    st.session_state.auction_bidder = None
    st.session_state.auction_active = False

# =====================================================
# NAVIGATION
# =====================================================

st.sidebar.title("🏆 IPL GAME MENU")
page = st.sidebar.radio(
    "Navigate",
    [
        "🏠 Home",
        "🔨 Player Auction",
        "👕 My Franchise",
        "🏏 Play Cricket",
        "🏆 Points Table",
        "📊 Game History"
    ]
)

st.sidebar.divider()
st.sidebar.subheader("Your Franchise")
st.session_state.user_team = st.sidebar.selectbox(
    "Select your franchise",
    list(TEAMS.keys()),
    format_func=lambda x: f"{x} - {TEAMS[x]}",
    index=list(TEAMS.keys()).index(st.session_state.user_team)
)
team = st.session_state.user_team
st.sidebar.metric("Remaining Purse", f"₹{st.session_state.budgets[team]:.2f} Cr")
st.sidebar.metric("Squad Size", f"{len(st.session_state.squads[team])}/25")

# =====================================================
# HOME
# =====================================================

if page == "🏠 Home":
    st.title("🏟️ Welcome to IPL Cricket Arena")

    c1, c2, c3 = st.columns(3)
    c1.metric("Franchises", "10")
    c2.metric("Auction Budget", "₹120 Cr")
    c3.metric("Match Format", "5 Overs")

    st.info(
        "Your mission: buy players, build your playing XI, "
        "challenge another franchise and win the IPL trophy!"
    )

    st.subheader("🏏 Game modes")
    a, b = st.columns(2)
    with a:
        st.markdown("""
        <div class="playercard">
        <h2>🔨 PLAYER AUCTION</h2>
        <p>Compete against AI teams. Bid for players. Build your squad.</p>
        </div>
        """, unsafe_allow_html=True)
    with b:
        st.markdown("""
        <div class="playercard">
        <h2>🏏 REAL CRICKET SIMULATOR</h2>
        <p>Choose batting shots, bowl deliveries and win matches.</p>
        </div>
        """, unsafe_allow_html=True)

    st.subheader("🏆 IPL Franchises")
    cols = st.columns(5)
    for i, (code, name) in enumerate(TEAMS.items()):
        with cols[i % 5]:
            st.markdown(f"**{code}**")
            st.caption(name)

    st.caption(
        "Unofficial fan-made game. Player pool and prices are "
        "illustrative, not official auction data."
    )

# =====================================================
# PLAYER AUCTION
# =====================================================

elif page == "🔨 Player Auction":
    st.title("🔨 MEGA PLAYER AUCTION")
    st.write("Select a player, place bids and compete against AI franchises.")

    c1, c2, c3 = st.columns(3)
    c1.metric("Your Purse", f"₹{st.session_state.budgets[team]:.2f} Cr")
    c2.metric("Your Players", len(user_squad()))
    c3.metric("Available Players", len(available_players()))

    if st.session_state.auction_player is None:
        if available_players():
            with st.form("nominate"):
                names = [p["name"] for p in available_players()]
                selected = st.selectbox("Nominate a player", names)
                player = get_player(selected)
                st.write(
                    f"Role: {player['role']} | "
                    f"Country: {player['country']} | "
                    f"Base price: ₹{player['base']:.2f} Cr"
                )
                begin = st.form_submit_button(
                    "🔔 START BIDDING",
                    use_container_width=True
                )

            if begin:
                st.session_state.auction_player = selected
                st.session_state.auction_bid = player["base"]
                st.session_state.auction_bidder = None
                st.session_state.auction_active = True
                st.rerun()
        else:
            st.success("All players have been auctioned!")

    if st.session_state.auction_player:
        name = st.session_state.auction_player
        p = get_player(name)

        st.divider()
        st.subheader("🔥 LIVE BIDDING")
        st.markdown(
            f'<div class="scorecard"><h2>{name}</h2>'
            f'<div class="bigscore">₹{st.session_state.auction_bid:.2f} Cr</div>'
            f'<p>Current highest bid</p></div>',
            unsafe_allow_html=True
        )

        st.write(f"**Role:** {p['role']} | **Country:** {p['country']}")
        st.write(
            "**Highest bidder:** "
            + (st.session_state.auction_bidder or "No bids yet")
        )

        user_can_bid = (
            len(user_squad()) < MAX_SQUAD
            and st.session_state.budgets[team] >= (
                st.session_state.auction_bid + INCREMENT
                if st.session_state.auction_bidder
                else st.session_state.auction_bid
            )
            and st.session_state.auction_bidder != team
        )

        c1, c2, c3 = st.columns(3)

        with c1:
            if st.button("🙋 PLACE MY BID", disabled=not user_can_bid):
                if st.session_state.auction_bidder is None:
                    st.session_state.auction_bidder = team
                else:
                    st.session_state.auction_bid += INCREMENT
                    st.session_state.auction_bidder = team
                st.rerun()

        with c2:
            if st.button("🤖 AI BIDDING"):
                competitors = [
                    t for t in TEAMS
                    if t != team
                    and len(st.session_state.squads[t]) < MAX_SQUAD
                    and st.session_state.budgets[t] >= (
                        st.session_state.auction_bid + INCREMENT
                        if st.session_state.auction_bidder
                        else st.session_state.auction_bid
                    )
                ]

                if competitors and random.random() < 0.75:
                    bidder = random.choice(competitors)
                    if st.session_state.auction_bidder is None:
                        st.session_state.auction_bidder = bidder
                    else:
                        st.session_state.auction_bid += INCREMENT
                        st.session_state.auction_bidder = bidder
                    st.success(f"{bidder} increased the bid!")
                else:
                    st.info("AI franchises did not increase the bid.")
                st.rerun()

        with c3:
            if st.button("🔨 SOLD / CLOSE AUCTION"):
                auction_sell()
                st.rerun()

        if st.button("❌ CANCEL AUCTION"):
            st.session_state.auction_player = None
            st.session_state.auction_bid = 0
            st.session_state.auction_bidder = None
            st.session_state.auction_active = False
            st.rerun()

    st.divider()
    st.subheader("📋 Your Auction Squad")
    if user_squad():
        df = pd.DataFrame(user_squad())
        st.dataframe(
            df[["name", "role", "country", "price"]],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No players purchased yet.")

    st.subheader("📜 Recent Auction Activity")
    for entry in st.session_state.auction_log[-10:][::-1]:
        st.write("•", entry)

# =====================================================
# FRANCHISE
# =====================================================

elif page == "👕 My Franchise":
    st.title(f"👕 {TEAMS[team]}")
    st.subheader("Franchise Management")

    c1, c2, c3 = st.columns(3)
    c1.metric("Purse", f"₹{st.session_state.budgets[team]:.2f} Cr")
    c2.metric("Squad", f"{len(user_squad())}/25")
    c3.metric("Overseas Players", sum(
        1 for p in user_squad() if p["country"] != "India"
    ))

    if user_squad():
        df = pd.DataFrame(user_squad())
        st.dataframe(
            df[["name", "role", "country", "price"]],
            use_container_width=True,
            hide_index=True
        )

        st.subheader("⭐ Choose Playing XI")
        if len(user_squad()) >= 11:
            names = [p["name"] for p in user_squad()]
            selected = st.multiselect(
                "Select exactly 11 players",
                names,
                default=names[:11],
                max_selections=11
            )

            captain = st.selectbox("Choose Captain", selected or names[:1])
            keeper_options = [
                p["name"] for p in user_squad()
                if p["role"] == "Wicketkeeper" and p["name"] in selected
            ]
            keeper = st.selectbox(
                "Choose Wicketkeeper",
                keeper_options if keeper_options else selected
            ) if selected else None

            if st.button("💾 SAVE PLAYING XI"):
                if len(selected) != 11:
                    st.error("Select exactly 11 players.")
                else:
                    overseas = sum(
                        1 for p in user_squad()
                        if p["name"] in selected and p["country"] != "India"
                    )
                    if overseas > 4:
                        st.error("Maximum 4 overseas players allowed.")
                    else:
                        st.session_state.selected_xi[team] = selected
                        st.session_state.captain[team] = captain
                        st.session_state.keeper[team] = keeper
                        st.success("Playing XI saved!")
        else:
            st.warning("Buy at least 11 players to select a Playing XI.")
    else:
        st.info("Visit Player Auction to purchase your squad.")

# =====================================================
# PLAY CRICKET
# =====================================================

elif page == "🏏 Play Cricket":
    st.title("🏏 IPL CRICKET MATCH")
    st.caption("Five-over match • Six balls per over")

    if not st.session_state.match_started:
        st.subheader("Match Setup")
        opponent_options = [t for t in TEAMS if t != team]
        opponent = st.selectbox(
            "Choose opponent",
            opponent_options,
            format_func=lambda t: f"{t} - {TEAMS[t]}"
        )

        if len(user_squad()) < 11:
            st.warning("You need 11 players in your franchise squad.")
        elif st.button("🚀 START MATCH", use_container_width=True):
            start_match(opponent)
            st.rerun()

    else:
        bat = st.session_state.bat_team if st.session_state.innings == 1 else st.session_state.bowl_team
        bowl = st.session_state.bowl_team if st.session_state.innings == 1 else st.session_state.bat_team

        st.markdown(
            f'<div class="scorecard"><h3>{bat} vs {bowl}</h3>'
            f'<div class="bigscore">{st.session_state.score}/'
            f'{st.session_state.wickets}</div>'
            f'<h3>Overs: {format_overs(st.session_state.balls)} / 5</h3>'
            f'<p>Innings {st.session_state.innings}</p></div>',
            unsafe_allow_html=True
        )

        if st.session_state.innings == 2:
            need = max(0, st.session_state.target - st.session_state.score)
            left = MAX_BALLS - st.session_state.balls
            st.info(
                f"Target: {st.session_state.target} | "
                f"Need {need} runs from {left} balls."
            )

        # USER BATTING
        if st.session_state.innings == 1 and not match_over():
            st.subheader("🏏 BATTING")
            shot = st.selectbox(
                "Choose your shot",
                ["Defend", "Drive", "Pull", "Cut", "Lofted shot", "Slog"],
            )

            if st.button("🏏 PLAY SHOT", use_container_width=True):
                risk = {
                    "Defend": 0.04,
                    "Drive": 0.10,
                    "Pull": 0.13,
                    "Cut": 0.11,
                    "Lofted shot": 0.20,
                    "Slog": 0.24
                }[shot]

                if random.random() < risk:
                    add_ball(wicket=True)
                    st.error("OUT! The bowler takes a wicket!")
                else:
                    weights = {
                        "Defend": [65, 28, 5, 1, 1, 0],
                        "Drive": [25, 25, 15, 5, 20, 10],
                        "Pull": [20, 25, 15, 5, 20, 15],
                        "Cut": [20, 25, 15, 5, 20, 15],
                        "Lofted shot": [20, 10, 10, 5, 20, 35],
                        "Slog": [20, 10, 5, 5, 15, 45]
                    }[shot]
                    runs = random.choices(
                        [0, 1, 2, 3, 4, 6],
                        weights=weights
                    )[0]
                    add_ball(runs)
                    st.success(f"{runs} runs!")
                st.rerun()

        # FIRST INNINGS END
        if st.session_state.innings == 1 and match_over():
            st.success(
                f"First innings complete: {st.session_state.score}/"
                f"{st.session_state.wickets}"
            )
            if st.button("➡️ START SECOND INNINGS"):
                start_second_innings()
                st.rerun()

        # USER BOWLING
        if st.session_state.innings == 2 and not match_over():
            st.subheader("🎯 BOWLING")
            delivery = st.selectbox(
                "Select delivery",
                ["Fast Yorker", "Bouncer", "Swing", "Spin", "Good Length"]
            )

            if st.button("🎯 BOWL BALL", use_container_width=True):
                wicket_chances = {
                    "Fast Yorker": 0.20,
                    "Bouncer": 0.15,
                    "Swing": 0.17,
                    "Spin": 0.18,
                    "Good Length": 0.14
                }
                if random.random() < wicket_chances[delivery]:
                    add_ball(wicket=True)
                    st.success("WICKET! Brilliant bowling!")
                else:
                    weights = [18, 30, 14, 5, 22, 11]
                    runs = random.choices(
                        [0, 1, 2, 3, 4, 6],
                        weights=weights
                    )[0]
                    add_ball(runs)
                    st.info(f"Computer scored {runs} runs.")
                st.rerun()

        # MATCH COMPLETE
        if st.session_state.innings == 2 and match_over():
            st.session_state.match_finished = True

        if st.session_state.match_finished:
            if not st.session_state.match_saved:
                save_match()

            st.balloons()
            st.title("🏆 MATCH RESULT")
            st.success(match_result())
            st.write(
                f"First innings: {st.session_state.first_score}/"
                f"{st.session_state.first_wickets}"
            )
            st.write(
                f"Second innings: {st.session_state.score}/"
                f"{st.session_state.wickets}"
            )

            if st.button("🔄 NEW MATCH"):
                st.session_state.match_started = False
                st.session_state.match_finished = False
                st.rerun()

        st.divider()
        st.subheader("📋 Ball-by-ball commentary")
        if st.session_state.ball_log:
            st.write(" | ".join(st.session_state.ball_log[-12:]))
        else:
            st.caption("Waiting for the first delivery.")

        if st.button("🏠 EXIT MATCH"):
            st.session_state.match_started = False
            st.session_state.match_finished = False
            st.rerun()

# =====================================================
# POINTS TABLE
# =====================================================

elif page == "🏆 Points Table":
    st.title("🏆 IPL LEAGUE TABLE")

    rows = []
    for t in TEAMS:
        rows.append({
            "Team": t,
            "Played": st.session_state.played[t],
            "Won": st.session_state.won[t],
            "Points": st.session_state.points[t]
        })

    df = pd.DataFrame(rows).sort_values(
        ["Points", "Won"],
        ascending=False
    ).reset_index(drop=True)
    df.index += 1
    st.dataframe(df, use_container_width=True)

    st.info("Win = 2 points | Tie = 1 point each. Net run rate and a full scheduled league fixture are not implemented in this version.")

    if st.button("🔄 RESET POINTS TABLE"):
        st.session_state.points = {t: 0 for t in TEAMS}
        st.session_state.played = {t: 0 for t in TEAMS}
        st.session_state.won = {t: 0 for t in TEAMS}
        st.success("Points table reset!")
        st.rerun()

# =====================================================
# GAME HISTORY
# =====================================================

elif page == "📊 Game History":
    st.title("📊 IPL GAME HISTORY")

    with sqlite3.connect(DB) as con:
        auctions = pd.read_sql_query(
            "SELECT * FROM auction_log ORDER BY id DESC LIMIT 50",
            con
        )
        matches = pd.read_sql_query(
            "SELECT * FROM match_log ORDER BY id DESC LIMIT 50",
            con
        )

    st.subheader("🔨 Auction Records")
    if len(auctions):
        st.dataframe(auctions, use_container_width=True, hide_index=True)
    else:
        st.info("No auction records yet.")

    st.subheader("🏏 Match Records")
    if len(matches):
        st.dataframe(matches, use_container_width=True, hide_index=True)
    else:
        st.info("No completed matches yet.")

st.sidebar.divider()
st.sidebar.caption("🏏 IPL Cricket Arena")
st.sidebar.caption("Unofficial fan-made simulator")
st.sidebar.caption("Python + Streamlit + SQLite")
