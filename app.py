from flask import Flask, request, jsonify
from mlModel.prediction import build_features
import joblib
from flask import render_template

app = Flask(__name__)

#Load html template
@app.route("/")
def home():
    return render_template("index.html")

# Handle prediction requests
@app.route("/predict", methods=["POST"])
def predict():
    request_data = request.get_json()

    team = request_data["team"]
    opponent = request_data["opponent"]
    isHome = request_data["is_home"]
    season = request_data["season"]

    if season == "Regular Season":
        model = joblib.load("regular_season_model.pkl")
    else:
        model = joblib.load("playoffs_model.pkl")

    build = build_features(team, opponent, isHome, season)

    probs = model.predict_proba(build)[0]

    #Calculate win/loss probabilities
    
    win_prob = float(probs[1]) * 100
    loss_prob = 100 - win_prob

    if(win_prob > loss_prob):
        label = "Win" 
    else:
        label = "Loss"

    return jsonify({
        "prediction": label,
        "win_probability": win_prob,
        "loss_probability": loss_prob
    })


if __name__ == "__main__":
    app.run(debug=True)