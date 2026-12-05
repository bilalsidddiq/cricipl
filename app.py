
import streamlit as st
import streamlit.components.v1 as components
import random
import requests
from urllib.parse import quote
from datetime import datetime

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="IPL Dream Cricket",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg,#061525,#102c49);
    color: white;
}
h1,h2,h3,h4,p,label {
    color: white;
}
div.stButton > button {
    width: 100%;
    border-radius: 12px;
    font-weight: bold;
    min-height: 43px;
    border: 1px solid #3886b8;
}
div[data-testid="stMetric"] {
    background: #153653;
    padding: 13px;
    border-radius: 12px;
}
.game-title {
    background: linear-gradient(90deg,#075985,#0f766e);
    padding: 20px;
    border-radius: 15px;
    text-align: center;
    margin-bottom: 15px;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# FRANCHISES AND SAMPLE GAME SQUADS
# These are sample game assignments, not verified official
# 2026 registered squads.
# =========================================================

TEAMS = {
    "CSK": {
        "name": "Chennai Super Kings",
        "color": "#f9c80e",
        "players": [
            ("MS Dhoni", "Wicketkeeper", "India"),
            ("Ruturaj Gaikwad", "Batter", "India"),
            ("Shivam Dube", "All-rounder", "India"),
            ("Ravindra Jadeja", "All-rounder", "India"),
            ("Deepak Chahar", "Bowler", "India"),
            ("Devon Conway", "Wicketkeeper", "New Zealand"),
            ("Matheesha Pathirana", "Bowler", "Sri Lanka"),
            ("Rachin Ravindra", "All-rounder", "New Zealand"),
        ]
    },
    "MI": {
        "name": "Mumbai Indians",
        "color": "#1685d1",
        "players": [
            ("Rohit Sharma", "Batter", "India"),
            ("Hardik Pandya", "All-rounder", "India"),
            ("Suryakumar Yadav", "Batter", "India"),
            ("Jasprit Bumrah", "Bowler", "India"),
            ("Tilak Varma", "Batter", "India"),
            ("Ishan Kishan", "Wicketkeeper", "India"),
            ("Tim David", "Batter", "Australia"),
            ("Gerald Coetzee", "Bowler", "South Africa"),
        ]
    },
    "RCB": {
        "name": "Royal Challengers Bengaluru",
        "color": "#e53935",
        "players": [
            ("Virat Kohli", "Batter", "India"),
            ("Rajat Patidar", "Batter", "India"),
            ("Mohammed Siraj", "Bowler", "India"),
            ("Glenn Maxwell", "All-rounder", "Australia"),
            ("Faf du Plessis", "Batter", "South Africa"),
            ("Dinesh Karthik", "Wicketkeeper", "India"),
            ("Cameron Green", "All-rounder", "Australia"),
            ("Yash Dayal", "Bowler", "India"),
        ]
    },
    "KKR": {
        "name": "Kolkata Knight Riders",
        "color": "#9b59b6",
        "players": [
            ("Shreyas Iyer", "Batter", "India"),
            ("Rinku Singh", "Batter", "India"),
            ("Andre Russell", "All-rounder", "West Indies"),
            ("Sunil Narine", "All-rounder", "West Indies"),
            ("Varun Chakravarthy", "Bowler", "India"),
            ("Venkatesh Iyer", "All-rounder", "India"),
            ("Phil Salt", "Wicketkeeper", "England"),
            ("Mitchell Starc", "Bowler", "Australia"),
        ]
    },
    "SRH": {
        "name": "Sunrisers Hyderabad",
        "color": "#f07822",
        "players": [
            ("Pat Cummins", "Bowler", "Australia"),
            ("Travis Head", "Batter", "Australia"),
            ("Abhishek Sharma", "All-rounder", "India"),
            ("Heinrich Klaasen", "Wicketkeeper", "South Africa"),
            ("Aiden Markram", "All-rounder", "South Africa"),
            ("Bhuvneshwar Kumar", "Bowler", "India"),
            ("Nitish Kumar Reddy", "All-rounder", "India"),
            ("T Natarajan", "Bowler", "India"),
        ]
    },
    "RR": {
        "name": "Rajasthan Royals",
        "color": "#ed4b9b",
        "players": [
            ("Sanju Samson", "Wicketkeeper", "India"),
            ("Yashasvi Jaiswal", "Batter", "India"),
            ("Jos Buttler", "Wicketkeeper", "England"),
            ("Riyan Parag", "All-rounder", "India"),
            ("Ravichandran Ashwin", "All-rounder", "India"),
            ("Yuzvendra Chahal", "Bowler", "India"),
            ("Trent Boult", "Bowler", "New Zealand"),
            ("Shimron Hetmyer", "Batter", "West Indies"),
        ]
    },
    "DC": {
        "name": "Delhi Capitals",
        "color": "#2878c8",
        "players": [
            ("Rishabh Pant", "Wicketkeeper", "India"),
            ("Axar Patel", "All-rounder", "India"),
            ("Kuldeep Yadav", "Bowler", "India"),
            ("David Warner", "Batter", "Australia"),
            ("Prithvi Shaw", "Batter", "India"),
            ("Mitchell Marsh", "All-rounder", "Australia"),
            ("Anrich Nortje", "Bowler", "South Africa"),
            ("Ishant Sharma", "Bowler", "India"),
        ]
    },
    "PBKS": {
        "name": "Punjab Kings",
        "color": "#df3434",
        "players": [
            ("Shikhar Dhawan", "Batter", "India"),
            ("Arshdeep Singh", "Bowler", "India"),
            ("Liam Livingstone", "All-rounder", "England"),
            ("Sam Curran", "All-rounder", "England"),
            ("Jitesh Sharma", "Wicketkeeper", "India"),
            ("Kagiso Rabada", "Bowler", "South Africa"),
            ("Harpreet Brar", "All-rounder", "India"),
            ("Jonny Bairstow", "Wicketkeeper", "England"),
        ]
    },
    "GT": {
        "name": "Gujarat Titans",
        "color": "#3d5a80",
        "players": [
            ("Shubman Gill", "Batter", "India"),
            ("Rashid Khan", "Bowler", "Afghanistan"),
            ("Mohammed Shami", "Bowler", "India"),
            ("David Miller", "Batter", "South Africa"),
            ("Sai Sudharsan", "Batter", "India"),
            ("Rahul Tewatia", "All-rounder", "India"),
            ("Wriddhiman Saha", "Wicketkeeper", "India"),
            ("Vijay Shankar", "All-rounder", "India"),
        ]
    },
    "LSG": {
        "name": "Lucknow Super Giants",
        "color": "#29a9a5",
        "players": [
            ("KL Rahul", "Wicketkeeper", "India"),
            ("Nicholas Pooran", "Wicketkeeper", "West Indies"),
            ("Marcus Stoinis", "All-rounder", "Australia"),
            ("Ravi Bishnoi", "Bowler", "India"),
            ("Mayank Yadav", "Bowler", "India"),
            ("Quinton de Kock", "Wicketkeeper", "South Africa"),
            ("Krunal Pandya", "All-rounder", "India"),
            ("Deepak Hooda", "All-rounder", "India"),
        ]
    }
}

# =========================================================
# PLAYER DATA AND PHOTOS
# =========================================================

def get_team_players(team):
    players = []

    for i, item in enumerate(TEAMS[team]["players"]):
        players.append({
            "id": f"{team}_{i}",
            "name": item[0],
            "role": item[1],
            "country": item[2]
        })

    # Add fictional academy players to make an 11-player team.
    academy = [
        ("Academy Batter", "Batter", "India"),
        ("Academy Bowler", "Bowler", "India"),
        ("Academy All-rounder", "All-rounder", "India")
    ]

    while len(players) < 11:
        item = academy[(len(players) - 8) % len(academy)]
        players.append({
            "id": f"{team}_academy_{len(players)}",
            "name": item[0] + " " + str(len(players) - 7),
            "role": item[1],
            "country": item[2]
        })

    return players[:11]


@st.cache_data(ttl=86400, show_spinner=False)
def player_photo(name):
    try:
        url = (
            "https://en.wikipedia.org/api/rest_v1/page/summary/"
            + quote(name.replace(" ", "_"))
        )

        response = requests.get(
            url,
            timeout=5,
            headers={"User-Agent": "IPLDreamCricket/1.0"}
        )

        if response.ok:
            data = response.json()
            return data.get("thumbnail", {}).get("source")
    except Exception:
        pass

    return None


def show_player(name, width=150):
    photo = player_photo(name)

    if photo:
        st.image(photo, width=width)
    else:
        st.markdown(
            "<div style='font-size:65px;text-align:center'>🏏</div>",
            unsafe_allow_html=True
        )


# =========================================================
# MATCH STATE
# =========================================================

def fresh_innings(batting, bowling):
    return {
        "batting": batting,
        "bowling": bowling,
        "runs": 0,
        "wickets": 0,
        "balls": 0,
        "history": [],
        "batter_index": 0,
        "bowler_index": 0
    }


def overs_text(balls):
    return f"{balls // 6}.{balls % 6}"


def match_finished(innings):
    return innings["balls"] >= 30 or innings["wickets"] >= 10


def current_batter(innings):
    players = get_team_players(innings["batting"])
    index = min(innings["batter_index"], len(players) - 1)
    return players[index]


def current_bowler(innings):
    players = get_team_players(innings["bowling"])
    bowlers = [
        p for p in players
        if p["role"] in ("Bowler", "All-rounder")
    ]
    if not bowlers:
        bowlers = players

    return bowlers[innings["bowler_index"] % len(bowlers)]


# =========================================================
# BALL ENGINE
# =========================================================

def play_delivery(innings, batting_choice, direction, bowling_choice, line):
    is_user_batting = innings["batting"] == st.session_state.user_team

    # Outcome probabilities for the simplified game engine.
    if is_user_batting:
        weights = {
            "Defensive": [42, 33, 12, 4, 6, 2, 1],
            "Drive": [20, 27, 13, 5, 20, 12, 3],
            "Lofted": [15, 16, 8, 3, 18, 30, 10],
            "Pull": [18, 20, 12, 5, 20, 18, 7],
            "Sweep": [24, 24, 14, 5, 18, 12, 3]
        }

        values = [0, 1, 2, 3, 4, 6, "W"]
        selected_weights = weights[batting_choice]

        outcome = random.choices(
            values,
            weights=selected_weights
        )[0]

        # Direction slightly influences the chance of boundaries.
        if direction == "Straight" and outcome == 3:
            outcome = 4

    else:
        # User is bowling.
        weights = {
            "Fast": [22, 31, 13, 4, 16, 8, 6],
            "Swing": [27, 28, 13, 4, 13, 7, 8],
            "Spin": [29, 27, 15, 4, 12, 7, 6],
            "Yorker": [35, 27, 12, 3, 10, 4, 9],
            "Slower": [25, 30, 15, 4, 14, 6, 6]
        }

        values = [0, 1, 2, 3, 4, 6, "W"]
        selected_weights = weights[bowling_choice]

        outcome = random.choices(
            values,
            weights=selected_weights
        )[0]

        if bowling_choice == "Yorker" and line == "Stumps":
            outcome = random.choices(
                [0, 1, 2, 4, 6, "W"],
                weights=[32, 25, 12, 10, 4, 17]
            )[0]

    innings["balls"] += 1

    batter = current_batter(innings)
    bowler = current_bowler(innings)

    if outcome == "W":
        innings["wickets"] += 1
        innings["batter_index"] += 1
        message = f"🔴 WICKET! {batter['name']} is OUT!"
        score = "W"
    else:
        innings["runs"] += outcome
        score = str(outcome)

        if outcome == 6:
            message = "🚀 SIX! What a shot!"
        elif outcome == 4:
            message = "🔥 FOUR! Beautiful boundary!"
        elif outcome == 0:
            message = "Dot ball. Good bowling!"
        else:
            message = f"{outcome} run(s) scored."

    innings["history"].append({
        "over": overs_text(innings["balls"]),
        "batter": batter["name"],
        "bowler": bowler["name"],
        "score": score,
        "message": message,
        "direction": direction if is_user_batting else line,
        "shot": batting_choice if is_user_batting else bowling_choice
    })

    # Rotate bowler every over.
    if innings["balls"] % 6 == 0:
        innings["bowler_index"] += 1

    return message


# =========================================================
# MATCH FLOW
# =========================================================

def start_match(team1, team2, choice):
    if choice == "Bat first":
        first = fresh_innings(team1, team2)
    else:
        first = fresh_innings(team2, team1)

    st.session_state.match = {
        "team1": team1,
        "team2": team2,
        "innings_number": 1,
        "innings": first,
        "first_score": None,
        "target": None,
        "result": None,
        "last_message": "Match started. Play the first ball!"
    }


def handle_ball(shot, direction, delivery, line):
    match = st.session_state.match
    innings = match["innings"]

    message = play_delivery(
        innings,
        shot,
        direction,
        delivery,
        line
    )

    match["last_message"] = message

    if match["innings_number"] == 2:
        if innings["runs"] >= match["target"]:
            match["result"] = (
                f"{innings['batting']} won by "
                f"{10 - innings['wickets']} wickets!"
            )
        elif match_finished(innings):
            first_score = match["first_score"]

            if innings["runs"] > first_score:
                match["result"] = f"{innings['batting']} won!"
            elif innings["runs"] == first_score:
                match["result"] = "Match tied!"
            else:
                match["result"] = (
                    f"{innings['bowling']} won by "
                    f"{first_score - innings['runs']} runs!"
                )

    if match["innings_number"] == 1 and match_finished(innings):
        match["first_score"] = innings["runs"]
        match["target"] = innings["runs"] + 1
        match["innings_number"] = 2

        match["innings"] = fresh_innings(
            innings["bowling"],
            innings["batting"]
        )

        match["last_message"] = (
            f"First innings completed! Target: {match['target']}. "
            "Second innings begins!"
        )

    st.session_state.match = match


# =========================================================
# INITIALIZE SESSION
# =========================================================

if "user_team" not in st.session_state:
    st.session_state.user_team = "RCB"

if "match" not in st.session_state:
    st.session_state.match = None

if "completed_matches" not in st.session_state:
    st.session_state.completed_matches = []

if "points" not in st.session_state:
    st.session_state.points = {
        t: {"P": 0, "W": 0, "L": 0, "Pts": 0}
        for t in TEAMS
    }

# =========================================================
# HEADER
# =========================================================

st.markdown("""
<div class="game-title">
    <h1>🏏 IPL DREAM CRICKET</h1>
    <p>Rotate • Bat • Bowl • Win</p>
</div>
""", unsafe_allow_html=True)

# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("🏆 DREAM CRICKET")

page = st.sidebar.radio(
    "Game Menu",
    [
        "Home",
        "Play Match",
        "My Team",
        "Points Table",
        "Match History"
    ]
)

st.sidebar.divider()

st.sidebar.write("### Select Your Franchise")

selected_user_team = st.sidebar.selectbox(
    "Your team",
    list(TEAMS.keys()),
    index=list(TEAMS.keys()).index(st.session_state.user_team),
    format_func=lambda t: f"{t} - {TEAMS[t]['name']}"
)

if selected_user_team != st.session_state.user_team:
    st.session_state.user_team = selected_user_team
    st.session_state.match = None
    st.rerun()

st.sidebar.caption("Streamlit cricket game prototype")

# =========================================================
# HOME
# =========================================================

if page == "Home":
    st.header("Welcome to IPL Dream Cricket")

    a, b, c = st.columns(3)

    a.metric("Your Franchise", st.session_state.user_team)
    b.metric("Teams", len(TEAMS))
    c.metric("Match Format", "5 Overs")

    st.info(
        "Select Play Match to begin. Choose your opponent and decide "
        "whether to bat or bowl first."
    )

    st.subheader("Game Features")

    features = [
        "🏟️ Rotatable cricket stadium",
        "📱 Wide landscape-style game layout",
        "🏏 Five batting shot types",
        "🎯 Five bowling types",
        "🧭 Shot direction and bowling line",
        "📊 Live scoreboard and commentary",
        "🏆 IPL teams and points table",
        "👤 Player profiles and available photos"
    ]

    for feature in features:
        st.write(feature)

# =========================================================
# PLAY MATCH
# =========================================================

elif page == "Play Match":
    st.header("🏏 Match Arena")

    if st.session_state.match is None:
        st.subheader("Create a Match")

        col1, col2 = st.columns(2)

        with col1:
            team1 = st.selectbox(
                "Your Team",
                list(TEAMS.keys()),
                index=list(TEAMS.keys()).index(st.session_state.user_team),
                format_func=lambda t: f"{t} - {TEAMS[t]['name']}"
            )

        with col2:
            opponents = [t for t in TEAMS if t != team1]

            team2 = st.selectbox(
                "Opponent",
                opponents,
                format_func=lambda t: f"{t} - {TEAMS[t]['name']}"
            )

        batting_first = st.radio(
            "Choose toss decision",
            ["Bat first", "Bowl first"],
            horizontal=True
        )

        if st.button("🚀 START MATCH", type="primary"):
            start_match(team1, team2, batting_first)
            st.rerun()

        st.stop()

    match = st.session_state.match
    innings = match["innings"]

    # Prevent another match while current one is unfinished.
    st.subheader(
        f"{match['team1']} vs {match['team2']}"
    )

    # Camera and landscape controls.
    st.markdown("### 🎥 Stadium Camera")

    camera_angle = st.slider(
        "Rotate camera",
        min_value=0,
        max_value=360,
        value=0,
        step=5
    )

    zoom = st.slider(
        "Camera zoom",
        min_value=70,
        max_value=120,
        value=100,
        step=5
    )

    # Rotatable stadium view.
    stadium_html = f"""
    <html>
    <head>
    <style>
    body {{
        margin:0;
        background:#071b2d;
        overflow:hidden;
        font-family:Arial;
    }}
    .scene {{
        height:390px;
        width:100%;
        display:flex;
        justify-content:center;
        align-items:center;
        overflow:hidden;
        background:linear-gradient(#102c49,#071b2d);
        border-radius:18px;
    }}
    .ground {{
        width:520px;
        height:300px;
        border-radius:50%;
        background:radial-gradient(ellipse,#49a65a 0%,#218047 65%,#14532d 100%);
        border:9px solid #b5d7a2;
        position:relative;
        transform:rotate({camera_angle}deg) scale({zoom/100});
        transition:transform .4s ease;
        box-shadow:0 0 30px #000;
    }}
    .pitch {{
        position:absolute;
        left:43%;
        top:35%;
        width:14%;
        height:30%;
        background:#d5bd88;
        border:3px solid #f1dfb4;
        border-radius:4px;
    }}
    .crease {{
        position:absolute;
        width:90%;
        height:3px;
        background:white;
        left:5%;
    }}
    .crease.one {{top:15%;}}
    .crease.two {{bottom:15%;}}
    .player {{
        position:absolute;
        font-size:25px;
        filter:drop-shadow(1px 2px 2px #222);
    }}
    .p1 {{left:48%;top:28%;}}
    .p2 {{left:48%;top:63%;}}
    .p3 {{left:18%;top:25%;}}
    .p4 {{left:75%;top:23%;}}
    .p5 {{left:17%;top:70%;}}
    .p6 {{left:75%;top:70%;}}
    .ball {{
        position:absolute;
        left:52%;
        top:48%;
        font-size:17px;
    }}
    .boundary {{
        position:absolute;
        border:2px dashed #e8f5e9;
        inset:8%;
        border-radius:50%;
    }}
    </style>
    </head>
    <body>
      <div class="scene">
        <div class="ground">
          <div class="boundary"></div>
          <div class="pitch">
            <div class="crease one"></div>
            <div class="crease two"></div>
          </div>
          <div class="player p1">🏏</div>
          <div class="player p2">🏏</div>
          <div class="player p3">🧍</div>
          <div class="player p4">🧍</div>
          <div class="player p5">🧍</div>
          <div class="player p6">🧍</div>
          <div class="ball">🔴</div>
        </div>
      </div>
    </body>
    </html>
    """

    components.html(stadium_html, height=400, scrolling=False)

    # Scoreboard.
    st.markdown("### 📊 LIVE SCOREBOARD")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Batting", innings["batting"])
    col2.metric(
        "Score",
        f"{innings['runs']}/{innings['wickets']}"
    )
    col3.metric("Overs", overs_text(innings["balls"]))
    col4.metric(
        "Target",
        str(match["target"]) if match["target"] else "-"
    )

    st.progress(min(innings["balls"] / 30, 1.0))

    if match["innings_number"] == 2:
        remaining = max(0, match["target"] - innings["runs"])
        balls_left = max(0, 30 - innings["balls"])

        st.info(
            f"Need {remaining} runs from {balls_left} balls."
        )

    # Current players.
    batter = current_batter(innings)
    bowler = current_bowler(innings)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🏏 Current Batter")
        show_player(batter["name"], 130)
        st.write(f"**{batter['name']}**")
        st.caption(batter["role"])

    with col2:
        st.markdown("### 🎯 Current Bowler")
        show_player(bowler["name"], 130)
        st.write(f"**{bowler['name']}**")
        st.caption(bowler["role"])

    st.divider()

    is_user_batting = innings["batting"] == st.session_state.user_team

    if not match["result"]:
        if is_user_batting:
            st.subheader("🏏 BATTING CONTROLS")

            shot = st.selectbox(
                "Choose batting shot",
                ["Defensive", "Drive", "Lofted", "Pull", "Sweep"]
            )

            direction = st.selectbox(
                "Choose shot direction",
                [
                    "Straight",
                    "Off side",
                    "Leg side",
                    "Fine leg",
                    "Cover",
                    "Mid wicket"
                ]
            )

            st.caption(
                "Tip: Lofted shots have more boundary potential "
                "but a greater chance of losing your wicket."
            )

            if st.button("🏏 PLAY SHOT", type="primary"):
                handle_ball(
                    shot,
                    direction,
                    "Fast",
                    "Stumps"
                )
                st.rerun()

        else:
            st.subheader("🎯 BOWLING CONTROLS")

            bowling = st.selectbox(
                "Choose bowling type",
                ["Fast", "Swing", "Spin", "Yorker", "Slower"]
            )

            line = st.selectbox(
                "Choose bowling line",
                ["Stumps", "Off stump", "Leg stump", "Wide line"]
            )

            st.caption(
                "Tip: A yorker at the stumps can increase "
                "your chance of taking a wicket."
            )

            if st.button("🎯 BOWL BALL", type="primary"):
                handle_ball(
                    "Defensive",
                    "Straight",
                    bowling,
                    line
                )
                st.rerun()

        st.write(f"**Last ball:** {match['last_message']}")

    else:
        st.success("🏆 " + match["result"])

        st.subheader("Match Summary")

        first_score = match["first_score"]
        second_score = innings["runs"]

        st.write(f"First innings score: **{first_score}**")
        st.write(f"Second innings score: **{second_score}**")

        if not match.get("saved"):
            winner = (
                match["team1"]
                if match["team1"] in match["result"]
                else match["team2"]
            )

            p1 = st.session_state.points[match["team1"]]
            p2 = st.session_state.points[match["team2"]]

            p1["P"] += 1
            p2["P"] += 1

            if "tied" in match["result"].lower():
                p1["Pts"] += 1
                p2["Pts"] += 1
            else:
                st.session_state.points[winner]["W"] += 1
                st.session_state.points[winner]["Pts"] += 2

                loser = (
                    match["team2"]
                    if winner == match["team1"]
                    else match["team1"]
                )
                st.session_state.points[loser]["L"] += 1

            st.session_state.completed_matches.append({
                "Date": datetime.now().strftime("%d-%m-%Y %H:%M"),
                "Team 1": match["team1"],
                "Team 2": match["team2"],
                "First Score": first_score,
                "Second Score": second_score,
                "Result": match["result"]
            })

            match["saved"] = True

        if st.button("🔄 NEW MATCH"):
            st.session_state.match = None
            st.rerun()

    # Ball commentary.
    st.divider()
    st.subheader("🗣️ BALL-BY-BALL COMMENTARY")

    for item in reversed(innings["history"][-12:]):
        st.write(
            f"**{item['over']}** | {item['batter']} | "
            f"{item['score']} | {item['message']}"
        )

    # Scorecard.
    with st.expander("View complete ball history"):
        if innings["history"]:
            st.dataframe(
                innings["history"],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No balls played yet.")

    if st.button("❌ Exit Match"):
        st.session_state.match = None
        st.rerun()

# =========================================================
# MY TEAM
# =========================================================

elif page == "My Team":
    team = st.session_state.user_team

    st.header(f"🏆 {TEAMS[team]['name']}")
    st.caption("Sample game squad")

    players = get_team_players(team)

    for start in range(0, len(players), 3):
        cols = st.columns(3)

        for col, player in zip(cols, players[start:start + 3]):
            with col:
                with st.container(border=True):
                    show_player(player["name"], 140)
                    st.write(f"**{player['name']}**")
                    st.caption(player["role"])
                    st.caption(player["country"])

# =========================================================
# POINTS TABLE
# =========================================================

elif page == "Points Table":
    st.header("🏆 IPL Points Table")

    rows = []

    for team, data in st.session_state.points.items():
        rows.append({
            "Team": team,
            "Played": data["P"],
            "Won": data["W"],
            "Lost": data["L"],
            "Points": data["Pts"]
        })

    rows.sort(
        key=lambda x: (x["Points"], x["Won"]),
        reverse=True
    )

    for i, row in enumerate(rows):
        row["Position"] = i + 1

    st.dataframe(
        rows,
        use_container_width=True,
        hide_index=True
    )

# =========================================================
# MATCH HISTORY
# =========================================================

elif page == "Match History":
    st.header("📜 Match History")

    if st.session_state.completed_matches:
        st.dataframe(
            st.session_state.completed_matches,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No completed matches yet.")

# =========================================================
# FOOTER
# =========================================================

st.sidebar.divider()
st.sidebar.caption("IPL Dream Cricket")
st.sidebar.caption("Unofficial cricket game prototype")
