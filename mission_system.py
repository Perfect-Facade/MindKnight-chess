from models import Mission, User, ChessPuzzle
from app import db
from datetime import datetime, date
import random
import json

class MissionSystem:
    """Manages daily missions and psychological training exercises"""
    
    def __init__(self):
        self.mission_templates = {
            'tactical': [
                {
                    'title': 'Tactical Sharpness',
                    'description': 'Solve 5 tactical puzzles under 3 minutes each',
                    'points': 20,
                    'target': {'puzzles': 5, 'time_limit': 180}
                },
                {
                    'title': 'Pattern Recognition',
                    'description': 'Identify winning combinations in 3 positions',
                    'points': 15,
                    'target': {'patterns': 3}
                }
            ],
            'endgame': [
                {
                    'title': 'Endgame Mastery',
                    'description': 'Practice King and Pawn vs King endgames',
                    'points': 18,
                    'target': {'positions': 4}
                },
                {
                    'title': 'Theoretical Endings',
                    'description': 'Master basic checkmate patterns',
                    'points': 25,
                    'target': {'checkmates': 3}
                }
            ],
            'opening': [
                {
                    'title': 'Opening Principles',
                    'description': 'Play 3 games focusing on piece development',
                    'points': 15,
                    'target': {'games': 3, 'focus': 'development'}
                },
                {
                    'title': 'Repertoire Building',
                    'description': 'Study one opening line for 20 minutes',
                    'points': 12,
                    'target': {'study_time': 1200}
                }
            ],
            'psychological': [
                {
                    'title': 'Mental Discipline',
                    'description': 'Complete 10 minutes of focused breathing exercise',
                    'points': 10,
                    'target': {'meditation_time': 600}
                },
                {
                    'title': 'Pressure Training',
                    'description': 'Play one game with time pressure (5+0 or faster)',
                    'points': 15,
                    'target': {'time_control': 300}
                },
                {
                    'title': 'Analysis Focus',
                    'description': 'Analyze one of your games for 15 minutes without distractions',
                    'points': 18,
                    'target': {'analysis_time': 900}
                }
            ]
        }
    
    def generate_daily_missions(self, user: User, date_for: date = None):
        """Generate personalized daily missions for a user"""
        if date_for is None:
            date_for = date.today()
        
        missions = []
        
        # Check if missions already exist for this date
        existing_missions = Mission.query.filter_by(
            user_id=user.id,
            assigned_date=date_for
        ).all()
        
        if existing_missions:
            return existing_missions
        
        # Generate 3-4 missions based on user's skill level and recent performance
        mission_types = self._select_mission_types(user)
        
        for mission_type in mission_types:
            template = random.choice(self.mission_templates[mission_type])
            
            mission = Mission(
                user_id=user.id,
                title=template['title'],
                description=template['description'],
                mission_type=mission_type,
                difficulty=self._calculate_mission_difficulty(user, mission_type),
                target_data=template['target'],
                points=template['points'],
                assigned_date=date_for
            )
            
            missions.append(mission)
            db.session.add(mission)
        
        db.session.commit()
        return missions
    
    def _select_mission_types(self, user: User):
        """Select appropriate mission types based on user profile"""
        # Base selection
        mission_types = ['tactical', 'psychological']
        
        # Add based on skill level
        if user.skill_rating < 1400:
            mission_types.append('opening')
        else:
            mission_types.append('endgame')
        
        # Always include one more based on recent performance
        additional_types = ['opening', 'endgame', 'tactical']
        mission_types.append(random.choice(additional_types))
        
        return mission_types[:3]  # Return 3 mission types
    
    def _calculate_mission_difficulty(self, user: User, mission_type: str):
        """Calculate appropriate difficulty for mission"""
        base_difficulty = max(1, min(5, (user.skill_rating - 1000) // 200))
        
        # Adjust based on mission type
        if mission_type == 'tactical':
            return min(5, base_difficulty + 1)  # Tactical slightly harder
        elif mission_type == 'psychological':
            return max(1, base_difficulty - 1)  # Psychological easier
        else:
            return base_difficulty
    
    def get_psychological_exercises(self, difficulty: int = 1):
        """Get psychological training exercises"""
        exercises = {
            1: [
                {
                    'name': 'Basic Breathing',
                    'description': 'Sit comfortably and focus on your breath for 5 minutes. Count each exhale from 1 to 10, then repeat.',
                    'duration': 300,
                    'instructions': [
                        'Find a quiet space and sit upright',
                        'Close your eyes and breathe naturally',
                        'Count breaths: 1 on first exhale, 2 on second, up to 10',
                        'When you reach 10, start over at 1',
                        'If your mind wanders, gently return to counting'
                    ]
                },
                {
                    'name': 'Visualization Prep',
                    'description': 'Visualize a perfect chess game scenario for 3 minutes',
                    'duration': 180,
                    'instructions': [
                        'Close your eyes and imagine sitting at a chess board',
                        'See yourself making calm, confident moves',
                        'Visualize analyzing positions clearly',
                        'Feel the satisfaction of finding strong moves',
                        'End by imagining a successful game outcome'
                    ]
                }
            ],
            2: [
                {
                    'name': 'Pressure Simulation',
                    'description': 'Practice maintaining focus under time pressure',
                    'duration': 600,
                    'instructions': [
                        'Set a timer for 2 minutes',
                        'Calculate simple math problems (17 x 23, etc.)',
                        'Focus only on accuracy, not speed',
                        'When timer rings, check your calculations',
                        'Notice how pressure affected your thinking'
                    ]
                }
            ]
        }
        
        return exercises.get(difficulty, exercises[1])
    
    def create_puzzle_mission(self, user: User, difficulty: int):
        """Create a tactical puzzle mission"""
        # This would integrate with a puzzle database
        puzzle_mission = Mission(
            user_id=user.id,
            title=f'Tactical Training Level {difficulty}',
            description=f'Solve {3 + difficulty} tactical puzzles',
            mission_type='tactical',
            difficulty=difficulty,
            target_data={'puzzles_count': 3 + difficulty, 'max_time_per_puzzle': 300 - difficulty * 30},
            points=10 + difficulty * 5,
            assigned_date=date.today()
        )
        
        db.session.add(puzzle_mission)
        db.session.commit()
        return puzzle_mission
    
    def validate_mission_completion(self, mission: Mission, completion_data: dict):
        """Validate if mission completion criteria are met"""
        if not mission.target_data:
            return True
        
        target = mission.target_data
        
        # Validate based on mission type
        if mission.mission_type == 'tactical':
            required_puzzles = target.get('puzzles', 1)
            solved_puzzles = completion_data.get('puzzles_solved', 0)
            return solved_puzzles >= required_puzzles
        
        elif mission.mission_type == 'psychological':
            required_time = target.get('meditation_time', 300)
            actual_time = completion_data.get('time_spent', 0)
            return actual_time >= required_time
        
        elif mission.mission_type == 'opening':
            if 'games' in target:
                required_games = target['games']
                played_games = completion_data.get('games_played', 0)
                return played_games >= required_games
            elif 'study_time' in target:
                required_time = target['study_time']
                study_time = completion_data.get('study_time', 0)
                return study_time >= required_time
        
        elif mission.mission_type == 'endgame':
            required_positions = target.get('positions', 1)
            practiced_positions = completion_data.get('positions_practiced', 0)
            return practiced_positions >= required_positions
        
        return False
    
    def get_mission_progress(self, mission: Mission, user_data: dict):
        """Calculate progress percentage for a mission"""
        if not mission.target_data:
            return 0
        
        target = mission.target_data
        
        if mission.mission_type == 'tactical':
            required = target.get('puzzles', 1)
            completed = user_data.get('puzzles_solved', 0)
            return min(100, (completed / required) * 100)
        
        elif mission.mission_type == 'psychological':
            required = target.get('meditation_time', 300)
            completed = user_data.get('meditation_time', 0)
            return min(100, (completed / required) * 100)
        
        # Add other mission types as needed
        return 0
    
    def get_daily_focus_exercise(self):
        """Get a daily focus exercise for the White Room mindset"""
        exercises = [
            {
                'title': 'The Empty Board',
                'description': 'Stare at an empty chess board for 2 minutes. Notice every square, every line. Train your mind to see the board as a whole.',
                'duration': 120
            },
            {
                'title': 'Move Calculation',
                'description': 'Without moving pieces, calculate a 5-move sequence in your head. Visualize each position clearly.',
                'duration': 300
            },
            {
                'title': 'Pressure Reset',
                'description': 'When feeling pressure during a game, take 3 deep breaths and remind yourself: "I am in control of my thoughts."',
                'duration': 60
            }
        ]
        
        return random.choice(exercises)
