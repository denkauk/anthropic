## File: `README.md`

```markdown
# Week 1: Agentic Loops & Core API Study Project

Complete production-ready codebase for **Claude Certified Architect Foundations** exam preparation, focusing on Domain 1.1: Agentic Loops & Core API.

## 🎯 Learning Objectives

- Master agentic loop architecture and lifecycle management
- Understand `stop_reason` evaluation patterns
- Implement production-grade agent orchestration
- Identify and avoid common anti-patterns
- Prepare for certification exam scenarios

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Clone or create project directory
cd week1-agentic-loops

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.template .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 2. Run Daily Exercises

```bash
# Day 2: Agentic Lifecycle Demo
python src/day2_agentic_lifecycle.py

# Day 3: Minimal Agent Implementation
python src/day3_minimal_agent.py

# Day 4: Anti-patterns vs Best Practices
python src/day4_antipatterns.py

# Day 5: Practice Quiz
python src/day5_practice_quiz.py
```

## 📚 Study Materials

- **Day 1**: [Study Guide](docs/day1_study_guide.md) - Comprehensive exam domain overview
- **Day 7**: [Cheat Sheet](docs/day7_cheat_sheet.md) - Quick reference for exam day

## 🏗️ Architecture Overview

This project demonstrates production-ready patterns for Claude agent implementation:

- **State Management**: Proper conversation state tracking
- **Tool Orchestration**: Registry pattern for extensible tool systems
- **Error Handling**: Robust exception management and retry logic
- **Type Safety**: Full type hints and validation with Pydantic
- **Environment Management**: Secure configuration with dotenv

## 📖 Daily Breakdown

| Day | Focus Area | Deliverable |
|-----|------------|-------------|
| 1 | Study Guide & Scenarios | Exam domain documentation |
| 2 | Agentic Lifecycle | `stop_reason` implementation |
| 3 | Minimal Agent | Production agent skeleton |
| 4 | Anti-patterns | Code examples (bad vs good) |
| 5-6 | Practice Test | 10 exam-style questions |
| 7 | Cheat Sheet | Quick reference guide |

## 🎓 Certification Focus

This material specifically targets:
- **Domain 1.1**: Agentic Loops & Core API
- **Task Statements**: Tool use, message structure, state management
- **Exam Weight**: ~20% of Foundations certification

## 📝 License

Educational material for Claude Certified Architect exam preparation.
```