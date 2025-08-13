import chess
import chess.engine
import random
from typing import Optional, Dict, Any
import os
import logging

class ChessEngine:
    """Chess engine wrapper for Stockfish integration and move analysis"""
    
    def __init__(self):
        self.stockfish_path = self._find_stockfish()
        self.engine = None
        self._init_engine()
    
    def _find_stockfish(self) -> Optional[str]:
        """Find Stockfish binary path"""
        possible_paths = [
            '/usr/bin/stockfish',
            '/usr/local/bin/stockfish',
            './stockfish',
            'stockfish'
        ]
        
        for path in possible_paths:
            try:
                if os.path.exists(path):
                    return path
            except:
                continue
        
        logging.warning("Stockfish not found, using fallback engine")
        return None
    
    def _init_engine(self):
        """Initialize the chess engine"""
        if self.stockfish_path:
            try:
                self.engine = chess.engine.SimpleEngine.popen_uci(self.stockfish_path)
            except Exception as e:
                logging.error(f"Failed to initialize Stockfish: {e}")
                self.engine = None
    
    def get_best_move(self, board: chess.Board, difficulty: int = 5) -> Optional[chess.Move]:
        """Get the best move for the current position with difficulty adjustment"""
        if board.is_game_over():
            return None
        
        legal_moves = list(board.legal_moves)
        if not legal_moves:
            return None
        
        # Use Stockfish if available
        if self.engine:
            try:
                # Adjust thinking time based on difficulty (1-10 scale)
                time_limit = max(0.1, difficulty * 0.2)
                
                result = self.engine.analyse(
                    board, 
                    chess.engine.Limit(time=time_limit),
                    multipv=min(3, len(legal_moves))  # Get top 3 moves
                )
                
                if isinstance(result, list) and len(result) > 0:
                    # Select move based on difficulty
                    if difficulty >= 8:
                        # Expert level - always best move
                        return result[0]['pv'][0]
                    elif difficulty >= 6:
                        # Advanced level - top 2 moves
                        move_idx = random.randint(0, min(1, len(result) - 1))
                        return result[move_idx]['pv'][0]
                    elif difficulty >= 4:
                        # Intermediate level - top 3 moves
                        move_idx = random.randint(0, min(2, len(result) - 1))
                        return result[move_idx]['pv'][0]
                    else:
                        # Beginner level - mix of good and random moves
                        if random.random() < 0.7:
                            move_idx = random.randint(0, min(2, len(result) - 1))
                            return result[move_idx]['pv'][0]
                        else:
                            return random.choice(legal_moves)
                
            except Exception as e:
                logging.error(f"Engine analysis failed: {e}")
        
        # Fallback to basic move selection
        return self._get_basic_move(board, difficulty)
    
    def _get_basic_move(self, board: chess.Board, difficulty: int) -> chess.Move:
        """Fallback move selection without engine"""
        legal_moves = list(board.legal_moves)
        
        # Basic move prioritization
        capture_moves = [m for m in legal_moves if board.is_capture(m)]
        check_moves = [m for m in legal_moves if board.gives_check(m)]
        
        if difficulty >= 6 and capture_moves:
            return random.choice(capture_moves)
        elif difficulty >= 4 and check_moves and random.random() < 0.5:
            return random.choice(check_moves)
        else:
            return random.choice(legal_moves)
    
    def analyze_move(self, board: chess.Board, move: chess.Move) -> Dict[str, Any]:
        """Analyze the quality of a move"""
        analysis = {
            'move': move.uci(),
            'type': self._categorize_move(board, move),
            'quality': 'good',  # Default
            'suggestion': '',
            'evaluation': None
        }
        
        if self.engine:
            try:
                # Analyze position before move
                eval_before = self.engine.analyse(board, chess.engine.Limit(time=0.1))
                
                # Make the move
                board.push(move)
                eval_after = self.engine.analyse(board, chess.engine.Limit(time=0.1))
                
                # Compare evaluations
                score_before = eval_before['score'].relative.score(mate_score=10000)
                score_after = -eval_after['score'].relative.score(mate_score=10000)  # Flip for opponent
                
                score_diff = score_after - score_before if score_before and score_after else 0
                
                analysis['evaluation'] = score_after
                
                # Categorize move quality
                if score_diff >= 100:
                    analysis['quality'] = 'excellent'
                    analysis['suggestion'] = 'Great move! You gained a significant advantage.'
                elif score_diff >= 50:
                    analysis['quality'] = 'good'
                    analysis['suggestion'] = 'Solid move that improves your position.'
                elif score_diff >= -50:
                    analysis['quality'] = 'okay'
                    analysis['suggestion'] = 'Reasonable move, but consider alternatives.'
                elif score_diff >= -150:
                    analysis['quality'] = 'dubious'
                    analysis['suggestion'] = 'This move weakens your position. Look for better options.'
                else:
                    analysis['quality'] = 'blunder'
                    analysis['suggestion'] = 'This is a serious mistake. Review the position carefully.'
                
                # Undo the move
                board.pop()
                
            except Exception as e:
                logging.error(f"Move analysis failed: {e}")
        
        return analysis
    
    def analyze_position(self, board: chess.Board) -> Dict[str, Any]:
        """Analyze the current position and provide insights"""
        analysis = {
            'evaluation': 0,
            'best_moves': [],
            'threats': [],
            'strategic_advice': '',
            'tactical_motifs': []
        }
        
        if self.engine:
            try:
                result = self.engine.analyse(
                    board, 
                    chess.engine.Limit(time=1.0),
                    multipv=3
                )
                
                if isinstance(result, list):
                    analysis['best_moves'] = [
                        {
                            'move': pv_info['pv'][0].uci(),
                            'evaluation': pv_info['score'].relative.score(mate_score=10000)
                        }
                        for pv_info in result[:3]
                    ]
                    
                    if result:
                        main_eval = result[0]['score'].relative.score(mate_score=10000)
                        analysis['evaluation'] = main_eval or 0
                
            except Exception as e:
                logging.error(f"Position analysis failed: {e}")
        
        # Add strategic insights
        analysis['strategic_advice'] = self._get_strategic_advice(board)
        analysis['tactical_motifs'] = self._detect_tactical_motifs(board)
        
        return analysis
    
    def _categorize_move(self, board: chess.Board, move: chess.Move) -> str:
        """Categorize the type of move"""
        if board.is_capture(move):
            return 'capture'
        elif board.gives_check(move):
            return 'check'
        elif board.is_castling(move):
            return 'castling'
        elif move.promotion:
            return 'promotion'
        else:
            return 'quiet'
    
    def _get_strategic_advice(self, board: chess.Board) -> str:
        """Generate strategic advice based on position"""
        advice = []
        
        # Check king safety
        if not board.has_castling_rights(board.turn):
            advice.append("Consider king safety - castling is no longer possible.")
        
        # Check piece development
        back_rank_pieces = 0
        for square in chess.SquareSet(chess.BB_RANK_1 if board.turn else chess.BB_RANK_8):
            piece = board.piece_at(square)
            if piece and piece.color == board.turn and piece.piece_type in [chess.KNIGHT, chess.BISHOP]:
                back_rank_pieces += 1
        
        if back_rank_pieces > 1:
            advice.append("Focus on piece development - bring your knights and bishops into the game.")
        
        # Check center control
        center_squares = [chess.D4, chess.D5, chess.E4, chess.E5]
        center_control = sum(1 for sq in center_squares if board.piece_at(sq) and board.piece_at(sq).color == board.turn)
        
        if center_control == 0:
            advice.append("Try to control the center with pawns and pieces.")
        
        return " ".join(advice) if advice else "Continue with your plan, maintaining piece coordination."
    
    def _detect_tactical_motifs(self, board: chess.Board) -> list:
        """Detect common tactical patterns"""
        motifs = []
        
        # Look for pins, forks, etc. (simplified detection)
        for move in board.legal_moves:
            if board.is_capture(move):
                motifs.append('capture_available')
                break
        
        if board.is_check():
            motifs.append('in_check')
        
        return motifs
    
    def close(self):
        """Clean up engine resources"""
        if self.engine:
            try:
                self.engine.quit()
            except:
                pass
