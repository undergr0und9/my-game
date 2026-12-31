import random
import os
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)

FAMILY = ["Mommy", "Daddy", "Aisha", "Ruka", "Lekan", "Fausat", "Mercy", "Hawa"]
ROUNDS = 10
players = {}
state = {"phase": "lobby", "qi": 0, "answered": {}, "deck": [], "result": ""}


def vote(text):
    return {"q": text, "options": FAMILY, "vote": True}


questions = [
    {"q": "What is the capital of Nigeria?", "options": ["Lagos", "Abuja", "Kano", "Ibadan"], "answer": "Abuja"},
    {"q": "How many days are in a week?", "options": ["5", "6", "7", "8"], "answer": "7"},
    {"q": "Which planet is closest to the sun?", "options": ["Venus", "Earth", "Mercury", "Mars"], "answer": "Mercury"},
    {"q": "How many continents are there?", "options": ["5", "6", "7", "8"], "answer": "7"},
    {"q": "Which is the biggest ocean?", "options": ["Atlantic", "Pacific", "Indian", "Arctic"], "answer": "Pacific"},
    {"q": "What colour do you get from mixing blue and yellow?", "options": ["Green", "Purple", "Orange", "Pink"], "answer": "Green"},
    {"q": "How many legs does a spider have?", "options": ["6", "8", "10", "12"], "answer": "8"},
    {"q": "What is 7 times 8?", "options": ["54", "56", "58", "64"], "answer": "56"},
    {"q": "Which animal is the biggest in the world?", "options": ["Elephant", "Giraffe", "Blue whale", "Shark"], "answer": "Blue whale"},
    {"q": "What do bees make?", "options": ["Milk", "Honey", "Butter", "Sugar"], "answer": "Honey"},
    {"q": "What do you call a sleeping bull?", "options": ["A bulldozer", "A cow", "A snorer", "A bullfrog"], "answer": "A bulldozer"},
    {"q": "Which food is a Nigerian party favourite?", "options": ["Jollof rice", "Pizza", "Sushi", "Pasta"], "answer": "Jollof rice"},
    vote("Who is the best driver in the family?"),
    vote("Who hates going out the most?"),
    vote("Who wakes up the latest?"),
    vote("Who takes the longest midday nap?"),
    vote("Who takes the longest to get ready?"),
    vote("Who is the best cook?"),
    vote("Who would win a dance battle?"),
    vote("Who falls asleep first during a movie?"),
    vote("Who is the funniest?"),
    vote("Who loves taking selfies the most?"),
    vote("Who is most likely to forget their phone?"),
    vote("Who would survive longest on a deserted island?"),
]

STYLE = """
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  body { margin: 0; font-family: sans-serif; text-align: center; color: white;
         background: linear-gradient(135deg, #667eea, #764ba2); min-height: 100vh; }
  .banner { background: #ff9f1c; padding: 18px; font-size: 26px; font-weight: bold; }
  .card { margin: 20px auto; width: 90%; max-width: 500px; padding: 20px;
          background: rgba(255,255,255,0.15); border-radius: 20px; font-size: 20px; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  input, button { font-size: 22px; padding: 14px; border-radius: 12px; border: none; margin: 8px 0; }
  button { background: white; color: #333; font-weight: bold; }
  a.btn { display: block; padding: 14px 6px; background: white; color: #333;
          border-radius: 14px; text-decoration: none; font-size: 20px; font-weight: bold; }
</style>
<div class="banner">🎉 Family Quiz Night 🎉</div>
<div style="position: fixed; bottom: 8px; width: 100%; text-align: center; opacity: 0.6; font-size: 16px;">Made by Emmanuel</div>
"""

JOIN = STYLE + """
<div class="card">
  <h2>Join the game</h2>
  <form method="post">
    <input name="name" placeholder="Your name" required><br>
    <button type="submit">Join</button>
  </form>
</div>
"""

