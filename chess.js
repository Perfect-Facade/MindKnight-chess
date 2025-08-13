/**
 * Chess Game Utilities and Helper Functions
 * White Room Chess Application
 */

class ChessGameUtils {
    constructor() {
        this.moveHistory = [];
        this.currentPosition = 0;
        this.analysisCache = new Map();
    }

    /**
     * Convert chess.js move to algebraic notation
     */
    moveToAlgebraic(game, move) {
        try {
            const moveObj = game.move(move);
            game.undo(); // Undo to maintain state
            return moveObj ? moveObj.san : move;
        } catch (e) {
            return move;
        }
    }

    /**
     * Format time duration
     */
    formatTime(seconds) {
        const hours = Math.floor(seconds / 3600);
        const minutes = Math.floor((seconds % 3600) / 60);
        const secs = seconds % 60;
        
        if (hours > 0) {
            return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
        }
        return `${minutes}:${secs.toString().padStart(2, '0')}`;
    }

    /**
     * Evaluate position strength description
     */
    evaluationToText(score) {
        if (score === null || score === undefined) return 'Equal';
        
        const absScore = Math.abs(score);
        
        if (absScore < 50) return 'Equal';
        if (absScore < 100) return score > 0 ? 'Slightly better for White' : 'Slightly better for Black';
        if (absScore < 200) return score > 0 ? 'Better for White' : 'Better for Black';
        if (absScore < 500) return score > 0 ? 'Much better for White' : 'Much better for Black';
        
        return score > 0 ? 'Winning for White' : 'Winning for Black';
    }

    /**
     * Get piece symbol for display
     */
    getPieceSymbol(piece) {
        const symbols = {
            'p': '♟', 'P': '♙',
            'r': '♜', 'R': '♖', 
            'n': '♞', 'N': '♘',
            'b': '♝', 'B': '♗',
            'q': '♛', 'Q': '♕',
            'k': '♚', 'K': '♔'
        };
        return symbols[piece] || piece;
    }

    /**
     * Calculate evaluation bar position (0-100)
     */
    calculateEvalBarPosition(score) {
        if (score === null || score === undefined) return 50;
        
        // Clamp score to reasonable range
        const clampedScore = Math.max(-1000, Math.min(1000, score));
        
        // Convert to percentage (50 = equal, 0 = black winning, 100 = white winning)
        return Math.round(50 + (clampedScore / 1000) * 50);
    }

    /**
     * Format move analysis for display
     */
    formatMoveAnalysis(analysis) {
        if (!analysis) return 'No analysis available';
        
        const quality = analysis.quality || 'unknown';
        const suggestion = analysis.suggestion || '';
        const moveType = analysis.type || 'move';
        
        let qualityColor = 'secondary';
        switch (quality) {
            case 'excellent': qualityColor = 'success'; break;
            case 'good': qualityColor = 'primary'; break;
            case 'okay': qualityColor = 'info'; break;
            case 'dubious': qualityColor = 'warning'; break;
            case 'blunder': qualityColor = 'danger'; break;
        }
        
        return {
            quality: quality.charAt(0).toUpperCase() + quality.slice(1),
            qualityColor,
            suggestion,
            moveType: moveType.charAt(0).toUpperCase() + moveType.slice(1),
            evaluation: analysis.evaluation
        };
    }

    /**
     * Generate move history HTML
     */
    generateMoveHistoryHTML(moves, currentMove = -1) {
        if (!moves || moves.length === 0) {
            return '<p class="text-muted text-center">No moves yet</p>';
        }
        
        let html = '<div class="move-list">';
        
        for (let i = 0; i < moves.length; i += 2) {
            const moveNum = Math.floor(i / 2) + 1;
            const whiteMove = moves[i];
            const blackMove = moves[i + 1];
            
            html += `<div class="move-pair mb-1">`;
            html += `<span class="move-number text-muted">${moveNum}.</span>`;
            
            // White move
            const whiteClass = currentMove === i ? 'active' : '';
            html += `<span class="move-item ${whiteClass}" data-move="${i}">${whiteMove}</span>`;
            
            // Black move (if exists)
            if (blackMove) {
                const blackClass = currentMove === i + 1 ? 'active' : '';
                html += `<span class="move-item ${blackClass}" data-move="${i + 1}">${blackMove}</span>`;
            }
            
            html += `</div>`;
        }
        
        html += '</div>';
        return html;
    }

    /**
     * Show loading state
     */
    showLoading(element, message = 'Loading...') {
        if (typeof element === 'string') {
            element = document.getElementById(element);
        }
        
        if (element) {
            element.innerHTML = `
                <div class="text-center py-3">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">Loading...</span>
                    </div>
                    <div class="mt-2 text-muted">${message}</div>
                </div>
            `;
        }
    }

    /**
     * Show error state
     */
    showError(element, message = 'An error occurred') {
        if (typeof element === 'string') {
            element = document.getElementById(element);
        }
        
        if (element) {
            element.innerHTML = `
                <div class="text-center py-3">
                    <i class="fas fa-exclamation-triangle text-warning fa-2x mb-2"></i>
                    <div class="text-muted">${message}</div>
                </div>
            `;
        }
    }

