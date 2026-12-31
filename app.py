from flask import Flask, request, render_template_string

app = Flask(__name__)

questions = [
    {"q": "What is the capital of Nigeria?", "options": ["Lagos", "Abuja", "Kano", "Ibadan"], "answer": "Abuja"},
    {"q": "How many days are in a week?", "options": ["5", "6", "7", "8"], "answer": "7"},
    {"q": "Which planet is closest to the sun?", "options": ["Venus", "Earth", "Mercury", "Mars"], "answer": "Mercury"},
]

PAGE = """
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  body { margin: 0; font-family: sans-serif; text-align: center; color: white;
         background: linear-gradient(135deg, #667eea, #764ba2); min-height: 100vh;
         display: flex; flex-direction: column; }
  .banner { background: #ff9f1c; padding: 18px; font-size: 26px; font-weight: bold; }
  .main { flex: 1; display: flex; align-items: center; justify-content: center; }
  .card { width: 85%; max-width: 500px; padding: 24px; background: rgba(255,255,255,0.15); border-radius: 20px; }
  a.btn { display: block; margin: 12px 0; padding: 16px; background: white; color: #333;
          border-radius: 14px; text-decoration: none; font-size: 22px; font-weight: bold; }
</style>
<body>
  <div class="banner">🎉 Family Quiz Night 🎉</div>
  <div class="main">
  <div class="card">
  {% if done %}
    <h1>Game over!</h1>
    <p style="font-size:24px;">You scored {{ score }} out of {{ total }}</p>
    <a class="btn" href="/">Play again</a>
  {% else %}
    <h3>Question {{ n + 1 }} of {{ total }}</h3>
    <h1>{{ q.q }}</h1>
    {% if result %}
      <h2>{{ result }}</h2>
      <a class="btn" href="/?n={{ n + 1 }}&score={{ score }}">Next</a>
    {% else %}
      {% for option in q.options %}
        <a class="btn" href="/?n={{ n }}&score={{ score }}&pick={{ option }}">{{ option }}</a>
      {% endfor %}
    {% endif %}
  {% endif %}
  </div>
  </div>
</body>
"""

@app.route("/")
def home():
    n = int(request.args.get("n", 0))
    score = int(request.args.get("score", 0))
    pick = request.args.get("pick")
    if n >= len(questions):
        return render_template_string(PAGE, done=True, score=score, total=len(questions))
    q = questions[n]
    result = None
    if pick:
        if pick == q["answer"]:
            result = "Correct!"
            score += 1
        else:
            result = "Wrong! It was " + q["answer"]
    return render_template_string(PAGE, done=False, n=n, q=q, score=score, total=len(questions), result=result)
app.run(host="0.0.0.0", port=5000)
