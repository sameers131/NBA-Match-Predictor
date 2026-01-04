#import model libraries and nba api libraries
from nba_api.stats.endpoints import leaguegamelog
from nba_api.stats.endpoints import boxscoretraditionalv2
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import pandas as pd
import numpy as np
import joblib
import time

#function to build features for prediction (called by backend)
def build_features(team, opponent, isHome, season):
    if season == "Regular Season":
        df = df_regular_season
    else:
        df = df_playoffs 

    team_df = df[df["TEAM_ABBREVIATION"] == team].dropna(subset=feature_cols)
    opponent_df = df[df["TEAM_ABBREVIATION"] == opponent].dropna(subset=feature_cols)

    team_features = team_df.sort_values("date").iloc[-1][feature_cols]
    opponent_features = opponent_df.sort_values("date").iloc[-1][feature_cols]
    
    team_row = team_df.iloc[-1]
    opp_row  = opponent_df.iloc[-1]

    if isHome:
        diff = [float(team_row[c]) - float(opp_row[c]) for c in feature_cols]
    else:
        diff = [float(opp_row[c]) - float(team_row[c]) for c in feature_cols]

    return np.array([diff], dtype=float) 
  
#function to calculate rolling averages
def rollingAverages(group, cols, new_cols):
    group = group.sort_values("date")
    rolling_stats = group[cols].rolling(15, closed="left", min_periods=3).mean()
    group[new_cols] = rolling_stats
    return group

#function to get opponent from matchup string
def get_opponent(m): 
    if "@" in m:
        return m.split("@")[1].strip()
    elif "vs." in m:
        return m.split("vs.")[1].strip()
    
#function to calculate win rate so far   
def add_win_rate_so_far(df):
    df = df.sort_values(["TEAM_ID", "date"]).copy()
    is_win = (df["WL"] == "W").astype(int)

    df["win_rate_so_far"] = (is_win.groupby(df["TEAM_ID"]).shift(1).expanding().mean().reset_index(level=0, drop=True))
    return df

#function to create game table with home and away features
def make_game_table(df, feature_cols):
    home = df[df["Home_Away"] == 1].copy()
    away = df[df["Home_Away"] == 0].copy()

    home = home[["GAME_ID", "date", "WL", "TEAM_ID"] + feature_cols].copy()
    away = away[["GAME_ID", "TEAM_ID"] + feature_cols].copy()

    home = home.rename(columns={"TEAM_ID": "HOME_TEAM_ID", "WL": "HOME_WL"})
    away = away.rename(columns={"TEAM_ID": "AWAY_TEAM_ID"})

    home = home.rename(columns={c: f"HOME_{c}" for c in feature_cols})
    away = away.rename(columns={c: f"AWAY_{c}" for c in feature_cols})

    games = home.merge(away, on="GAME_ID", how="inner")

    games["HOME_WIN"] = (games["HOME_WL"] == "W").astype(int)
    games = games.drop(columns=["HOME_WL"])

    for c in feature_cols:
        games[f"DIFF_{c}"] = games[f"HOME_{c}"] - games[f"AWAY_{c}"]


    return games


"""  #code to fecth data from nba api and save as csvs
regular_season_model = []
playoffs_model = []

for season in range(2010, 2025):
    season_str = f"{season}-{str(season + 1)[-2:]}"

    lgR = leaguegamelog.LeagueGameLog(season=season_str, season_type_all_star='Regular Season')
    games = lgR.get_data_frames()[0]

    time.sleep(1.5)  

    regular_season_model.append(games)
    

for season in range(2010, 2025):
    season_str = f"{season}-{str(season + 1)[-2:]}"

    lgP = leaguegamelog.LeagueGameLog(season=season_str, season_type_all_star='Playoffs')
    playoff_games = lgP.get_data_frames()[0]

    time.sleep(1.5)

    playoffs_model.append(playoff_games)


keep_columns = ["GAME_ID", "GAME_DATE", "TEAM_ID", "TEAM_ABBREVIATION", "MATCHUP", "WL", "PTS", 
                "FGM", "FGA", "FG_PCT", "FG3M", "FG3A", "FG3_PCT", "FTM", "FTA", "FT_PCT",
                "OREB", "DREB", "REB", "AST", "STL", "BLK", "TOV", "PF", "PLUS_MINUS"]


df_regular_season= pd.concat(regular_season_model)[keep_columns].reset_index(drop=True)
df_playoffs= pd.concat(playoffs_model)[keep_columns].reset_index(drop=True)
"""

