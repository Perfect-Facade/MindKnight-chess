from flask import render_template, request, jsonify, session, redirect, url_for, flash
from app import app, db
from models import User, Game, Mission, UserProgress, ChessPuzzle
from chess_engine import ChessEngine
from skill_analyzer import SkillAnalyzer
from mission_system import MissionSystem
from werkzeug.security import generate_password_hash, check_password_hash
import chess
import chess.pgn
from datetime import datetime, date
import json

# Initialize systems
chess_engine = ChessEngine()
skill_analyzer = SkillAnalyzer()
mission_system = MissionSystem()

@app.route('/')
def index():
    """Landing page with overview"""
    if 'user_id' not in session:
        return render_template('index.html', user=None)
    
    user = User.query.get(session['user_id'])
    recent_games = Game.query.filter_by(user_id=user.id).order_by(Game.created_at.desc()).limit(5).all()
    today_missions = Mission.query.filter_by(
        user_id=user.id, 
        assigned_date=date.today(),
        completed=False
    ).all()
    
    return render_template('index.html', user=user, recent_games=recent_games, missions=today_missions)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            return redirect(url_for('index'))
        else:
            flash('Invalid credentials')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return render_template('register.html')
        
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password)
        )
        db.session.add(user)
        db.session.commit()
        
        session['user_id'] = user.id
        return redirect(url_for('index'))
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('index'))

@app.route('/play')
def play():
    """Main chess game interface"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    difficulty = request.args.get('difficulty', user.skill_rating // 200 + 1, type=int)
    game_type = request.args.get('type', 'casual')
    
    return render_template('game.html', user=user, difficulty=difficulty, game_type=game_type)

@app.route('/api/new_game', methods=['POST'])
def new_game():
    """Initialize a new chess game"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    data = request.get_json()
    difficulty = data.get('difficulty', 5)
    game_type = data.get('type', 'casual')
    
    # Initialize game state in session
    session['game_state'] = {
        'board': chess.Board().fen(),
        'difficulty': difficulty,
        'type': game_type,
        'moves': [],
        'start_time': datetime.utcnow().isoformat()
    }
    
    return jsonify({
        'success': True,
        'fen': chess.Board().fen(),
        'turn': 'white'
    })

@app.route('/api/make_move', methods=['POST'])
def make_move():
    """Process player move and return AI response"""
    if 'user_id' not in session or 'game_state' not in session:
        return jsonify({'error': 'No active game'}), 400
    
    data = request.get_json()
    move_uci = data.get('move')
    
    board = chess.Board(session['game_state']['board'])
    
    try:
        # Validate and make player move
        move = chess.Move.from_uci(move_uci)
        if move not in board.legal_moves:
            return jsonify({'error': 'Illegal move'}), 400
        
        board.push(move)
        session['game_state']['moves'].append(move_uci)
        
        # Analyze move quality
        move_analysis = chess_engine.analyze_move(board, move)
        
        # Check if game is over
        if board.is_game_over():
            result = board.result()
            game_id = save_game(session['game_state'], result)
            return jsonify({
                'game_over': True,
                'result': result,
                'fen': board.fen(),
                'analysis': move_analysis,
                'game_id': game_id
            })
        
        # Get AI move
        ai_move = chess_engine.get_best_move(board, session['game_state']['difficulty'])
        if ai_move:
            board.push(ai_move)
            session['game_state']['moves'].append(ai_move.uci())
        
        # Update game state
        session['game_state']['board'] = board.fen()
        
        # Check if game is over after AI move
        if board.is_game_over():
            result = board.result()
            game_id = save_game(session['game_state'], result)
            return jsonify({
                'game_over': True,
                'result': result,
                'fen': board.fen(),
                'ai_move': ai_move.uci() if ai_move else None,
                'analysis': move_analysis,
                'game_id': game_id
            })
        
        return jsonify({
            'success': True,
            'fen': board.fen(),
            'ai_move': ai_move.uci() if ai_move else None,
            'analysis': move_analysis
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/analyze_position', methods=['POST'])
def analyze_position():
    """Analyze current position and provide suggestions"""
    data = request.get_json()
    fen = data.get('fen')
    
    if not fen:
        return jsonify({'error': 'No position provided'}), 400
    
    try:
        board = chess.Board(fen)
        analysis = chess_engine.analyze_position(board)
        
        return jsonify({
            'success': True,
            'analysis': analysis
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/missions')
def missions():
    """Daily missions page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    today_missions = Mission.query.filter_by(
        user_id=user.id,
        assigned_date=date.today()
    ).all()
    
    # Generate new missions if none exist for today
    if not today_missions:
        today_missions = mission_system.generate_daily_missions(user)
    
    return render_template('missions.html', user=user, missions=today_missions)

@app.route('/analysis')
def analysis():
    """Game analysis page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    recent_games = Game.query.filter_by(user_id=user.id).order_by(Game.created_at.desc()).limit(10).all()
    
    return render_template('analysis.html', user=user, games=recent_games)

@app.route('/profile')
def profile():
    """User profile and statistics"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    progress = UserProgress.query.filter_by(user_id=user.id).order_by(UserProgress.date.desc()).limit(30).all()
    
    return render_template('profile.html', user=user, progress=progress)

@app.route('/api/complete_mission', methods=['POST'])
def complete_mission():
    """Mark mission as completed"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    data = request.get_json()
    mission_id = data.get('mission_id')
    
    mission = Mission.query.filter_by(id=mission_id, user_id=session['user_id']).first()
    if not mission:
        return jsonify({'error': 'Mission not found'}), 404
    
    mission.completed = True
    mission.completed_at = datetime.utcnow()
    
    # Update user progress
    user = User.query.get(session['user_id'])
    progress = UserProgress.query.filter_by(user_id=user.id, date=date.today()).first()
    if not progress:
        progress = UserProgress(user_id=user.id, date=date.today())
        db.session.add(progress)
    
    progress.total_points += mission.points
    db.session.commit()
    
    return jsonify({'success': True, 'points': mission.points})

def save_game(game_state, result):
    """Save completed game to database"""
    user = User.query.get(session['user_id'])
    
    # Calculate game duration
    start_time = datetime.fromisoformat(game_state['start_time'])
    duration = (datetime.utcnow() - start_time).total_seconds() / 60
    
    # Create PGN from moves
    board = chess.Board()
    pgn_moves = []
    for move_uci in game_state['moves']:
        move = chess.Move.from_uci(move_uci)
        pgn_moves.append(board.san(move))
        board.push(move)
    
    pgn = ' '.join(pgn_moves)
    
    game = Game(
        user_id=user.id,
        pgn=pgn,
        result=result,
        ai_difficulty=game_state['difficulty'],
        game_type=game_state['type'],
        duration_minutes=int(duration)
    )
    
    db.session.add(game)
    
    # Update user stats
    user.games_played += 1
    if result == '1-0':  # White wins (player)
        skill_analyzer.update_rating(user, True)
    elif result == '0-1':  # Black wins (AI)
        skill_analyzer.update_rating(user, False)
    
    db.session.commit()
    return game.id
