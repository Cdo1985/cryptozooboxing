from flask import Flask, render_template_string, request, session, redirect, url_for
import random
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_KEY", "crypto-zoo-secret")

# Game Data
SPECIES = {
    "Panda": {"rarity": "Rare", "power": 80, "hp": 150},
    "Elephant": {"rarity": "Common", "power": 40, "hp": 300},
    "Penguin": {"rarity": "Common", "power": 30, "hp": 100},
    "Shark": {"rarity": "Uncommon", "power": 60, "hp": 200},
    "Lion": {"rarity": "Rare", "power": 90, "hp": 140}
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>CryptoZoo Boxing</title>
    <style>
        body { font-family: 'Courier New', monospace; background: #1a1a1a; color: #0f0; padding: 20px; text-align: center; }
        .stats { border: 2px solid #0f0; padding: 10px; margin-bottom: 20px; display: inline-block; }
        .card { border: 1px solid #0f0; padding: 10px; margin: 10px; display: inline-block; width: 200px; vertical-align: top; }
        button { background: #0f0; color: #000; border: none; padding: 10px 20px; cursor: pointer; font-weight: bold; margin: 5px; }
        .log { background: #000; border: 1px solid #333; height: 100px; overflow-y: scroll; margin-top: 20px; padding: 10px; color: #aaa; }
    </style>
</head>
<body>
    <h1>🥊 CRYPTOZOO BOXING 🥊</h1>
    <div class="stats">
        WALLET: {{ wallet }} $ZOO | FIGHTERS: {{ fighters|length }}
    </div>
    
    <div>
        <form action="/hatch" method="post" style="display:inline;"><button type="submit">🐣 BUY EGG (250)</button></form>
        <form action="/reset" method="post" style="display:inline;"><button style="background:red;" type="submit">RESET GAME</button></form>
    </div>

    <hr>

    {% for f in fighters %}
    <div class="card">
        <h3>{{ "🧬" if f.is_hybrid else "🐾" }} {{ f.name }}</h3>
        <p>PWR: {{ f.power }} | HP: {{ f.hp }}</p>
        <form action="/fight/{{ loop.index0 }}" method="post"><button type="submit">🥊 FIGHT</button></form>
    </div>
    {% endfor %}

    <div class="log">
        <strong>GAME LOG:</strong><br>
        {{ log_msg }}
    </div>
</body>
</html>
"""

@app.before_request
def setup_game():
    if 'wallet' not in session:
        session['wallet'] = 1000
        session['fighters'] = []
        session['log'] = "Welcome to the Zoo. Buy an egg to start!"

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE, 
                                 wallet=session['wallet'], 
                                 fighters=session['fighters'],
                                 log_msg=session['log'])

@app.route('/hatch', methods=['POST'])
def hatch():
    if session['wallet'] >= 250:
        session['wallet'] -= 250
        name = random.choice(list(SPECIES.keys()))
        stats = SPECIES[name]
        new_fighter = {
            "name": name,
            "power": stats["power"],
            "hp": stats["hp"],
            "is_hybrid": False
        }
        session['fighters'].append(new_fighter)
        session['log'] = f"Hatched a {name}!"
    else:
        session['log'] = "Not enough $ZOO!"
    return redirect(url_for('index'))

@app.route('/fight/<int:idx>', methods=['POST'])
def fight(idx):
    fighter = session['fighters'][idx]
    opp_pwr = random.randint(30, 120)
    opp_hp = random.randint(50, 200)
    
    # Simple Super Punch Logic
    damage = fighter['power']
    if random.random() > 0.7: # 30% chance for Super Punch
        damage *= 2
        msg = f"BOOM! Super Punch! {fighter['name']} won the match!"
        session['wallet'] += 300
    elif fighter['power'] > opp_pwr:
        msg = f"{fighter['name']} won by points!"
        session['wallet'] += 150
    else:
        msg = f"{fighter['name']} got knocked out. Lost 50 $ZOO for meds."
        session['wallet'] -= 50
    
    session['log'] = msg
    return redirect(url_for('index'))

@app.route('/reset', methods=['POST'])
def reset():
    session.clear()
    return redirect(url_for('index'))

# This is required for Vercel
app = app

if __name__ == "__main__":
    app.run(debug=True)
