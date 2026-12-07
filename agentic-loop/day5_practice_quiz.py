"""
Day 5-6: Practice Test & Review Engine

Interactive CLI quiz system for Claude Certified Architect Foundations exam preparation.
Focuses on Domain 1.1: Agentic Loops & Core API.

Features:
- 10 exam-style questions
- Interactive answer selection
- Immediate feedback with explanations
- Score tracking and review
- Reference to task statements for learning

Usage:
    python src/day5_practice_quiz.py
"""

import json
import os
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from enum import Enum

# CRITICAL: Load environment variables FIRST
from dotenv import load_dotenv

load_dotenv()

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.prompt import Prompt
    from rich.table import Table
    from rich.markdown import Markdown

    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False
    print("⚠️  Note: Install 'rich' for enhanced display: pip install rich")

# ============================================================================
# CONFIGURATION
# ============================================================================

QUESTIONS_FILE = "data/practice_questions.json"


# ============================================================================
# DATA MODELS
# ============================================================================

@dataclass
class Question:
    """Represents a single exam question."""
    id: int
    question: str
    options: List[str]
    correct: str
    explanation: str
    task_statement: str
    difficulty: str
    user_answer: Optional[str] = None

    @property
    def is_correct(self) -> Optional[bool]:
        """Check if user answer is correct."""
        if self.user_answer is None:
            return None
        return self.user_answer.upper() == self.correct.upper()


@dataclass
class QuizSession:
    """Manages quiz session state."""
    questions: List[Question] = field(default_factory=list)
    current_index: int = 0
    score: int = 0
    completed: bool = False

    @property
    def current_question(self) -> Optional[Question]:
        """Get current question."""
        if self.current_index < len(self.questions):
            return self.questions[self.current_index]
        return None

    @property
    def total_questions(self) -> int:
        """Get total number of questions."""
        return len(self.questions)

    @property
    def answered_count(self) -> int:
        """Get number of answered questions."""
        return sum(1 for q in self.questions if q.user_answer is not None)

    @property
    def percentage(self) -> float:
        """Get score percentage."""
        if self.total_questions == 0:
            return 0.0
        return (self.score / self.total_questions) * 100

    def get_incorrect_questions(self) -> List[Question]:
        """Get list of incorrectly answered questions."""
        return [q for q in self.questions if q.user_answer and not q.is_correct]


# ============================================================================
# QUIZ ENGINE
# ============================================================================