    /**
     * Animate evaluation bar change
     */
    animateEvalBar(position) {
        const evalBar = document.querySelector('.eval-indicator');
        if (evalBar) {
            evalBar.style.left = `${position}%`;
        }
    }

    /**
     * Update turn indicator
     */
    updateTurnIndicator(isPlayerTurn) {
        const indicator = document.getElementById('turn-indicator');
        if (indicator) {
            if (isPlayerTurn) {
                indicator.textContent = 'Your turn';
                indicator.className = 'badge bg-success turn-indicator';
            } else {
                indicator.textContent = 'AI thinking...';
                indicator.className = 'badge bg-warning turn-indicator';
            }
        }
    }

    /**
     * Show game result modal
     */
    showGameResult(result, gameId) {
        const modal = document.getElementById('gameOverModal');
        const resultDiv = document.getElementById('game-result');
        
        let resultText, iconClass, resultClass;
        
        if (result === '1-0') {
            resultText = 'Congratulations! You won!';
            iconClass = 'fas fa-trophy victory';
            resultClass = 'text-success';
        } else if (result === '0-1') {
            resultText = 'Game Over. Better luck next time!';
            iconClass = 'fas fa-times-circle defeat';
            resultClass = 'text-danger';
        } else {
            resultText = 'Draw! Well played!';
            iconClass = 'fas fa-handshake draw';
            resultClass = 'text-warning';
        }
        
        if (resultDiv) {
            resultDiv.innerHTML = `
                <i class="${iconClass} game-result-icon"></i>
                <h4 class="${resultClass}">${resultText}</h4>
                ${gameId ? `<p class="text-muted">Game #${gameId} saved to your history</p>` : ''}
            `;
        }
        
        if (modal && typeof bootstrap !== 'undefined') {
            const bsModal = new bootstrap.Modal(modal);
            bsModal.show();
        }
    }

    /**
     * Cache analysis result
     */
    cacheAnalysis(fen, analysis) {
        this.analysisCache.set(fen, {
            analysis,
            timestamp: Date.now()
        });
        
        // Clean old cache entries (older than 10 minutes)
        const tenMinutesAgo = Date.now() - (10 * 60 * 1000);
        for (const [key, value] of this.analysisCache.entries()) {
            if (value.timestamp < tenMinutesAgo) {
                this.analysisCache.delete(key);
            }
        }
    }

    /**
     * Get cached analysis
     */
    getCachedAnalysis(fen) {
        const cached = this.analysisCache.get(fen);
        if (cached && Date.now() - cached.timestamp < (10 * 60 * 1000)) {
            return cached.analysis;
        }
        return null;
    }

    /**
     * Debounce function for API calls
     */
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }

    /**
     * Show notification
     */
    showNotification(message, type = 'info', duration = 3000) {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
        alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
        
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        document.body.appendChild(alertDiv);
        
        // Auto remove after duration
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, duration);
    }

    /**
     * Format evaluation score for display
     */
    formatEvaluationScore(score) {
        if (score === null || score === undefined) return '0.0';
        
        const formattedScore = (score / 100).toFixed(1);
        return score > 0 ? `+${formattedScore}` : formattedScore;
    }

    /**
     * Get difficulty description
     */
    getDifficultyDescription(level) {
        const descriptions = {
            1: 'Beginner',
            2: 'Novice', 
            3: 'Amateur',
            4: 'Club Player',
            5: 'Intermediate',
            6: 'Advanced',
            7: 'Expert',
            8: 'Master',
            9: 'Grandmaster',
            10: 'World Champion'
        };
        return descriptions[level] || `Level ${level}`;
    }

    /**
     * Validate move format
     */
    isValidMoveFormat(move) {
        // UCI format: e2e4, e7e5, etc.
        const uciPattern = /^[a-h][1-8][a-h][1-8][qrbnQRBN]?$/;
        return uciPattern.test(move);
    }

    /**
     * Get piece value for basic evaluation
     */
    getPieceValue(piece) {
        const values = {
            'p': 1, 'P': 1,
            'n': 3, 'N': 3,
            'b': 3, 'B': 3,
            'r': 5, 'R': 5,
            'q': 9, 'Q': 9,
            'k': 0, 'K': 0
        };
        return values[piece] || 0;
    }

    /**
     * Initialize tooltips if Bootstrap is available
     */
    initializeTooltips() {
        if (typeof bootstrap !== 'undefined' && bootstrap.Tooltip) {
            const tooltipElements = document.querySelectorAll('[data-bs-toggle="tooltip"]');
            tooltipElements.forEach(el => new bootstrap.Tooltip(el));
        }
    }

    /**
     * Log chess events for analytics
     */
    logChessEvent(eventType, eventData = {}) {
        const event = {
            type: eventType,
            timestamp: Date.now(),
            data: eventData
        };
        
        console.log('Chess Event:', event);
        
        // Could be extended to send to analytics service
        // analytics.track(eventType, eventData);
    }
}

// Global utility instance
const chessUtils = new ChessGameUtils();

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = ChessGameUtils;
}

// Helper functions for backward compatibility
function formatTime(seconds) {
    return chessUtils.formatTime(seconds);
}

function showNotification(message, type, duration) {
    return chessUtils.showNotification(message, type, duration);
}

function formatEvaluation(score) {
    return chessUtils.formatEvaluationScore(score);
}