PLAY = STYLE + """
<meta http-equiv="refresh" content="2">
<div class="card">
  <p>Playing as <b>{{ name }}</b></p>
  {% if phase == "lobby" %}
    <h2>Players in the room</h2>
    {% for p, s in ranking %}<p>⭐ {{ p }}</p>{% endfor %}
    <a class="btn" href="/start?name={{ name|urlencode }}">Start game</a>
  {% elif phase == "question" %}
    <h3>Question {{ qn + 1 }} of {{ total }}</h3>
    <h2>{{ q.q }}</h2>
    {% if name in answered %}
      <p>Answer locked in! Waiting for the others...</p>
    {% else %}
      <div class="grid">
      {% for option in q.options %}
        <a class="btn" href="/answer?name={{ name|urlencode }}&pick={{ option|urlencode }}">{{ option }}</a>
      {% endfor %}
      </div>
    {% endif %}
  {% elif phase == "reveal" %}
    <h1>{{ result }}</h1>
    <h3>Scoreboard</h3>
    {% for p, s in ranking %}<p>{{ p }}: {{ s }}</p>{% endfor %}
    <a class="btn" href="/next?name={{ name|urlencode }}">Next</a>
  {% else %}
    <h1>Game over!</h1>
    {% for p, s in ranking %}<p>{{ loop.index }}. {{ p }}: {{ s }}</p>{% endfor %}
    <a class="btn" href="/restart?name={{ name|urlencode }}">Play again</a>
  {% endif %}
</div>
"""


def finish():
    q = state["deck"][state["qi"]]
    answered = state["answered"]
    if q.get("vote"):
        counts = {}
        for pick in answered.values():
            counts[pick] = counts.get(pick, 0) + 1
        top = max(counts.values())
        winners = [o for o, c in counts.items() if c == top]
        for n, pick in answered.items():
            if pick in winners:
                players[n] += 1
        state["result"] = "Most votes: " + " and ".join(winners)
    else:
        for n, pick in answered.items():
            if pick == q["answer"]:
                players[n] += 1
        state["result"] = "The answer was " + q["answer"]
    state["phase"] = "reveal"


@app.route("/", methods=["GET", "POST"])
def join():
    if request.method == "POST":
        name = request.form["name"].strip()
        if name:
            players.setdefault(name, 0)
            return redirect("/play?name=" + name)
    return render_template_string(JOIN)


@app.route("/play")
def play():
    name = request.args.get("name", "")
    if name not in players:
        return redirect("/")
    phase = state["phase"]
    q = None
    if phase in ("question", "reveal"):
        q = state["deck"][state["qi"]]
    ranking = sorted(players.items(), key=lambda x: -x[1])
    return render_template_string(PLAY, name=name, phase=phase, q=q, qn=state["qi"],
                                  total=len(state["deck"]), answered=state["answered"],
                                  ranking=ranking, result=state["result"])


@app.route("/start")
def start():
    if state["phase"] == "lobby":
        for n in players:
            players[n] = 0
        state["deck"] = random.sample(questions, min(ROUNDS, len(questions)))
        state["qi"] = 0
        state["answered"] = {}
        state["phase"] = "question"
    return redirect("/play?name=" + request.args.get("name", ""))


@app.route("/answer")
def answer():
    name = request.args.get("name", "")
    pick = request.args.get("pick", "")
    if state["phase"] == "question" and name in players and name not in state["answered"]:
        state["answered"][name] = pick
        if len(state["answered"]) >= len(players):
            finish()
    return redirect("/play?name=" + name)


@app.route("/next")
def next_question():
    if state["phase"] == "reveal":
        state["qi"] += 1
        state["answered"] = {}
        if state["qi"] >= len(state["deck"]):
            state["phase"] = "end"
        else:
            state["phase"] = "question"
    return redirect("/play?name=" + request.args.get("name", ""))


@app.route("/restart")
def restart():
    state["phase"] = "lobby"
    return redirect("/play?name=" + request.args.get("name", ""))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
