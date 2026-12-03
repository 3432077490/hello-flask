"""心情追踪器 —— 极简 Flask Web 应用"""
import os
import random
from datetime import datetime
from flask import Flask, jsonify, request, render_template_string, session

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "hello-flask-session-key")

MOODS = [
    {"emoji": "\U0001f600", "label": "\u5f00\u5fc3", "score": 5},
    {"emoji": "\U0001f60a", "label": "\u6109\u60a6", "score": 4},
    {"emoji": "\U0001f610", "label": "\u5e73\u9759", "score": 3},
    {"emoji": "\U0001f61f", "label": "\u4f4e\u843d", "score": 2},
    {"emoji": "\U0001f622", "label": "\u96be\u8fc7", "score": 1},
]

records = []


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/api/moods", methods=["GET"])
def get_moods():
    return jsonify(records)


@app.route("/api/moods", methods=["POST"])
def add_mood():
    data = request.get_json(silent=True) or {}
    score = data.get("score")
    mood = next((m for m in MOODS if m["score"] == score), None)
    if not mood:
        return jsonify({"error": "invalid score, use 1-5"}), 400
    record = {
        "emoji": mood["emoji"],
        "label": mood["label"],
        "score": mood["score"],
        "note": (data.get("note") or "")[:200],
        "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    records.append(record)
    return jsonify(record), 201


@app.route("/api/stats")
def stats():
    if not records:
        return jsonify({"total": 0, "avg": 0, "distribution": {}})
    total = len(records)
    avg = round(sum(r["score"] for r in records) / total, 2)
    distribution = {}
    for m in MOODS:
        distribution[m["label"]] = sum(1 for r in records if r["score"] == m["score"])
    return jsonify({"total": total, "avg": avg, "distribution": distribution})


PAGE_HTML = """\
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mood Tracker</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans SC",sans-serif;background:#f0f2f5;color:#1a1a2e;padding:20px}
.container{max-width:640px;margin:0 auto}
h1{text-align:center;font-size:22px;margin:10px 0 6px}
.sub{text-align:center;color:#888;font-size:13px;margin-bottom:18px}
.card{background:#fff;border-radius:12px;padding:18px;margin-bottom:14px;box-shadow:0 1px 3px rgba(0,0,0,.06)}
.mood-pick{display:flex;justify-content:space-around;flex-wrap:wrap;gap:8px}
.mood-btn{font-size:30px;border:none;background:none;cursor:pointer;padding:6px 12px;border-radius:10px;transition:all .15s}
.mood-btn:hover{background:#e8eaf6;transform:scale(1.1)}
.mood-btn.sel{background:#e8eaf6;box-shadow:0 0 0 2px #3168e0}
.note-input{width:100%;margin-top:10px;padding:8px 12px;border:1px solid #e0e0e0;border-radius:8px;font-size:13px;outline:none}
.note-input:focus{border-color:#3168e0}
.submit-btn{width:100%;margin-top:10px;padding:9px;border:none;border-radius:8px;background:#3168e0;color:#fff;font-size:14px;font-weight:500;cursor:pointer}
.submit-btn:hover{background:#2556c2}
.submit-btn:disabled{background:#ccc;cursor:not-allowed}
.stat-row{display:flex;gap:12px;margin-bottom:10px}
.stat-box{flex:1;text-align:center;background:#f8f9fa;border-radius:8px;padding:10px}
.stat-val{font-size:20px;font-weight:700;color:#3168e0}
.stat-lbl{font-size:11px;color:#888;margin-top:2px}
.bar-chart{display:flex;flex-direction:column;gap:5px}
.bar-row{display:flex;align-items:center;gap:8px;font-size:12px}
.bar-label{width:40px;text-align:right;color:#666}
.bar-track{flex:1;height:18px;background:#f0f0f0;border-radius:4px;overflow:hidden}
.bar-fill{height:100%;border-radius:4px;transition:width .3s}
.bar-count{width:24px;text-align:left;color:#888}
.list-item{display:flex;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid #f0f0f0}
.list-item:last-child{border:none}
.list-emoji{font-size:22px}
.list-info{flex:1}
.list-label{font-weight:500;font-size:13px}
.list-note{font-size:12px;color:#888}
.list-time{font-size:11px;color:#bbb}
.empty{text-align:center;color:#ccc;padding:20px;font-size:13px}
.guide{border:1px dashed #3168e0;border-radius:8px;padding:14px;margin-top:10px}
.guide h3{font-size:13px;color:#3168e0;margin-bottom:8px}
.guide ol{font-size:12px;color:#555;padding-left:18px;line-height:1.8}
.site-nav{display:flex;flex-wrap:wrap;gap:4px;background:#fff;border-radius:12px;padding:6px;margin-bottom:14px;box-shadow:0 1px 3px rgba(0,0,0,.06)}
.nav-link{flex:1;min-width:0;text-align:center;padding:8px 10px;border-radius:8px;color:#555;font-size:14px;font-weight:500;text-decoration:none;transition:all .15s}
.nav-link:hover{background:#e8eaf6;color:#3168e0}
.nav-active{background:#3168e0;color:#fff}
.nav-active:hover{background:#3168e0;color:#fff}
</style>
</head>
<body>
<div class="container">
<nav class="site-nav" aria-label="\u7ad9\u5185\u5bfc\u822a">
<a class="nav-link nav-active" aria-current="page" href="/">\u5fc3\u60c5\u8bb0\u5f55</a>
<a class="nav-link" href="/game">\u8d2a\u5403\u86c7</a>
<a class="nav-link" href="/guess">\u731c\u6570\u5b57</a>
</nav>
<h1>\U0001f4cb Mood Tracker</h1>
<p class="sub">\u8bb0\u5f55\u4f60\u7684\u5fc3\u60c5\uff0c\u67e5\u770b\u7edf\u8ba1\u8d8b\u52bf</p>

<div class="card">
<div class="mood-pick" id="moodPick">
{{ MOODS | safe }}
</div>
<input class="note-input" id="noteInput" placeholder="\u5907\u6ce8\uff08\u53ef\u9009\uff09\uff0c\u5982\uff1a\u4eca\u5929\u5b8c\u6210\u4e86\u4e00\u4e2a\u6709\u8da3\u7684\u529f\u80fd" maxlength="200">
<button class="submit-btn" id="submitBtn" onclick="submit()" disabled>\u8bb0\u5f55\u5fc3\u60c5</button>
</div>

<div class="card" id="statsCard" style="display:none">
<h2 style="font-size:15px;margin-bottom:10px">\U0001f4ca \u5fc3\u60c5\u7edf\u8ba1</h2>
<div class="stat-row" id="statRow"></div>
<div class="bar-chart" id="barChart"></div>
</div>

<div class="card">
<h2 style="font-size:15px;margin-bottom:10px">\U0001f4dd \u5fc3\u60c5\u5217\u8868</h2>
<div id="moodList"><p class="empty">\u8fd8\u6ca1\u6709\u8bb0\u5f55\uff0c\u5148\u9009\u4e2a\u5fc3\u60c5\u8bd5\u8bd5\uff01</p></div>
</div>

<div class="guide">
<h3>\U0001f680 Grape \u6d41\u6c34\u7ebf\u6307\u5f15</h3>
<ol>
<li>\u90e8\u7f72\u6210\u529f\u540e\uff0c\u5728 GitCode \u4ed3\u5e93 Issue \u4e2d\u65b0\u5efa\uff1a<span style="color:#3168e0">\u65b0\u589e /api/export \u7aef\u70b9\uff0c\u652f\u6301\u65e5\u671f\u8fc7\u6ee4\u5bfc\u51fa JSON</span></li>
<li>\u89c2\u5bdf\u6d41\u6c34\u7ebf\u81ea\u52a8\u5206\u6790 \u2192 \u7f16\u7801 \u2192 \u5ba1\u67e5 \u2192 \u90e8\u7f72\u7684\u5168\u8fc7\u7a0b</li>
<li>\u518d\u65b0\u5efa\uff1a<span style="color:#3168e0">\u4e3a /api/export \u8865\u5145\u5355\u5143\u6d4b\u8bd5</span>\uff0c\u4f53\u9a8c\u6d4b\u8bd5\u9a71\u52a8\u5f00\u53d1</li>
</ol>
</div>
</div>
<script>
var selScore=0;
var MOODS={{ MOODS_JSON | safe }};
var COLORS={5:'#4caf50',4:'#8bc34a',3:'#ffc107',2:'#ff9800',1:'#f44336'};
function renderPicker(){
  var h='';
  MOODS.forEach(function(m){
    h+='<button class="mood-btn" data-score="'+m.score+'" onclick="pick('+m.score+')">'+m.emoji+'<div style="font-size:11px;color:#888">'+m.label+'</div></button>';
  });
  document.getElementById('moodPick').innerHTML=h;
}
function pick(s){
  selScore=s;
  document.querySelectorAll('.mood-btn').forEach(function(b){
    b.classList.toggle('sel',+b.dataset.score===s);
  });
  document.getElementById('submitBtn').disabled=false;
}
function submit(){
  if(!selScore)return;
  var note=document.getElementById('noteInput').value.trim();
  fetch('/api/moods',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({score:selScore,note:note})})
  .then(function(r){return r.json()})
  .then(function(){selScore=0;document.getElementById('noteInput').value='';document.querySelectorAll('.mood-btn').forEach(function(b){b.classList.remove('sel')});document.getElementById('submitBtn').disabled=true;loadAll()})
  .catch(function(e){alert('\u63d0\u4ea4\u5931\u8d25: '+e)});
}
function loadAll(){
  Promise.all([fetch('/api/moods').then(function(r){return r.json()}),fetch('/api/stats').then(function(r){return r.json()})])
  .then(function(d){
    var moods=d[0],st=d[1];
    renderList(moods);
    renderStats(st);
  });
}
function renderList(moods){
  var el=document.getElementById('moodList');
  if(!moods.length){el.innerHTML='<p class="empty">\u8fd8\u6ca1\u6709\u8bb0\u5f55\uff0c\u5148\u9009\u4e2a\u5fc3\u60c5\u8bd5\u8bd5\uff01</p>';return}
  el.innerHTML=moods.slice().reverse().map(function(r){
    return '<div class="list-item"><span class="list-emoji">'+r.emoji+'</span><div class="list-info"><div class="list-label">'+r.label+(r.note?' <span style="color:#999">\u00b7 '+r.note+'</span>':'')+'</div></div><span class="list-time">'+r.time+'</span></div>';
  }).join('');
}
function renderStats(st){
  if(!st.total){document.getElementById('statsCard').style.display='none';return}
  document.getElementById('statsCard').style.display='block';
  document.getElementById('statRow').innerHTML=
    '<div class="stat-box"><div class="stat-val">'+st.total+'</div><div class="stat-lbl">\u8bb0\u5f55\u6570</div></div>'+
    '<div class="stat-box"><div class="stat-val">'+st.avg+'</div><div class="stat-lbl">\u5e73\u5747\u5fc3\u60c5</div></div>';
  var max=Math.max.apply(null,Object.values(st.distribution));
  var bars='';
  MOODS.forEach(function(m){
    var cnt=st.distribution[m.label]||0;
    var pct=max?Math.round(cnt/max*100):0;
    bars+='<div class="bar-row"><span class="bar-label">'+m.label+'</span><div class="bar-track"><div class="bar-fill" style="width:'+pct+'%;background:'+COLORS[m.score]+'"></div></div><span class="bar-count">'+cnt+'</span></div>';
  });
  document.getElementById('barChart').innerHTML=bars;
}
renderPicker();
loadAll();
</script>
</body>
</html>
"""


@app.route("/")
def index():
    import json
    picker_html = "".join(
        f'<button class="mood-btn" data-score="{m["score"]}">{m["emoji"]}<div style="font-size:11px;color:#888">{m["label"]}</div></button>'
        for m in MOODS
    )
    return render_template_string(
        PAGE_HTML,
        MOODS=picker_html,
        MOODS_JSON=json.dumps(MOODS, ensure_ascii=False),
    )


@app.route("/game")
def game():
    """Issue #4: 贪吃蛇游戏页（静态资源见 static/game/）"""
    return app.send_static_file("game/index.html")


GUESS_MIN, GUESS_MAX = 1, 100

GUESS_HTML = """\
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>猜数字 - Guess</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans SC",sans-serif;background:#0f1420;color:#e8eaf0;display:flex;justify-content:center;padding:24px 16px}
.guess-container{width:100%;max-width:440px;text-align:center}
h1{font-size:22px;margin:6px 0}
.sub{color:#8a93a6;font-size:13px;margin-bottom:16px}
.hud{display:flex;gap:12px;margin-bottom:16px}
.hud-box{flex:1;background:#1a2130;border-radius:10px;padding:8px 10px}
.hud-label{display:block;font-size:11px;color:#8a93a6}
.hud-value{display:block;font-size:20px;font-weight:700;color:#58d68d}
.guess-form{display:flex;gap:8px}
.guess-input{flex:1;padding:10px 12px;border:1px solid #2a3348;border-radius:8px;background:#1a2130;color:#e8eaf0;font-size:15px;outline:none}
.guess-input:focus{border-color:#58d68d}
.guess-btn{padding:10px 22px;border:none;border-radius:8px;background:#58d68d;color:#0f1420;font-size:14px;font-weight:600;cursor:pointer}
.guess-btn:hover{background:#6ee39d}
.feedback{margin-top:14px;border-radius:10px;padding:12px;font-size:15px;line-height:1.6;background:#1a2130}
.feedback-greater{color:#ffb85c}
.feedback-less{color:#6fc3ff}
.feedback-win{color:#58d68d;font-weight:700}
.feedback-invalid{color:#ff8a8a}
.feedback-over{color:#8a93a6}
.restart{display:inline-block;margin-top:14px;padding:10px 22px;border:1px solid #2a3348;border-radius:8px;background:#1a2130;color:#e8eaf0;font-size:13px;cursor:pointer;text-decoration:none}
.restart:hover{border-color:#58d68d;color:#58d68d}
.tip{margin-top:12px;font-size:12px;color:#8a93a6}
.back{margin-top:6px}
.back a{color:#6fa8ff;font-size:13px;text-decoration:none}
.back a:hover{text-decoration:underline}
.site-nav{display:flex;flex-wrap:wrap;gap:4px;background:#1a2130;border-radius:10px;padding:6px;margin-bottom:16px}
.nav-link{flex:1;min-width:0;text-align:center;padding:8px 10px;border-radius:8px;color:#8a93a6;font-size:14px;font-weight:500;text-decoration:none}
.nav-link:hover{background:#0f1420;color:#e8eaf0}
.nav-active{background:#58d68d;color:#0f1420;font-weight:600}
.nav-active:hover{background:#58d68d;color:#0f1420}
</style>
</head>
<body>
<div class="guess-container">
  <nav class="site-nav" aria-label="站内导航">
    <a class="nav-link" href="/">心情记录</a>
    <a class="nav-link" href="/game">贪吃蛇</a>
    <a class="nav-link nav-active" aria-current="page" href="/guess">猜数字</a>
  </nav>
  <h1>🎯 猜数字</h1>
  <p class="sub">每局随机 1-100 · 提示大了/小了 · 看几次能猜中</p>

  <div class="hud">
    <div class="hud-box"><span class="hud-label">本局已猜</span><span class="hud-value">{{ count }} 次</span></div>
    <div class="hud-box"><span class="hud-label">数字范围</span><span class="hud-value">1-100</span></div>
  </div>

  {% if not won %}
  <form class="guess-form" method="get" action="/guess">
    <input class="guess-input" type="number" name="guess" min="1" max="100" step="1" placeholder="输入 1-100 的整数" required>
    <button class="guess-btn" type="submit">猜一下</button>
  </form>
  {% endif %}

  {% if feedback %}
  <div class="feedback feedback-{{ feedback.kind }}">{{ feedback.text }}</div>
  {% endif %}

  <a class="restart" href="/guess?new=1">重开一局</a>
  <p class="tip">重开一局会重新随机目标数，已猜次数清零。</p>
  <p class="back"><a href="/">← 返回首页 Mood Tracker</a> · <a href="/game">贪吃蛇</a></p>
</div>
</body>
</html>
"""


@app.route("/guess")
def guess():
    """Issue #8: 猜数字小游戏（session 维护每局目标数与猜测次数）"""
    if request.args.get("new"):
        for key in ("guess_target", "guess_count", "guess_won"):
            session.pop(key, None)
    if "guess_target" not in session:
        session["guess_target"] = random.randint(GUESS_MIN, GUESS_MAX)
        session["guess_count"] = 0
        session["guess_won"] = False
    feedback = None
    raw = (request.args.get("guess") or "").strip()
    if raw:
        if session.get("guess_won"):
            feedback = {"kind": "over", "text": "本局已结束，点击「重开一局」再开新局"}
        else:
            try:
                value = int(raw)
            except ValueError:
                value = None
            if value is None or not GUESS_MIN <= value <= GUESS_MAX:
                feedback = {"kind": "invalid", "text": "请输入 1-100 之间的整数"}
            else:
                target = session["guess_target"]
                session["guess_count"] += 1
                if value < target:
                    feedback = {"kind": "less", "text": f"{value} 小了，往大一点猜"}
                elif value > target:
                    feedback = {"kind": "greater", "text": f"{value} 大了，往小一点猜"}
                else:
                    session["guess_won"] = True
                    feedback = {
                        "kind": "win",
                        "text": f"🎉 猜中了！答案就是 {target}，本局共猜了 {session['guess_count']} 次",
                    }
    return render_template_string(
        GUESS_HTML,
        feedback=feedback,
        count=session.get("guess_count", 0),
        won=session.get("guess_won", False),
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
