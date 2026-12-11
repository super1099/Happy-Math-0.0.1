"""Happy Math - a math quiz game made with pygame.

Run it with:  python3 "Happy Math beta-0.0.1.py"
"""

import pygame
import math  # this is OUR math.py file, sitting next to this one

# ---------- Settings ----------

WIDTH, HEIGHT = 800, 600
FPS = 60
NUMBER_OF_QUESTIONS = 10
FEEDBACK_TIME = 1200  # how long "Correct!" stays on screen (milliseconds)

# Colors (red, green, blue)
BACKGROUND = (255, 244, 214)
DARK = (50, 50, 80)
WHITE = (255, 255, 255)
BLUE = (80, 140, 255)
BLUE_HOVER = (110, 165, 255)
GREEN = (60, 190, 100)
RED = (230, 80, 80)
ORANGE = (255, 150, 40)
GRAY = (200, 200, 200)


# ---------- Button ----------

class Button:
    def __init__(self, text, center, value, width=260, height=60, color=BLUE):
        self.text = text
        self.value = value
        self.color = color
        self.rect = pygame.Rect(0, 0, width, height)
        self.rect.center = center

    def draw(self, screen, font):
        mouse = pygame.mouse.get_pos()
        color = self.color
        if self.rect.collidepoint(mouse):
            color = tuple(min(255, c + 30) for c in self.color)
        pygame.draw.rect(screen, color, self.rect, border_radius=16)
        pygame.draw.rect(screen, DARK, self.rect, width=3, border_radius=16)
        label = font.render(self.text, True, WHITE)
        screen.blit(label, label.get_rect(center=self.rect.center))

    def is_clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and self.rect.collidepoint(event.pos))


# ---------- The game ----------

