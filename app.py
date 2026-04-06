from flask import Flask, render_template, request, jsonify
import random
import string

app = Flask(__name__)

rooms = {}

def generate_room():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/create_room", methods=["POST"])
def create_room():
    room = generate_room()
    rooms[room] = {
        "players":1,
        "secret":None,
        "lives":10,
        "turn":"setter"
    }
    return jsonify({"room":room})

@app.route("/join_room", methods=["POST"])
def join_room():
    code = request.json["room"]
    if code in rooms and rooms[code]["players"] < 2:
        rooms[code]["players"] += 1
        return jsonify({"status":"joined"})
    return jsonify({"status":"failed"})

@app.route("/set_number", methods=["POST"])
def set_number():
    code = request.json["room"]
    num = int(request.json["number"])

    if num < 1 or num > 100:
        return jsonify({"status": "invalid"})

    rooms[code]["secret"] = num
    rooms[code]["lives"] = 10
    rooms[code]["turn"] = "guesser"

    return jsonify({"status":"ok"})

@app.route("/guess", methods=["POST"])
def guess():
    code = request.json["room"]
    guess = int(request.json["guess"])

    room = rooms[code]
    secret = room["secret"]

    if guess < 1 or guess > 100:
        return jsonify({"result": "invalid", "lives": room["lives"]})

    room["lives"] -= 1

    if guess < secret:
        result = "higher"
    elif guess > secret:
        result = "lower"
    else:
        result = "correct"

    response = {
        "result": result,
        "lives": room["lives"]
    }

    if result == "correct":
        response["number"] = secret
        room["turn"] = "setter"
    elif room["lives"] <= 0:
        response["result"] = "lost"
        response["number"] = secret
        room["turn"] = "setter"

    return jsonify(response)

if __name__ == "__main__":
    app.run(debug=True)
