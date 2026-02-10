from flask import Flask, render_template, request, jsonify
import redis
import os

app = Flask(__name__)
r = redis.Redis(host=os.getenv('REDIS_HOST', 'redis'), port=6379, db=0, decode_responses=True)

def calc_required(active_count):
    if active_count == 5: return 4
    if active_count == 4: return 3
    if active_count == 3: return 2
    if active_count == 2: return 2
    return 1

@app.route("/")
def index():
    votes = r.hgetall("surrender:votes") or {}
    yes_votes = sum(1 for v in votes.values() if v=="yes")
    no_votes = sum(1 for v in votes.values() if v=="no")
    afk_players = list(r.smembers("surrender:afk_players"))
    not_voted = 5 - yes_votes - no_votes - len(afk_players)

    active = r.get("surrender:active")=="1"
    finished = r.get("surrender:finished")  
    required = int(r.get("surrender:required_votes") or 0)

    return render_template(
        "index.html",
        active=active,
        finished=finished,
        required=required,
        yes=yes_votes,
        no=no_votes,
        afk=len(afk_players),
        not_voted=not_voted,
        afk_players=afk_players  
    )

@app.route("/mark_afk", methods=["POST"])
def mark_afk():
    player = str(request.json["player"])
    r.sadd("surrender:afk_players", player)
    return jsonify({"status":"ok"})

@app.route("/start_vote", methods=["POST"])
def start_vote():
    player = str(request.json["player"])
    active_players = [str(p) for p in range(1,6) if not r.sismember("surrender:afk_players", str(p))]
    if not active_players:
        return jsonify({"error":"No active players!"}), 400

    required = calc_required(len(active_players))
    r.set("surrender:active",1)
    r.set("surrender:required_votes",required)
    r.delete("surrender:votes")
    r.delete("surrender:finished")
    r.hset("surrender:votes", player,"yes") 
    return jsonify({"status":"started","required":required,"active_players":active_players})

@app.route("/vote", methods=["POST"])
def vote():
    player = str(request.json["player"])
    vote_value = request.json["vote"]

    if r.sismember("surrender:afk_players", player):
        return jsonify({"error":"AFK player cannot vote"}), 400
    if r.hexists("surrender:votes", player):
        return jsonify({"error":"Player already voted"}), 400

    r.hset("surrender:votes", player, "yes" if vote_value=="yes" else "no")

    votes = r.hgetall("surrender:votes")
    yes_votes = sum(1 for v in votes.values() if v=="yes")
    no_votes = sum(1 for v in votes.values() if v=="no")
    active_players = [str(p) for p in range(1,6) if not r.sismember("surrender:afk_players", str(p))]
    required = int(r.get("surrender:required_votes"))
    not_voted = len(active_players) - yes_votes - no_votes

    if yes_votes >= required:
        r.set("surrender:finished","passed")
        return jsonify({"status":"passed","yes":yes_votes,"no":no_votes,"afk":len(r.smembers("surrender:afk_players")),"not_voted":not_voted})
    if yes_votes + not_voted < required:
        r.set("surrender:finished","failed")
        return jsonify({"status":"failed","yes":yes_votes,"no":no_votes,"afk":len(r.smembers("surrender:afk_players")),"not_voted":not_voted})

    return jsonify({"status":"voting","yes":yes_votes,"no":no_votes,"afk":len(r.smembers("surrender:afk_players")),"not_voted":not_voted,"required":required})

@app.route("/reset", methods=["POST"])
def reset():
    r.delete(
        "surrender:active",
        "surrender:votes",
        "surrender:required_votes",
        "surrender:finished"
    )
    r.delete("surrender:afk_players")
    return jsonify({"status": "Vote reset"})

if __name__=="__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