class HappyMath:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Happy Math")
        self.clock = pygame.time.Clock()

        self.big_font = pygame.font.Font(None, 96)
        self.font = pygame.font.Font(None, 48)
        self.small_font = pygame.font.Font(None, 34)

        self.name = ""
        self.typed = ""          # what the player is typing right now
        self.state = "name"      # which screen we are on
        self.running = True

        cx = WIDTH // 2
        self.difficulty_buttons = [
            Button("Easy", (cx, 250), "easy", color=GREEN),
            Button("Medium", (cx, 330), "medium", color=ORANGE),
            Button("Hard", (cx, 410), "hard", color=RED),
        ]
        self.operation_buttons = [
            Button("+  Add", (cx - 150, 240), "+"),
            Button("-  Subtract", (cx + 150, 240), "-"),
            Button("x  Multiply", (cx - 150, 320), "x"),
            Button("÷  Divide", (cx + 150, 320), "÷"),
            Button("Mix it up!", (cx, 410), "mix", color=ORANGE),
        ]
        self.play_again_button = Button("Play again", (cx - 150, 500), "again", color=GREEN)
        self.quit_button = Button("Quit", (cx + 150, 500), "quit", color=RED)

    # ----- Starting a round -----

    def start_round(self):
        self.question_number = 0
        self.score = 0
        self.streak = 0
        self.best_streak = 0
        self.next_question()

    def next_question(self):
        self.question_number = math.add(self.question_number, 1)
        if self.question_number > NUMBER_OF_QUESTIONS:
            self.state = "results"
            return

        if self.operation == "mix":
            self.question, self.answer = math.make_random_problem(self.difficulty)
        else:
            self.question, self.answer = math.make_problem(self.operation, self.difficulty)

        self.typed = ""
        self.state = "question"

    def submit_answer(self):
        if self.typed in ("", "-"):
            return
        guess = int(self.typed)
        self.was_correct = math.check_answer(guess, self.answer)

        if self.was_correct:
            self.score = math.add(self.score, 1)
            self.streak = math.add(self.streak, 1)
            self.best_streak = max(self.best_streak, self.streak)
        else:
            self.streak = 0

        self.feedback_started = pygame.time.get_ticks()
        self.state = "feedback"

    # ----- Handling input -----

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return

        if self.state == "name":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    self.name = self.typed.strip() or "Friend"
                    self.typed = ""
                    self.state = "difficulty"
                elif event.key == pygame.K_BACKSPACE:
                    self.typed = self.typed[:-1]
                elif event.unicode.isprintable() and len(self.typed) < 15:
                    self.typed += event.unicode

        elif self.state == "difficulty":
            for button in self.difficulty_buttons:
                if button.is_clicked(event):
                    self.difficulty = button.value
                    self.state = "operation"

        elif self.state == "operation":
            for button in self.operation_buttons:
                if button.is_clicked(event):
                    self.operation = button.value
                    self.start_round()

        elif self.state == "question":
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.submit_answer()
                elif event.key == pygame.K_BACKSPACE:
                    self.typed = self.typed[:-1]
                elif event.unicode.isdigit() and len(self.typed) < 5:
                    self.typed += event.unicode

        elif self.state == "results":
            if self.play_again_button.is_clicked(event):
                self.state = "difficulty"
            elif self.quit_button.is_clicked(event):
                self.running = False

    def update(self):
        # After showing "Correct!" or "Not quite", move to the next question
        if self.state == "feedback":
            if pygame.time.get_ticks() - self.feedback_started > FEEDBACK_TIME:
                self.next_question()

    # ----- Drawing -----

    def draw_text(self, text, font, color, center):
        image = font.render(text, True, color)
        self.screen.blit(image, image.get_rect(center=center))

    def draw_input_box(self, center, width=300):
        box = pygame.Rect(0, 0, width, 70)
        box.center = center
        pygame.draw.rect(self.screen, WHITE, box, border_radius=12)
        pygame.draw.rect(self.screen, DARK, box, width=3, border_radius=12)
        cursor = "|" if pygame.time.get_ticks() // 500 % 2 == 0 else ""
        self.draw_text(self.typed + cursor, self.font, DARK, box.center)

    def draw_header(self):
        """Score bar at the top during a round."""
        pygame.draw.rect(self.screen, BLUE, (0, 0, WIDTH, 60))
        self.draw_text(f"Question {min(self.question_number, NUMBER_OF_QUESTIONS)} / {NUMBER_OF_QUESTIONS}",
                       self.small_font, WHITE, (140, 30))
        self.draw_text(f"Score: {self.score}", self.small_font, WHITE, (WIDTH - 120, 30))
        if self.streak >= 2:
            self.draw_text(f"Streak: {self.streak}!", self.small_font, (255, 230, 90), (WIDTH // 2, 30))

        # Progress bar
        done = (self.question_number - 1) / NUMBER_OF_QUESTIONS
        pygame.draw.rect(self.screen, GRAY, (0, 60, WIDTH, 10))
        pygame.draw.rect(self.screen, GREEN, (0, 60, int(WIDTH * done), 10))

    def draw(self):
        self.screen.fill(BACKGROUND)
        cx = WIDTH // 2

        if self.state == "name":
            self.draw_text("HAPPY MATH", self.big_font, BLUE, (cx, 150))
            self.draw_text(":)", self.font, ORANGE, (cx, 220))
            self.draw_text("What's your name?", self.font, DARK, (cx, 320))
            self.draw_input_box((cx, 400), width=400)
            self.draw_text("Press Enter to start", self.small_font, DARK, (cx, 480))

        elif self.state == "difficulty":
            self.draw_text(f"Hi {self.name}!", self.font, DARK, (cx, 100))
            self.draw_text("Pick a difficulty", self.font, BLUE, (cx, 160))
            for button in self.difficulty_buttons:
                button.draw(self.screen, self.font)

        elif self.state == "operation":
            self.draw_text("What do you want to practice?", self.font, BLUE, (cx, 130))
            for button in self.operation_buttons:
                button.draw(self.screen, self.font)

        elif self.state in ("question", "feedback"):
            self.draw_header()
            self.draw_text(self.question, self.big_font, DARK, (cx, 220))

            if self.state == "question":
                self.draw_input_box((cx, 350))
                self.draw_text("Type your answer and press Enter", self.small_font, DARK, (cx, 440))
            elif self.was_correct:
                message = "Correct!"
                if self.streak >= 3:
                    message = f"Correct! {self.streak} in a row!"
                self.draw_text(message, self.big_font, GREEN, (cx, 360))
            else:
                self.draw_text("Not quite!", self.big_font, RED, (cx, 340))
                self.draw_text(f"The answer was {self.answer}", self.font, DARK, (cx, 420))

        elif self.state == "results":
            self.draw_text("Round over!", self.big_font, BLUE, (cx, 110))
            self.draw_text(f"You got {self.score} out of {NUMBER_OF_QUESTIONS}",
                           self.font, DARK, (cx, 210))
            self.draw_text(f"Best streak: {self.best_streak}", self.small_font, DARK, (cx, 260))

            if self.score == NUMBER_OF_QUESTIONS:
                message, color = "PERFECT SCORE! You're a math star!", ORANGE
            elif self.score >= NUMBER_OF_QUESTIONS * 0.7:
                message, color = "Great job!", GREEN
            elif self.score >= NUMBER_OF_QUESTIONS * 0.4:
                message, color = "Nice try! Keep practicing!", BLUE
            else:
                message, color = "Keep going, you'll get better every time!", BLUE
            self.draw_text(message, self.font, color, (cx, 350))

            self.play_again_button.draw(self.screen, self.font)
            self.quit_button.draw(self.screen, self.font)

        pygame.display.flip()

    # ----- Main loop -----

    def run(self):
        while self.running:
            for event in pygame.event.get():
                self.handle_event(event)
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()


if __name__ == "__main__":
    HappyMath().run()
