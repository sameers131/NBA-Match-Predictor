# NBA-Match-Predictor
Mobile Application that loads data from nba_api and predicts the outcome of NBA matches on factors such as season type, teams, and home/away matches.

# Overview

ML Basketball Predictor is a machine-learning–powered web application that predicts the outcome of NBA games using historical team performance data.
The app allows users to select teams, game conditions (home/away, season type), and instantly receive win probabilities powered by trained ML models.

It supports both Regular Season and Playoff predictions, using separate models optimized for each context.

# Features

Predicts NBA game outcomes using trained machine learning models

Separate models for Regular Season and Playoffs

Displays win probability percentages in a clean, visual UI

Simple and responsive front-end built with HTML, CSS, and JavaScript

Fast predictions via a Flask backend API

Models are pre-trained and loaded at runtime (no retraining required)

# Tech Stack

Back-End

Python

Flask

scikit-learn

pandas

NumPy

# Machine Learning

Random Forest Classifier

Feature engineering using rolling averages and team differentials

# Front-End

HTML

CSS

JavaScript

Tools

VS Code

GitHub

Python venv

# How It Works

Historical NBA game data is processed and used to engineer performance-based features (rolling averages, team differentials, win rates).

Two separate machine learning models are trained:

One for Regular Season games and One for Playoff games

The trained models are saved as .pkl files.

When a user selects teams and game conditions:

     - The Flask backend loads the appropriate model

     - Features are generated for the matchup

     - The model returns a win probability prediction

     - Results are displayed instantly on the frontend.

# AWS

Deployed my application using AWS Ubuntu EC2 and created DNS A records using Route 53 for both root and www subdomains.

Configured Nginx as a reverse proxy and forwarded HTTP traffic to gunicorn

Created a SystemMD service to ensure my application can restart upon failure




