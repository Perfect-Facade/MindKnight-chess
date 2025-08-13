/**
 * Interactive Chess Board Implementation
 * White Room Chess Application
 * Uses Chess.js for game logic and Chessboard.js for visualization
 */

class ChessBoard {
    constructor() {
        this.game = new Chess();
        this.board = null;
        this.gameSettings = {
            difficulty: 5,
            gameType: 'casual',
            userId: null
        };
        this.isPlayerTurn = true;
        this.gameActive = false;
        this.moveHistory = [];
        this.currentAnalysis = null;
    }

    /**
     * Initialize the chess board and game
     */
    initialize(settings = {}) {
        this.gameSettings = { ...this.gameSettings, ...settings };
        
        // Initialize the visual board
        const boardConfig = {
            draggable: true,
            position: 'start',
            onDragStart: this.onDragStart.bind(this),
            onDrop: this.onDrop.bind(this),
            onMouseoverSquare: this.onMouseoverSquare.bind(this),
            onMouseoutSquare: this.onMouseoutSquare.bind(this),
            pieceTheme: 'https://chessboardjs.com/img/chesspieces/wikipedia/{piece}.png'
        };

        this.board = Chessboard('chess-board', boardConfig);
        
        // Initialize game state
        this.startNewGame();
        
        // Bind event handlers
        this.bindEventHandlers();
        
        // Initialize UI
        this.updateGameState();
        
        chessUtils.logChessEvent('board_initialized', this.gameSettings);
    }