#load data from csvs saved earlier
df_regular_season = pd.read_csv("mlModel/regular_season_data.csv")
df_playoffs = pd.read_csv("mlModel/playoffs_data.csv")

#data cleaning and feature engineering
keep_columns = ["GAME_ID", "GAME_DATE", "TEAM_ID", "TEAM_ABBREVIATION", "MATCHUP", "WL", "PTS", 
                "FGM", "FGA", "FG_PCT", "FG3M", "FG3A", "FG3_PCT", "FTM", "FTA", "FT_PCT",
                "OREB", "DREB", "REB", "AST", "STL", "BLK", "TOV", "PF", "PLUS_MINUS"]

df_regular_season["Home_Away"] = df_regular_season["MATCHUP"].str.contains("vs.").astype(int)
df_playoffs["Home_Away"] = df_playoffs["MATCHUP"].str.contains("vs.").astype(int)

df_regular_season["date"] = pd.to_datetime(df_regular_season["GAME_DATE"])
df_playoffs["date"] = pd.to_datetime(df_playoffs["GAME_DATE"])

df_regular_season["OPPONENT"] = df_regular_season["MATCHUP"].apply(get_opponent)
df_playoffs["OPPONENT"] = df_playoffs["MATCHUP"].apply(get_opponent)

df_regular_season["opponent_code"] = df_regular_season["OPPONENT"].astype('category').cat.codes
df_playoffs["opponent_code"] = df_playoffs["OPPONENT"].astype('category').cat.codes

df = df_regular_season.sort_values(["TEAM_ID", "date"]).copy()
is_win = (df["WL"] == "W").astype(int)

df_regular_season = add_win_rate_so_far(df_regular_season)
df_playoffs = add_win_rate_so_far(df_playoffs)

rolling_cols = ["PTS", "PLUS_MINUS", "TOV", "AST", "REB", "FG_PCT", "FG3_PCT", "FT_PCT", "OREB", 
                "PF"]

new_cols = [col + "_rolling" for col in rolling_cols]

df_regular_season = df_regular_season.groupby("TEAM_ID").apply(rollingAverages, cols=rolling_cols, new_cols=new_cols).reset_index(drop=True)

df_playoffs = df_playoffs.groupby("TEAM_ID").apply(rollingAverages, cols=rolling_cols, new_cols=new_cols).reset_index(drop=True)

feature_cols = ["win_rate_so_far"] + new_cols

#train models and save using joblib
if(__name__ == "__main__"):

    regular_games = make_game_table(df_regular_season, feature_cols)

    playoffs_games = make_game_table(df_playoffs, feature_cols)


    train = regular_games[regular_games["date"] < "2022-10-01"].copy()
    test = regular_games[regular_games["date"] >= "2022-10-01"].copy()

    drop_cols = ["GAME_ID", "date", "HOME_TEAM_ID", "AWAY_TEAM_ID", "HOME_WIN"]

    diff_cols = [c for c in regular_games.columns if c.startswith("DIFF_")]

    X_regular_train = train[diff_cols]
    Y_regular_train = train["HOME_WIN"]

    X_regular_test = test[diff_cols]
    Y_regular_test = test["HOME_WIN"]

    rf_reg = RandomForestClassifier(n_estimators=400, random_state=42, min_samples_leaf=10)

    rf_reg.fit(X_regular_train, Y_regular_train)

    pred = rf_reg.predict(X_regular_test)

    acc = accuracy_score(Y_regular_test, pred)  # 63.28%
    print(f"Regular Season Model Accuracy: {acc:.4f}")


    diff_cols_po = [c for c in playoffs_games.columns if c.startswith("DIFF_")]

    X_train_all = regular_games[diff_cols]
    y_train_all = regular_games["HOME_WIN"]

    X_playoffs = playoffs_games[diff_cols_po]
    y_playoffs = playoffs_games["HOME_WIN"]

    rf_all = RandomForestClassifier(n_estimators=400, random_state=42, min_samples_leaf=10)

    rf_all.fit(X_train_all, y_train_all)
    pred_po = rf_all.predict(X_playoffs)

    acc_po = accuracy_score(y_playoffs, pred_po)  # 61.00%
    print(f"Playoffs Accuracy: {acc_po:.4f}")

    joblib.dump(rf_reg, "regular_season_model.pkl")
    joblib.dump(rf_all, "playoffs_model.pkl")


