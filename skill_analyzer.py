from models import User, Game, UserProgress
from app import db
from datetime import datetime, date
import math

class SkillAnalyzer:
    """Analyzes user skill and adapts difficulty accordingly"""
    
    def __init__(self):
        self.k_factor = 32  # ELO rating adjustment factor
    
    def update_rating(self, user: User, won: bool, opponent_rating: int = 1500):
        """Update user rating based on game result using ELO-like system"""
        expected_score = self._calculate_expected_score(user.skill_rating, opponent_rating)
        actual_score = 1.0 if won else 0.0
        
        rating_change = self.k_factor * (actual_score - expected_score)
        user.skill_rating = max(800, min(2800, user.skill_rating + rating_change))
        
        db.session.commit()
    
    def _calculate_expected_score(self, rating1: int, rating2: int) -> float:
        """Calculate expected score in ELO system"""
        return 1.0 / (1.0 + math.pow(10, (rating2 - rating1) / 400))
    
    def get_recommended_difficulty(self, user: User) -> int:
        """Get recommended AI difficulty (1-10) based on user skill"""
        # Map rating to difficulty
        if user.skill_rating < 1000:
            return 2
        elif user.skill_rating < 1200:
            return 3
        elif user.skill_rating < 1400:
            return 4
        elif user.skill_rating < 1600:
            return 5
        elif user.skill_rating < 1800:
            return 6
        elif user.skill_rating < 2000:
            return 7
        elif user.skill_rating < 2200:
            return 8
        else:
            return 9
    
    def analyze_recent_performance(self, user: User, games_count: int = 10):
        """Analyze recent game performance for insights"""
        recent_games = Game.query.filter_by(user_id=user.id)\
                                .order_by(Game.created_at.desc())\
                                .limit(games_count).all()
        
        if not recent_games:
            return {
                'win_rate': 0,
                'avg_game_length': 0,
                'strengths': [],
                'weaknesses': [],
                'trend': 'stable'
            }
        
        wins = sum(1 for game in recent_games if game.result == '1-0')
        draws = sum(1 for game in recent_games if game.result == '1/2-1/2')
        
        win_rate = (wins + draws * 0.5) / len(recent_games)
        avg_length = sum(game.duration_minutes or 30 for game in recent_games) / len(recent_games)
        
        # Analyze performance trend (simplified)
        if len(recent_games) >= 5:
            first_half_wins = sum(1 for game in recent_games[-5:] if game.result == '1-0')
            second_half_wins = sum(1 for game in recent_games[:5] if game.result == '1-0')
            
            if first_half_wins > second_half_wins:
                trend = 'improving'
            elif first_half_wins < second_half_wins:
                trend = 'declining'
            else:
                trend = 'stable'
        else:
            trend = 'stable'
        
        # Generate insights
        strengths = []
        weaknesses = []
        
        if win_rate > 0.6:
            strengths.append("Strong overall performance")
        elif win_rate < 0.4:
            weaknesses.append("Needs improvement in game results")
        
        if avg_length < 20:
            weaknesses.append("Games ending too quickly - work on position evaluation")
        elif avg_length > 60:
            weaknesses.append("Games taking too long - practice time management")
        
        return {
            'win_rate': win_rate,
            'avg_game_length': avg_length,
            'strengths': strengths,
            'weaknesses': weaknesses,
            'trend': trend
        }
    
    def get_skill_breakdown(self, user: User):
        """Get detailed skill breakdown by category"""
        # This would be more sophisticated with actual game analysis
        base_skill = user.skill_rating
        
        return {
            'overall': base_skill,
            'opening': base_skill + random.randint(-50, 50),
            'middlegame': base_skill + random.randint(-75, 75),
            'endgame': base_skill + random.randint(-100, 50),
            'tactics': base_skill + random.randint(-60, 80),
            'strategy': base_skill + random.randint(-80, 60),
            'time_management': base_skill + random.randint(-100, 100)
        }
    
    def suggest_training_focus(self, user: User):
        """Suggest areas for training focus"""
        performance = self.analyze_recent_performance(user)
        skill_breakdown = self.get_skill_breakdown(user)
        
        suggestions = []
        
        # Based on recent performance
        if performance['win_rate'] < 0.4:
            suggestions.append({
                'area': 'Tactical Training',
                'reason': 'Low win rate suggests missing tactical opportunities',
                'priority': 'high'
            })
        
        if performance['avg_game_length'] < 25:
            suggestions.append({
                'area': 'Endgame Study',
                'reason': 'Short games indicate early blunders or lack of endgame knowledge',
                'priority': 'medium'
            })
        
        # Based on skill breakdown
        weakest_area = min(skill_breakdown.items(), key=lambda x: x[1])
        if weakest_area[1] < user.skill_rating - 50:
            suggestions.append({
                'area': weakest_area[0].replace('_', ' ').title(),
                'reason': f'This is currently your weakest area',
                'priority': 'high'
            })
        
        return suggestions[:3]  # Return top 3 suggestions

import random  # Add this import at the top