    /**
     * Start a new chess game
     */
    startNewGame() {
        this.game.reset();
        this.board.position('start');
        this.gameActive = true;
        this.isPlayerTurn = true;
        this.moveHistory = [];
        this.currentAnalysis = null;
        
        // Make API call to initialize game on server
        fetch('/api/new_game', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                difficulty: this.gameSettings.difficulty,
                type: this.gameSettings.gameType
            })
        })
        .then(response => response.json())
        .then(data => {
            if (!data.success) {
                chessUtils.showNotification('Failed to start new game', 'danger');
                console.error('Game initialization failed:', data.error);
            } else {
                chessUtils.logChessEvent('game_started', this.gameSettings);
            }
        })
        .catch(error => {
            chessUtils.showNotification('Network error starting game', 'danger');
            console.error('Network error:', error);
        });

        this.updateGameState();
        this.clearAnalysis();
        this.updateMoveHistory();
    }

    /**
     * Handle piece drag start
     */
    onDragStart(source, piece, position, orientation) {
        // Don't allow moves if game is over or not player's turn
        if (!this.gameActive || !this.isPlayerTurn) {
            return false;
        }

        // Only allow player to move white pieces
        if (piece.search(/^b/) !== -1) {
            return false;
        }

        // Don't allow moves from empty squares
        if (this.game.get(source) === null) {
            return false;
        }

        return true;
    }

    /**
     * Handle piece drop
     */
    onDrop(source, target) {
        // Check if the move is legal
        const move = this.game.move({
            from: source,
            to: target,
            promotion: 'q' // Always promote to queen for now
        });

        // If move is illegal, return piece to original position
        if (move === null) {
            return 'snapback';
        }

        // Move is legal, process it
        this.processMoveAndGetResponse(move);
    }

    /**
     * Process player move and get AI response
     */
    async processMoveAndGetResponse(move) {
        this.isPlayerTurn = false;
        this.updateGameState();
        
        try {
            const response = await fetch('/api/make_move', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    move: move.from + move.to + (move.promotion || '')
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Move failed');
            }

            // Update move history
            this.moveHistory.push(move.san);
            
            // Display move analysis
            if (data.analysis) {
                this.displayMoveAnalysis(data.analysis);
            }

            // Check if game is over
            if (data.game_over) {
                this.handleGameOver(data.result, data.game_id);
                return;
            }

            // Process AI move if provided
            if (data.ai_move) {
                await this.processAIMove(data.ai_move);
            }

            // Update board position
            this.board.position(data.fen);
            this.isPlayerTurn = true;
            
        } catch (error) {
            console.error('Move processing error:', error);
            chessUtils.showNotification('Error processing move: ' + error.message, 'danger');
            
            // Revert the move
            this.game.undo();
            this.board.position(this.game.fen());
            this.isPlayerTurn = true;
        }

        this.updateGameState();
        this.updateMoveHistory();
    }

    /**
     * Process AI move with animation delay
     */
    async processAIMove(aiMoveUci) {
        // Add a slight delay to show AI is "thinking"
        await new Promise(resolve => setTimeout(resolve, 500));
        
        try {
            // Parse UCI move and make it on the game
            const from = aiMoveUci.substring(0, 2);
            const to = aiMoveUci.substring(2, 4);
            const promotion = aiMoveUci.length > 4 ? aiMoveUci.substring(4) : null;
            
            const aiMove = this.game.move({
                from: from,
                to: to,
                promotion: promotion
            });

            if (aiMove) {
                this.moveHistory.push(aiMove.san);
                chessUtils.logChessEvent('ai_move', { move: aiMove.san, uci: aiMoveUci });
            }
            
        } catch (error) {
            console.error('AI move processing error:', error);
        }
    }

    /**
     * Handle game over
     */
    handleGameOver(result, gameId) {
        this.gameActive = false;
        this.isPlayerTurn = false;
        
        chessUtils.logChessEvent('game_ended', {
            result: result,
            gameId: gameId,
            moveCount: this.moveHistory.length
        });
        
        // Show result modal
        chessUtils.showGameResult(result, gameId);
        
        this.updateGameState();
    }

    /**
     * Handle square mouseover (for highlighting legal moves)
     */
    onMouseoverSquare(square, piece) {
        if (!this.gameActive || !this.isPlayerTurn) return;
        
        // Get legal moves for this square
        const moves = this.game.moves({
            square: square,
            verbose: true
        });

        // Highlight the square and legal moves
        if (moves.length > 0) {
            this.highlightSquare(square);
            
            // Highlight legal move squares
            for (let i = 0; i < moves.length; i++) {
                this.highlightSquare(moves[i].to);
            }
        }
    }

    /**
     * Handle square mouseout
     */
    onMouseoutSquare(square, piece) {
        this.removeHighlights();
    }

    /**
     * Highlight a square
     */
    highlightSquare(square) {
        const squareEl = document.querySelector(`#chess-board .square-${square}`);
        if (squareEl) {
            squareEl.classList.add('highlight1-32417');
        }
    }

    /**
     * Remove all square highlights
     */
    removeHighlights() {
        const highlightedSquares = document.querySelectorAll('#chess-board .square-55d63.highlight1-32417');
        highlightedSquares.forEach(square => {
            square.classList.remove('highlight1-32417');
        });
    }

    /**
     * Update game state UI elements
     */
    updateGameState() {
        // Update turn indicator
        chessUtils.updateTurnIndicator(this.isPlayerTurn && this.gameActive);
        
        // Update game status
        const statusElement = document.getElementById('game-status');
        if (statusElement) {
            let statusText = '';
            
            if (!this.gameActive) {
                statusText = 'Game Over';
            } else if (this.game.in_check()) {
                statusText = this.isPlayerTurn ? 'You are in check!' : 'AI is in check';
            } else if (this.isPlayerTurn) {
                statusText = 'Your turn';
            } else {
                statusText = 'AI is thinking...';
            }
            
            // Update any additional status displays
            const additionalStatus = document.createElement('div');
            additionalStatus.innerHTML = `<small class="text-muted">${statusText}</small>`;
        }
        
        // Update evaluation if available
        this.updatePositionEvaluation();
    }

    /**
     * Update position evaluation display
     */
    async updatePositionEvaluation() {
        const evalElement = document.getElementById('eval-score');
        const evalBar = document.querySelector('.progress-bar');
        
        if (!evalElement) return;
        
        try {
            // Check cache first
            const fen = this.game.fen();
            let cachedAnalysis = chessUtils.getCachedAnalysis(fen);
            
            if (cachedAnalysis) {
                this.displayPositionEvaluation(cachedAnalysis);
                return;
            }
            
            // Request analysis from server
            const response = await fetch('/api/analyze_position', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ fen: fen })
            });

            if (response.ok) {
                const data = await response.json();
                if (data.success && data.analysis) {
                    chessUtils.cacheAnalysis(fen, data.analysis);
                    this.displayPositionEvaluation(data.analysis);
                }
            }
        } catch (error) {
            console.error('Evaluation error:', error);
        }
    }

    /**
     * Display position evaluation
     */
    displayPositionEvaluation(analysis) {
        const evalElement = document.getElementById('eval-score');
        const evalBar = document.querySelector('.progress-bar');
        
        if (evalElement && analysis.evaluation !== null) {
            const formattedScore = chessUtils.formatEvaluationScore(analysis.evaluation);
            evalElement.textContent = formattedScore;
            
            // Update evaluation bar
            if (evalBar) {
                const position = chessUtils.calculateEvalBarPosition(analysis.evaluation);
                evalBar.style.width = `${position}%`;
            }
        }
    }

    /**
     * Display move analysis
     */
    displayMoveAnalysis(analysis) {
        const analysisElement = document.getElementById('move-analysis');
        if (!analysisElement) return;
        
        const formatted = chessUtils.formatMoveAnalysis(analysis);
        
        analysisElement.innerHTML = `
            <div class="analysis-result">
                <div class="d-flex justify-content-between align-items-center mb-2">
                    <span class="fw-bold">Last Move:</span>
                    <span class="badge bg-${formatted.qualityColor}">${formatted.quality}</span>
                </div>
                <div class="mb-2">
                    <small class="text-muted">Move Type:</small>
                    <span class="ms-1">${formatted.moveType}</span>
                </div>
                ${formatted.suggestion ? `
                    <div class="analysis-suggestion">
                        <small class="text-muted d-block">Suggestion:</small>
                        <p class="mb-0 small">${formatted.suggestion}</p>
                    </div>
                ` : ''}
            </div>
        `;
        
        this.currentAnalysis = analysis;
    }

    /**
     * Update move history display
     */
    updateMoveHistory() {
        const historyElement = document.getElementById('move-history');
        if (!historyElement) return;
        
        const historyHTML = chessUtils.generateMoveHistoryHTML(this.moveHistory);
        historyElement.innerHTML = historyHTML;
        
        // Scroll to bottom
        historyElement.scrollTop = historyElement.scrollHeight;
    }

    /**
     * Clear analysis display
     */
    clearAnalysis() {
        const analysisElement = document.getElementById('move-analysis');
        if (analysisElement) {
            analysisElement.innerHTML = '<p class="text-muted text-center">Make a move to see analysis</p>';
        }
        
        const evalElement = document.getElementById('eval-score');
        if (evalElement) {
            evalElement.textContent = '0.0';
        }
        
        const evalBar = document.querySelector('.progress-bar');
        if (evalBar) {
            evalBar.style.width = '50%';
        }
    }

    /**
     * Get hint for current position
     */
    async getHint() {
        if (!this.gameActive || !this.isPlayerTurn) {
            chessUtils.showNotification('No hint available', 'info');
            return;
        }
        
        try {
            chessUtils.showNotification('Analyzing position...', 'info', 1000);
            
            const response = await fetch('/api/analyze_position', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ fen: this.game.fen() })
            });

            const data = await response.json();
            
            if (data.success && data.analysis && data.analysis.best_moves && data.analysis.best_moves.length > 0) {
                const bestMove = data.analysis.best_moves[0];
                const moveUci = bestMove.move;
                
                // Highlight the suggested move
                const from = moveUci.substring(0, 2);
                const to = moveUci.substring(2, 4);
                
                this.highlightSquare(from);
                this.highlightSquare(to);
                
                chessUtils.showNotification(`Hint: Consider ${from} to ${to}`, 'info', 3000);
                
                // Remove highlight after 3 seconds
                setTimeout(() => {
                    this.removeHighlights();
                }, 3000);
                
            } else {
                chessUtils.showNotification('No hint available for this position', 'info');
            }
            
        } catch (error) {
            console.error('Hint error:', error);
            chessUtils.showNotification('Error getting hint', 'danger');
        }
    }

    /**
     * Flip the board
     */
    flip() {
        this.board.flip();
    }

    /**
     * Resize board for responsive design
     */
    resize() {
        if (this.board) {
            this.board.resize();
        }
    }

    /**
     * Bind event handlers
     */
    bindEventHandlers() {
        // New game button
        const newGameBtn = document.getElementById('new-game-btn');
        if (newGameBtn) {
            newGameBtn.addEventListener('click', () => {
                if (confirm('Start a new game? Current progress will be lost.')) {
                    this.startNewGame();
                }
            });
        }

        // New game modal button
        const newGameModalBtn = document.getElementById('new-game-modal-btn');
        if (newGameModalBtn) {
            newGameModalBtn.addEventListener('click', () => {
                this.startNewGame();
                // Close modal
                const modal = bootstrap.Modal.getInstance(document.getElementById('gameOverModal'));
                if (modal) modal.hide();
            });
        }

        // Analyze button
        const analyzeBtn = document.getElementById('analyze-btn');
        if (analyzeBtn) {
            analyzeBtn.addEventListener('click', () => {
                this.updatePositionEvaluation();
            });
        }

        // Hint button
        const hintBtn = document.getElementById('hint-btn');
        if (hintBtn) {
            hintBtn.addEventListener('click', () => {
                this.getHint();
            });
        }

        // Window resize handler
        window.addEventListener('resize', chessUtils.debounce(() => {
            this.resize();
        }, 250));
    }

    /**
     * Get current game state
     */
    getGameState() {
        return {
            fen: this.game.fen(),
            pgn: this.game.pgn(),
            moveHistory: this.moveHistory,
            gameActive: this.gameActive,
            isPlayerTurn: this.isPlayerTurn
        };
    }

    /**
     * Load game from PGN
     */
    loadPGN(pgn) {
        try {
            this.game.load_pgn(pgn);
            this.board.position(this.game.fen());
            
            // Rebuild move history
            const history = this.game.history();
            this.moveHistory = [...history];
            
            this.updateMoveHistory();
            this.updateGameState();
            
            return true;
        } catch (error) {
            console.error('Error loading PGN:', error);
            chessUtils.showNotification('Error loading game', 'danger');
            return false;
        }
    }
}

// Global chess board instance
let chessBoard = null;

/**
 * Initialize chess game with given settings
 */
function initializeChessGame(settings = {}) {
    if (chessBoard) {
        chessBoard = null;
    }
    
    chessBoard = new ChessBoard();
    chessBoard.initialize(settings);
    
    // Initialize tooltips
    chessUtils.initializeTooltips();
}

/**
 * Get current chess board instance
 */
function getChessBoard() {
    return chessBoard;
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { ChessBoard, initializeChessGame, getChessBoard };
}
