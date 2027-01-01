import random
import os
import time
import threading
from functools import wraps
from urllib.parse import urlencode
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)

FAMILY = ["Mommy", "Daddy", "Aisha", "Ruka", "Lekan", "Fausat", "Mercy", "Hawa"]
ROUNDS = 10
SECONDS = 15
GRACE = 2
IDLE = 120
EMPTY_ROOM = 600
rooms = {}
lock = threading.RLock()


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
<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;800&display=swap" rel="stylesheet">
<style>
  * { box-sizing: border-box; }
  body { margin: 0; min-height: 100vh; padding: 12px; color: #1f1547; text-align: center;
         font-family: Poppins, system-ui, sans-serif; overflow-x: hidden;
         background: radial-gradient(circle at 0 70%, #ded6fc 0 90px, transparent 91px),
                     radial-gradient(circle at 100% 30%, #ded6fc 0 70px, transparent 71px), #f1eefe; }
  main { max-width: 560px; margin: auto; }
  .top { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-bottom: 12px; }
  .brand { font-size: 24px; font-weight: 800; margin-right: auto; }
  .brand span { color: #6d28d9; }
  .chip { background: #e9e3fd; border-radius: 30px; padding: 7px 13px; font-weight: 600; font-size: 14px; }
  details { position: relative; }
  summary { cursor: pointer; list-style: none; }
  .menu { position: absolute; left: 0; top: calc(100% + 6px); z-index: 5; width: 240px;
          max-width: calc(100vw - 24px); max-height: 60vh; overflow-y: auto; padding: 6px; text-align: left;
          background: #f6f2ff; border: 1px solid #ddd6fe; border-radius: 18px; box-shadow: 0 10px 26px #4c1d9533; }
  .person { display: flex; align-items: center; gap: 10px; min-height: 48px; padding: 6px 8px;
            color: #3b1a7e; font-size: 16px; font-weight: 600; }
  .person + .person { border-top: 1px solid #ddd6fe; }
  .person:hover, .person:active { background: #e9e0ff; }
  .avatar { flex: none; width: 34px; height: 34px; border-radius: 50%; display: grid; place-items: center;
            color: white; background: linear-gradient(140deg, #8b5cf6, #4c1dbf); }
  .pname { flex: 1; min-width: 0; overflow-wrap: anywhere; }
  .you { font-size: 12px; background: #ddd0ff; border-radius: 10px; padding: 2px 8px; }
  .trophy { font-size: 84px; animation: pop .8s ease-out; }
  @keyframes pop { 0% { transform: scale(0); } 70% { transform: scale(1.25); } }
  .winner { font-size: 30px; margin: 4px 0; overflow-wrap: anywhere; }
  .runner { background: #ffffff26; border-radius: 16px; padding: 10px; margin-top: 8px;
            font-weight: 600; overflow-wrap: anywhere; }
  .card { background: #fbfaff; border-radius: 22px; padding: 18px; margin-bottom: 14px;
          box-shadow: 0 6px 18px #4c1d9526; }
  .hero { position: relative; overflow: hidden; color: white;
          background: linear-gradient(140deg, #8b5cf6, #4c1dbf 60%, #3b1a9e); }
  .hero::after { content: "👑"; position: absolute; right: 8px; top: 0; font-size: 70px; opacity: .15; }
  .count { display: inline-block; float: left; background: #0003; border-radius: 20px;
           padding: 4px 12px; font-size: 14px; font-weight: 600; }
  .qicon { clear: both; font-size: 42px; }
  .bar { height: 14px; background: #ffffff38; border-radius: 7px; overflow: hidden; }
  .fill { height: 100%; border-radius: 7px; background: #a66bff; animation: drain linear forwards; }
  @keyframes drain { to { width: 0; } }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 14px; }
  input, button, a.btn { font: 600 18px Poppins, system-ui, sans-serif; border-radius: 30px;
                         padding: 13px; margin: 6px 0; max-width: 100%; }
  input { border: 2px solid #ddd6fe; width: 100%; }
  button, a.btn { display: block; width: 100%; border: 0; color: white; cursor: pointer; text-decoration: none;
                  background: linear-gradient(#6d35e8, #4c1dbf); box-shadow: 0 5px 12px #4c1d9540; }
  button:disabled { opacity: .45; }
  .grid button { margin: 0; color: #1f1547; background: white; border: 2px solid #e4defa;
                 border-radius: 18px; overflow-wrap: anywhere; }
  .grid button.picked { border-color: #8b3cf7; background: #f1e6ff; box-shadow: 0 0 0 2px #8b3cf7; }
  a.btn.plain { background: white; color: #4c1dbf; }
  .flash { position: fixed; inset: 0; background: #22c55e; opacity: 0; pointer-events: none;
           animation: flash 1s ease-out; z-index: 9; }
  @keyframes flash { 20% { opacity: .75; } }
  .wrong { background: #dc2626; animation: shake .6s; }
  @keyframes shake { 20%, 60% { transform: translateX(-14px); } 40%, 80% { transform: translateX(14px); } }
  table { width: 100%; border-collapse: collapse; font-size: 15px; }
  td, th { padding: 7px 4px; border-bottom: 1px solid #ebe7fa; overflow-wrap: anywhere; }
  th { color: #7168a8; font-size: 13px; }
  tr.first { background: #ffefc7; }
  footer { color: #7168a8; font-size: 14px; padding: 8px; }
</style>
"""

JOIN = STYLE + """
<main>
<div class="top"><div class="brand">🎮 Quiz<span>Game</span></div></div>
<div class="card">
  <h2>Join the game</h2>
  {% if message %}<p><b>{{ message }}</b></p>{% endif %}
  {% if code %}<h1>{{ code }}</h1>{% endif %}
  <form method="post">
    <input name="name" placeholder="Your name" value="{{ name }}" maxlength="20" required>
    <input name="room" placeholder="Room code" value="{{ code }}" maxlength="4" autocapitalize="characters">
    <button name="action" value="join">Join</button>
    <button name="action" value="create" formnovalidate>Create new room</button>
  </form>
</div>
<footer>Made by Emmanuel</footer>
</main>
"""

PLAY = STYLE + """
{% set icons = {"Mommy": "👩", "Daddy": "👑", "Aisha": "⭐", "Ruka": "🍴", "Lekan": "❤️",
                "Fausat": "⚡", "Mercy": "🌸", "Hawa": "🌙"} %}
<main>
<div class="top">
  <div class="brand">🎮 Quiz<span>Game</span></div>
  <div class="chip">Room <b>{{ code }}</b></div>
  <details id="people">
    <summary class="chip">👤 {{ name }} ▾</summary>
    <div class="menu" ontouchstart="">
      {% for p in [name] + (r.players|reject("equalto", name)|list) %}
        <div class="person"><span class="avatar">{{ p[0]|upper }}</span><span class="pname">{{ p }}</span>
        {% if p == name %}<span class="you">You</span>{% endif %}</div>
      {% endfor %}
    </div>
  </details>
  <div class="chip">🔥 Streak: {{ r.streaks.get(name, 0) }}</div>
</div>

<div class="card hero {% if phase == 'reveal' and name not in r.right %}wrong{% endif %}">
  {% if phase == "lobby" %}
    <h2>Room code: {{ code }}</h2>
    <p>Share it so others can join.</p>
  {% elif phase == "question" %}
    <div class="count">Question {{ r.qi + 1 }} of {{ r.deck|length }}</div>
    <div class="qicon">{{ "👨‍🍳" if "cook" in q.q else ("🗳️" if q.vote else "🧠") }}</div>
    <h2>{{ q.q }}</h2>
    <div class="bar"><div class="fill" style="width: {{ left / seconds * 100 }}%; animation-duration: {{ left }}s;"></div></div>
  {% elif phase == "reveal" %}
    <div class="count">Question {{ r.qi + 1 }} of {{ r.deck|length }}</div>
    <div class="qicon">{{ "✅" if name in r.right else "❌" }}</div>
    <h2>{{ "You got it!" if name in r.right else "Not this time" }}</h2>
    <p>{{ r.result }}</p>
    {% if name in r.right %}<div class="flash"></div>{% endif %}
  {% else %}
    {% set best = ranking[0][1] %}
    <div>🎉 ✨ 🎊</div>
    <div class="trophy">🏆</div>
    <p>{{ "Joint winners" if ranking|selectattr(1, "equalto", best)|list|length > 1 else "Winner" }}</p>
    {% for p, score in ranking if score == best %}<div class="winner">{{ p }}</div>{% endfor %}
    <p>{{ best }} points</p>
    {% for p, score in ranking %}
      {% set place = (ranking|selectattr(1, "gt", score)|list|length) + 1 %}
      {% if place in [2, 3] %}<div class="runner">{{ "🥈" if place == 2 else "🥉" }} {{ p }}: {{ score }}</div>{% endif %}
    {% endfor %}
  {% endif %}
</div>

{% if phase == "lobby" %}
  <div class="card">
    <h3>Players in the room</h3>
    {% for p in r.players %}<p>⭐ {{ p }}</p>{% endfor %}
    {% if r.phase == "lobby" %}<a class="btn" href="/start?{{ me }}">Start game</a>
    {% else %}<p>A game is in progress. You’ll play in the next round.</p>{% endif %}
  </div>
{% elif phase == "question" %}
  {% if name in r.answered %}
    <div class="card">Answer locked in! Waiting for the others...</div>
  {% else %}
    <div class="grid">
    {% for option in q.options %}
      <button type="button" class="option" data-pick="{{ option }}">{{ icons.get(option, ["🔷", "🟡", "🔺", "🟩"][loop.index0 % 4]) }} {{ option }}</button>
    {% endfor %}
    </div>
    <button id="submit" type="button" disabled>➤ Submit Answer</button>
  {% endif %}
{% elif phase == "reveal" %}
  <a class="btn" href="/next?{{ me }}&qi={{ r.qi }}">Next</a>
{% endif %}

{% if phase != "lobby" %}
  <div class="card">
    <h3>🏆 Scoreboard</h3>
    <table>
      <tr><th>#</th><th>Player</th><th>Score</th><th>Streak</th></tr>
      {% for p, score in ranking %}
        <tr class="{{ 'first' if loop.first }}"><td>{{ ["🥇", "🥈", "🥉"][loop.index0] if loop.index <= 3 else loop.index }}</td>
        <td>{{ p }}</td><td>{{ score }}</td><td>🔥 {{ r.streaks.get(p, 0) }}</td></tr>
      {% endfor %}
    </table>
  </div>
  <a class="btn plain" href="/restart?{{ me }}">{{ "Play again" if phase == "end" else "Restart" }}</a>
{% endif %}
<a class="btn plain" href="/leave?{{ me }}">Leave</a>
<footer>Made by Emmanuel</footer>
</main>
<script>
  const seen = {{ version|tojson }};
  const me = {{ me|tojson }};
  const key = "pick:" + me + ":" + {{ (r.qi ~ ":" ~ r.deadline)|tojson }};
  const load = k => { try { return sessionStorage.getItem(k); } catch (e) { return null; } };
  const save = (k, v) => { try { sessionStorage.setItem(k, v); } catch (e) {} };

  // keep the dropdown open across page refreshes
  const people = document.getElementById("people");
  people.open = load("open:" + me) === "1";
  people.addEventListener("toggle", () => save("open:" + me, people.open ? "1" : "0"));

  const menu = people.querySelector(".menu");
  const fit = () => {
    if (!people.open) return;
    menu.style.marginLeft = "0px";
    const over = menu.getBoundingClientRect().right - (document.documentElement.clientWidth - 12);
    if (over > 0) menu.style.marginLeft = -over + "px";
  };
  people.addEventListener("toggle", fit);
  addEventListener("resize", fit);
  fit();

  let sending = false;
  const submit = document.getElementById("submit");
  if (submit) {
    let pick = null;
    const options = document.querySelectorAll(".option");
    const choose = value => {
      pick = value;
      options.forEach(b => b.classList.toggle("picked", b.dataset.pick === value));
      submit.disabled = false;
      save(key, value);
    };
    const send = () => {
      if (sending || pick === null) return;
      sending = true;
      submit.disabled = true;
      location.href = "/answer?" + me + "&qi={{ r.qi }}&pick=" + encodeURIComponent(pick);
    };
    options.forEach(b => b.onclick = () => choose(b.dataset.pick));
    if (load(key)) choose(load(key));
    submit.onclick = send;
    setTimeout(send, {{ (left * 1000)|int }});
  }

  setInterval(async () => {
    try {
      const res = await fetch("/status?" + me, {cache: "no-store"});
      if (res.ok && await res.text() !== seen && !sending) location.reload();
    } catch (e) {}
  }, 1000);
</script>
"""


def locked(view):
    @wraps(view)
    def wrapper():
        with lock:
            return view()
    return wrapper


def new_room():
    while True:
        code = "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ", k=4))
        if code not in rooms:
            break
    rooms[code] = {"players": {}, "streaks": {}, "seen": {}, "playing": set(), "phase": "lobby",
                   "qi": 0, "deck": [], "answered": {}, "right": [], "result": "",
                   "deadline": 0, "used": time.time()}
    return code


def remove(r, name):
    for key in ("players", "streaks", "seen", "answered"):
        r[key].pop(name, None)
    r["playing"].discard(name)


def finish(r):
    q = r["deck"][r["qi"]]
    answered = r["answered"]
    if q.get("vote"):
        picks = list(answered.values())
        top = max((picks.count(p) for p in picks), default=0)
        winners = sorted({p for p in picks if picks.count(p) == top})
        r["result"] = "Most votes: " + " and ".join(winners) if winners else "Time's up! No votes"
    else:
        winners = [q["answer"]]
        r["result"] = "The answer was " + q["answer"]
    r["right"] = [n for n, pick in answered.items() if pick in winners]
    for n in r["playing"]:
        if n in r["right"]:
            r["players"][n] += 1
            r["streaks"][n] = r["streaks"].get(n, 0) + 1
        else:
            r["streaks"][n] = 0
    r["phase"] = "reveal"


def update(r):
    now = time.time()
    for name, last in list(r["seen"].items()):
        if now - last > IDLE:
            remove(r, name)
    if not r["playing"]:
        r["phase"] = "lobby"
    elif r["phase"] == "question" and (now >= r["deadline"] + GRACE or r["playing"] <= set(r["answered"])):
        finish(r)


def enter():
    """Find this player's room, mark them active and bring the room up to date."""
    code = request.args.get("room", "")
    name = request.args.get("name", "")
    r = rooms.get(code)
    if r and name in r["players"]:
        r["seen"][name] = r["used"] = time.time()
    if r:
        update(r)
    if not r or name not in r["players"]:
        return None, name, code
    return r, name, code


def back(name, code):
    return redirect("/play?" + urlencode({"name": name, "room": code}))


def view_of(r, name):
    return r["phase"] if name in r["playing"] else "lobby"


def version(r, name):
    return str((view_of(r, name), r["phase"], r["qi"], len(r["answered"]), list(r["players"])))


def ask(r):
    r["answered"] = {}
    r["right"] = []
    r["deadline"] = time.time() + SECONDS
    r["phase"] = "question"


@app.route("/", methods=["GET", "POST"])
@locked
def join():
    name = request.form.get("name", "").strip()
    code = request.form.get("room", "").strip().upper()
    message = ""
    now = time.time()
    for old, r in list(rooms.items()):
        update(r)
        if not r["players"] and now - r["used"] > EMPTY_ROOM:
            del rooms[old]
    if request.method == "POST":
        created = request.form.get("action") == "create"
        if created:
            code = new_room()
        r = rooms.get(code)
        if not r:
            message = "No room with that code. Check it or create a new room."
        elif not name:
            message = "Your new room code is below. Share it, then type your name and join."
        elif name in r["players"]:
            message = "That name is taken in this room. Try another."
        else:
            r["players"][name] = 0
            r["seen"][name] = r["used"] = now
            return back(name, code)
    return render_template_string(JOIN, name=name, code=code, message=message)


@app.route("/play")
@locked
def play():
    r, name, code = enter()
    if not r:
        return redirect("/")
    phase = view_of(r, name)
    q = r["deck"][r["qi"]] if phase in ("question", "reveal") else None
    ranking = sorted(((p, r["players"][p]) for p in r["playing"]), key=lambda x: -x[1])
    return render_template_string(PLAY, r=r, name=name, code=code, phase=phase, q=q, ranking=ranking,
                                  me=urlencode({"name": name, "room": code}), seconds=SECONDS,
                                  left=max(0, r["deadline"] - time.time()), version=version(r, name))


@app.route("/status")
@locked
def status():
    r, name, code = enter()
    return version(r, name) if r else "gone"


@app.route("/start")
@locked
def start():
    r, name, code = enter()
    if r and r["phase"] == "lobby":
        r["playing"] = set(r["players"])
        r["players"] = dict.fromkeys(r["players"], 0)
        r["streaks"] = {}
        r["deck"] = random.sample(questions, min(ROUNDS, len(questions)))
        r["qi"] = 0
        ask(r)
    return back(name, code)


@app.route("/answer")
@locked
def answer():
    r, name, code = enter()
    if (r and r["phase"] == "question" and name in r["playing"] and name not in r["answered"]
            and request.args.get("qi") == str(r["qi"])):
        r["answered"][name] = request.args.get("pick", "")
        update(r)
    return back(name, code)


@app.route("/next")
@locked
def next_question():
    r, name, code = enter()
    if r and r["phase"] == "reveal" and name in r["playing"] and request.args.get("qi") == str(r["qi"]):
        if r["qi"] + 1 >= len(r["deck"]):
            r["phase"] = "end"
        else:
            r["qi"] += 1
            ask(r)
    return back(name, code)


@app.route("/restart")
@locked
def restart():
    r, name, code = enter()
    if r and name in r["playing"]:
        r["phase"] = "lobby"
        r["playing"] = set()
        r["answered"] = {}
    return back(name, code)


@app.route("/leave")
@locked
def leave():
    r, name, code = enter()
    if r:
        remove(r, name)
        update(r)
    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