class QuizEngine:
    """Main quiz engine with rich display support."""

    def __init__(self, questions_file: str = QUESTIONS_FILE):
        """Initialize quiz engine."""
        self.questions_file = questions_file
        self.console = Console() if RICH_AVAILABLE else None
        self.session: Optional[QuizSession] = None

    def load_questions(self) -> QuizSession:
        """Load questions from JSON file."""
        # Check if file exists
        if not os.path.exists(self.questions_file):
            # Try alternative path
            alt_path = os.path.join(os.path.dirname(__file__), "..", self.questions_file)
            if os.path.exists(alt_path):
                self.questions_file = alt_path
            else:
                raise FileNotFoundError(f"Questions file not found: {self.questions_file}")

        with open(self.questions_file, 'r') as f:
            data = json.load(f)

        questions = [
            Question(
                id=q['id'],
                question=q['question'],
                options=q['options'],
                correct=q['correct'],
                explanation=q['explanation'],
                task_statement=q['task_statement'],
                difficulty=q['difficulty']
            )
            for q in data['questions']
        ]

        return QuizSession(questions=questions)

    def print(self, text: str, style: str = ""):
        """Print with rich formatting if available."""
        if self.console:
            self.console.print(text, style=style)
        else:
            print(text)

    def print_header(self):
        """Print quiz header."""
        if self.console:
            self.console.print(Panel.fit(
                "[bold cyan]Claude Certified Architect Foundations[/bold cyan]\n"
                "[yellow]Domain 1.1: Agentic Loops & Core API[/yellow]\n"
                "[dim]Practice Test - 10 Questions[/dim]",
                border_style="cyan"
            ))
        else:
            print("\n" + "=" * 80)
            print("CLAUDE CERTIFIED ARCHITECT FOUNDATIONS")
            print("Domain 1.1: Agentic Loops & Core API")
            print("Practice Test - 10 Questions")
            print("=" * 80 + "\n")

    def print_question(self, question: Question, question_num: int, total: int):
        """Print a question with options."""
        difficulty_colors = {
            "easy": "green",
            "medium": "yellow",
            "hard": "red"
        }

        if self.console:
            # Question header
            self.console.print(f"\n[bold]Question {question_num} of {total}[/bold] "
                               f"[{difficulty_colors.get(question.difficulty, 'white')}]"
                               f"({question.difficulty})[/{difficulty_colors.get(question.difficulty, 'white')}]")

            # Question text
            self.console.print(Panel(question.question, border_style="blue"))

            # Options
            for option in question.options:
                self.console.print(f"  {option}")

        else:
            print(f"\n{'─' * 80}")
            print(f"Question {question_num} of {total} ({question.difficulty})")
            print(f"{'─' * 80}")
            print(f"\n{question.question}\n")
            for option in question.options:
                print(f"  {option}")

    def get_answer(self) -> str:
        """Get user's answer."""
        while True:
            if self.console:
                answer = Prompt.ask("\n[bold cyan]Your answer[/bold cyan]",
                                    choices=["A", "B", "C", "D", "a", "b", "c", "d"])
            else:
                answer = input("\nYour answer (A/B/C/D): ").strip()

            if answer.upper() in ['A', 'B', 'C', 'D']:
                return answer.upper()
            print("Invalid input. Please enter A, B, C, or D.")

    def print_feedback(self, question: Question):
        """Print feedback for answered question."""
        is_correct = question.is_correct

        if self.console:
            if is_correct:
                self.console.print("\n[bold green]✓ Correct![/bold green]")
            else:
                self.console.print(f"\n[bold red]✗ Incorrect[/bold red]")
                self.console.print(f"[yellow]The correct answer is: {question.correct}[/yellow]")

            # Explanation
            self.console.print(Panel(
                question.explanation,
                title="[bold]Explanation[/bold]",
                border_style="green" if is_correct else "red"
            ))

            # Task statement reference
            self.console.print(f"\n[dim]📚 Task Statement: {question.task_statement}[/dim]")

        else:
            print("\n" + "=" * 80)
            if is_correct:
                print("✓ Correct!")
            else:
                print(f"✗ Incorrect - The correct answer is: {question.correct}")

            print("\nExplanation:")
            print(question.explanation)
            print(f"\n📚 Task Statement: {question.task_statement}")
            print("=" * 80)

    def print_score_summary(self, session: QuizSession):
        """Print final score summary."""
        percentage = session.percentage

        # Determine pass/fail (70% passing)
        passed = percentage >= 70

        if self.console:
            # Score panel
            score_text = f"[bold]Score: {session.score}/{session.total_questions}[/bold]\n"
            score_text += f"[bold]Percentage: {percentage:.1f}%[/bold]\n\n"

            if passed:
                score_text += "[bold green]✓ PASS[/bold green] (70% required)"
            else:
                score_text += "[bold red]✗ FAIL[/bold red] (70% required)"

            self.console.print(Panel(
                score_text,
                title="[bold]Final Results[/bold]",
                border_style="green" if passed else "red"
            ))

            # Breakdown by difficulty
            table = Table(title="Performance by Difficulty")
            table.add_column("Difficulty", style="cyan")
            table.add_column("Correct", style="green")
            table.add_column("Total", style="yellow")
            table.add_column("Percentage", style="magenta")

            for difficulty in ["easy", "medium", "hard"]:
                questions = [q for q in session.questions if q.difficulty == difficulty]
                if questions:
                    correct = sum(1 for q in questions if q.is_correct)
                    total = len(questions)
                    pct = (correct / total * 100) if total > 0 else 0
                    table.add_row(
                        difficulty.capitalize(),
                        str(correct),
                        str(total),
                        f"{pct:.1f}%"
                    )

            self.console.print(table)

        else:
            print("\n" + "=" * 80)
            print("FINAL RESULTS")
            print("=" * 80)
            print(f"Score: {session.score}/{session.total_questions}")
            print(f"Percentage: {percentage:.1f}%")
            print()
            if passed:
                print("✓ PASS (70% required)")
            else:
                print("✗ FAIL (70% required)")
            print("=" * 80)

    def print_review(self, session: QuizSession):
        """Print review of incorrect answers."""
        incorrect = session.get_incorrect_questions()

        if not incorrect:
            self.print("\n[bold green]Perfect score! No review needed.[/bold green]")
            return

        if self.console:
            self.console.print(Panel(
                f"[bold]Review {len(incorrect)} Incorrect Answer(s)[/bold]",
                border_style="yellow"
            ))
        else:
            print("\n" + "=" * 80)
            print(f"REVIEW: {len(incorrect)} Incorrect Answer(s)")
            print("=" * 80)

        for i, question in enumerate(incorrect, 1):
            if self.console:
                self.console.print(f"\n[bold yellow]Review {i}:[/bold yellow] Question {question.id}")
                self.console.print(Panel(question.question, border_style="yellow"))
                self.console.print(f"[red]Your answer: {question.user_answer}[/red]")
                self.console.print(f"[green]Correct answer: {question.correct}[/green]")
                self.console.print(f"\n{question.explanation}")
                self.console.print(f"\n[dim]Task Statement: {question.task_statement}[/dim]")
            else:
                print(f"\n{'─' * 80}")
                print(f"Review {i}: Question {question.id}")
                print(f"{'─' * 80}")
                print(question.question)
                print(f"\nYour answer: {question.user_answer}")
                print(f"Correct answer: {question.correct}")
                print(f"\nExplanation: {question.explanation}")
                print(f"Task Statement: {question.task_statement}")

    def run(self):
        """Run the quiz."""
        # Load questions
        try:
            self.session = self.load_questions()
        except FileNotFoundError as e:
            print(f"Error: {e}")
            return

        # Print header
        self.print_header()

        # Main quiz loop
        for i, question in enumerate(self.session.questions, 1):
            # Print question
            self.print_question(question, i, self.session.total_questions)

            # Get answer
            answer = self.get_answer()
            question.user_answer = answer

            # Check if correct
            if question.is_correct:
                self.session.score += 1

            # Print feedback
            self.print_feedback(question)

            # Pause between questions
            if i < self.session.total_questions:
                if self.console:
                    Prompt.ask("\n[dim]Press Enter to continue[/dim]")
                else:
                    input("\nPress Enter to continue...")

        # Print summary
        self.print_score_summary(self.session)

        # Offer review
        if self.console:
            review = Prompt.ask("\n[bold]Would you like to review incorrect answers?[/bold]",
                                choices=["y", "n"], default="y")
        else:
            review = input("\nWould you like to review incorrect answers? (y/n): ").strip().lower()

        if review == "y":
            self.print_review(self.session)

        # Final message
        self.print("\n[bold cyan]Quiz complete! Good luck on your exam![/bold cyan]")


# ============================================================================
# SIMPLE FALLBACK FOR NO RICH
# ============================================================================

class SimpleQuizEngine:
    """Simplified quiz engine without rich formatting."""

    def __init__(self, questions_file: str = QUESTIONS_FILE):
        self.engine = QuizEngine(questions_file)

    def run(self):
        self.engine.run()


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Run the practice quiz."""
    print("\n" + "=" * 80)
    print("DAY 5-6: PRACTICE TEST")
    print("=" * 80)

    engine = QuizEngine()
    engine.run()


if __name__ == "__main__":
    main()