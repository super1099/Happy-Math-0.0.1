"""Math functions for the Happy Math game.

Note: because this file is named math.py, it takes the place of Python's
built-in math module. Python's `random` module needs the built-in math
module, so we make our own random numbers with os.urandom instead.
"""

import os


# ---------- Basic math ----------

def add(a, b):
    return a + b


def subtract(a, b):
    return a - b


def multiply(a, b):
    return a * b


def divide(a, b):
    return a // b


# ---------- Random helpers ----------

def random_number(low, high):
    """Return a random whole number from low to high (both included)."""
    span = high - low + 1
    return low + int.from_bytes(os.urandom(4), "big") % span


def random_choice(items):
    """Return a random item from a list."""
    return items[random_number(0, len(items) - 1)]


# ---------- Making problems ----------

# The biggest number used for each difficulty level
DIFFICULTY_MAX = {
    "easy": 10,
    "medium": 20,
    "hard": 50,
}

OPERATIONS = ["+", "-", "x", "÷"]


def make_problem(operation, difficulty):
    """Make one math problem.

    Returns (question_text, correct_answer).
    """
    biggest = DIFFICULTY_MAX[difficulty]

    if operation == "+":
        a = random_number(0, biggest)
        b = random_number(0, biggest)
        answer = add(a, b)

    elif operation == "-":
        a = random_number(0, biggest)
        b = random_number(0, a)  # b is never bigger than a, so no negatives
        answer = subtract(a, b)

    elif operation == "x":
        small = max(5, biggest // 2)  # keep times tables friendly
        a = random_number(0, small)
        b = random_number(0, small)
        answer = multiply(a, b)

    elif operation == "÷":
        # Build division from a multiplication so the answer is always whole
        small = max(5, biggest // 2)
        b = random_number(1, small)
        answer = random_number(0, small)
        a = multiply(answer, b)
        answer = divide(a, b)

    else:
        raise ValueError("Unknown operation: " + operation)

    question = f"{a} {operation} {b} = ?"
    return question, answer


def make_random_problem(difficulty):
    """Make a problem with a random operation."""
    return make_problem(random_choice(OPERATIONS), difficulty)


def check_answer(user_answer, correct_answer):
    """Return True if the user's answer is right."""
    return user_answer == correct_answer
