from app import db
from datetime import datetime
from sqlalchemy import JSON

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256))
    skill_rating = db.Column(db.Integer, default=1200)
    games_played = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    games = db.relationship('Game', backref='player', lazy=True)
    missions = db.relationship('Mission', backref='user', lazy=True)
    progress = db.relationship('UserProgress', backref='user', lazy=True)

class Game(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    pgn = db.Column(db.Text)
    result = db.Column(db.String(10))  # '1-0', '0-1', '1/2-1/2'
    ai_difficulty = db.Column(db.Integer, default=5)
    game_type = db.Column(db.String(20), default='casual')  # casual, training, puzzle
    moves_analysis = db.Column(JSON)  # Store move-by-move analysis
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    duration_minutes = db.Column(db.Integer)

class Mission(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    mission_type = db.Column(db.String(30))  # tactical, endgame, opening, psychological
    difficulty = db.Column(db.Integer, default=1)
    target_data = db.Column(JSON)  # Mission-specific data
    completed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime)
    assigned_date = db.Column(db.Date, default=datetime.utcnow().date())
    points = db.Column(db.Integer, default=10)

class UserProgress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date = db.Column(db.Date, default=datetime.utcnow().date())
    games_won = db.Column(db.Integer, default=0)
    games_lost = db.Column(db.Integer, default=0)
    games_drawn = db.Column(db.Integer, default=0)
    puzzles_solved = db.Column(db.Integer, default=0)
    total_points = db.Column(db.Integer, default=0)
    focus_score = db.Column(db.Float, default=0.0)  # Psychological metric
    analysis_accuracy = db.Column(db.Float, default=0.0)

class ChessPuzzle(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fen = db.Column(db.String(100), nullable=False)
    solution_moves = db.Column(db.String(200))  # Best moves sequence
    theme = db.Column(db.String(50))  # tactics, endgame, opening
    difficulty = db.Column(db.Integer, default=1)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
