# White Room Chess

## Overview

White Room Chess is a Flask-based chess training application that combines adaptive AI gameplay with psychological training methodologies inspired by the "White Room" concept. The application provides personalized chess instruction through AI analysis, daily missions, and skill-based difficulty adaptation. Users can play against AI opponents of varying difficulty levels, complete tactical puzzles, and receive detailed move-by-move analysis to improve their chess skills.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

**Backend Framework**: Flask with SQLAlchemy for database operations and MVC architecture separation through dedicated route handlers, models, and business logic modules.

**Database Schema**: Uses SQLAlchemy ORM with models for User management (including skill ratings and game history), Game storage (with PGN notation and move analysis), Mission system (daily training tasks), and UserProgress tracking.

**Chess Engine Integration**: Implements Stockfish chess engine wrapper through python-chess library for move analysis and AI opponent logic. Falls back to random move selection when Stockfish is unavailable.

**Skill Analysis System**: Custom ELO-like rating system that adapts AI difficulty based on user performance. Analyzes recent game patterns to provide personalized recommendations and adjust training complexity.

**Mission System**: Daily training task generator that creates personalized chess exercises based on user skill level. Includes tactical puzzles, endgame practice, opening studies, and psychological training components.

**Frontend Architecture**: Server-side rendered templates using Jinja2 with Bootstrap dark theme. Interactive chess board implemented using Chess.js for game logic and Chessboard.js for visualization. AJAX calls handle real-time game interactions and move analysis.

**Authentication**: Session-based user authentication with password hashing using Werkzeug security utilities.

**Game Types**: Supports multiple game modes including casual play, training sessions, and puzzle solving with different AI difficulty levels.

## External Dependencies

**Chess Libraries**: python-chess for chess logic, move validation, and engine communication; Chess.js and Chessboard.js for frontend chess board visualization and interaction.

**Chess Engine**: Stockfish integration for move analysis and AI opponent behavior (optional dependency with fallback).

**Database**: SQLAlchemy ORM with configurable database backend via DATABASE_URL environment variable.

**Frontend Framework**: Bootstrap CSS framework with dark theme styling and Font Awesome icons for UI components.

**Web Framework**: Flask with extensions including Flask-SQLAlchemy for database operations and ProxyFix for deployment compatibility.

**Security**: Werkzeug for password hashing and session management through Flask's built-in session handling.