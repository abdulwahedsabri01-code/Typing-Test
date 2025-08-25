import pygame
import sys
import time
import random
import math

# Initialize pygame
pygame.init()

# Screen dimensions
WIDTH, HEIGHT = 1000, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Typing Speed Test")

# Colors
BACKGROUND = (25, 25, 40)
ACCENT = (70, 130, 180)
HIGHLIGHT = (100, 180, 255)
TEXT_COLOR = (220, 220, 220)
KEY_COLOR = (50, 50, 70)
KEY_PRESSED = (80, 150, 220)
CORRECT_COLOR = (80, 200, 120)
ERROR_COLOR = (220, 80, 80)

# Fonts
title_font = pygame.font.SysFont("Arial", 40, bold=True)
text_font = pygame.font.SysFont("Arial", 24)
key_font = pygame.font.SysFont("Arial", 18)
stats_font = pygame.font.SysFont("Arial", 28, bold=True)
result_font = pygame.font.SysFont("Arial", 32, bold=True)

# Sample texts for typing
text_samples = [
    "The quick brown fox jumps over the lazy dog. Programming is both an art and a science.",
    "Python is a high-level, interpreted programming language known for its clear syntax and readability.",
    "Typing speed is measured in words per minute, where a word is standardized to five characters.",
    "Practice makes perfect. The more you type, the faster and more accurate you will become.",
    "Coding requires precision and attention to detail. A single misplaced character can cause errors."
]

# Keyboard layout (QWERTY)
keyboard_layout = [
    ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "-", "="],
    ["q", "w", "e", "r", "t", "y", "u", "i", "o", "p", "[", "]"],
    ["a", "s", "d", "f", "g", "h", "j", "k", "l", ";", "'"],
    ["z", "x", "c", "v", "b", "n", "m", ",", ".", "/"]
]

# Key positions and sizes
key_width = 60
key_height = 60
key_spacing = 10
keyboard_start_x = (WIDTH - (len(keyboard_layout[0]) * (key_width + key_spacing))) // 2
keyboard_start_y = HEIGHT - 250

class TypingTest:
    def __init__(self):
        self.reset_test()
        
    def reset_test(self):
        self.sample_text = random.choice(text_samples)
        self.user_input = ""
        self.start_time = None
        self.end_time = None
        self.current_index = 0
        self.errors = 0
        self.active = True
        self.correct_chars = 0
        self.pressed_key = None
        self.key_press_time = 0
        
    def start(self):
        self.start_time = time.time()
        
    def finish(self):
        self.end_time = time.time()
        self.active = False
        
    def get_elapsed_time(self):
        if self.start_time is None:
            return 0
        if self.end_time is None:
            return time.time() - self.start_time
        return self.end_time - self.start_time
        
    def get_wpm(self):
        elapsed_minutes = self.get_elapsed_time() / 60
        # Standard word is 5 characters
        words_typed = self.correct_chars / 5
        return round(words_typed / elapsed_minutes) if elapsed_minutes > 0 else 0
        
    def get_accuracy(self):
        total_chars = len(self.user_input)
        if total_chars == 0:
            return 100
        return round((1 - self.errors / total_chars) * 100)
        
    def handle_input(self, event):
        if not self.active:
            return
            
        if self.start_time is None:
            self.start()
            
        if event.key == pygame.K_BACKSPACE:
            if len(self.user_input) > 0:
                if self.user_input[-1] != self.sample_text[len(self.user_input)-1]:
                    self.errors -= 1
                self.user_input = self.user_input[:-1]
                self.current_index = max(0, self.current_index - 1)
        elif event.key == pygame.K_RETURN:
            # For this test, we'll just finish when Enter is pressed
            self.finish()
        elif event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT, pygame.K_CAPSLOCK, pygame.K_TAB):
            # Ignore these keys
            pass
        else:
            char = event.unicode
            if char:
                self.user_input += char
                if len(self.user_input) <= len(self.sample_text):
                    if char == self.sample_text[self.current_index]:
                        self.correct_chars += 1
                    else:
                        self.errors += 1
                self.current_index += 1
                
                # Set the pressed key for visualization
                self.pressed_key = char.lower()
                self.key_press_time = time.time()
                
                # Check if we've reached the end of the sample text
                if len(self.user_input) >= len(self.sample_text):
                    self.finish()

# Create the typing test instance
typing_test = TypingTest()

# Function to draw the keyboard
def draw_keyboard():
    key_y = keyboard_start_y
    
    for row in keyboard_layout:
        key_x = keyboard_start_x
        for key in row:
            # Determine key color
            color = KEY_COLOR
            if typing_test.pressed_key and key == typing_test.pressed_key:
                # Calculate fade effect (key highlight lasts for 0.2 seconds)
                if time.time() - typing_test.key_press_time < 0.2:
                    color = KEY_PRESSED
                else:
                    typing_test.pressed_key = None
            
            # Draw key
            pygame.draw.rect(screen, color, (key_x, key_y, key_width, key_height), 0, 10)
            
            # Draw key label
            key_label = key_font.render(key, True, TEXT_COLOR)
            screen.blit(key_label, (key_x + key_width//2 - key_label.get_width()//2, 
                                   key_y + key_height//2 - key_label.get_height()//2))
            
            key_x += key_width + key_spacing
        key_y += key_height + key_spacing

# Function to draw the text area
def draw_text_area():
    # Draw the sample text
    y_offset = 150
    sample_surface = text_font.render(typing_test.sample_text, True, TEXT_COLOR)
    screen.blit(sample_surface, (WIDTH//2 - sample_surface.get_width()//2, y_offset))
    
    # Draw the user input with color coding
    user_text = ""
    for i, char in enumerate(typing_test.user_input):
        if i < len(typing_test.sample_text):
            if char == typing_test.sample_text[i]:
                user_text += char
            else:
                user_text += char
                
    # Draw correct/incorrect text
    x_pos = WIDTH//2 - sample_surface.get_width()//2
    for i, char in enumerate(typing_test.user_input):
        color = CORRECT_COLOR if i < len(typing_test.sample_text) and char == typing_test.sample_text[i] else ERROR_COLOR
        char_surface = text_font.render(char, True, color)
        screen.blit(char_surface, (x_pos, y_offset + 40))
        x_pos += char_surface.get_width()
    
    # Draw cursor
    if typing_test.active and time.time() % 1 < 0.5:
        cursor_x = WIDTH//2 - sample_surface.get_width()//2
        for i in range(len(typing_test.user_input)):
            char_surface = text_font.render(typing_test.user_input[i], True, TEXT_COLOR)
            cursor_x += char_surface.get_width()
        
        pygame.draw.rect(screen, HIGHLIGHT, (cursor_x, y_offset + 40, 2, 30))

# Function to draw stats
def draw_stats():
    # Draw WPM
    wpm_text = stats_font.render(f"WPM: {typing_test.get_wpm()}", True, HIGHLIGHT)
    screen.blit(wpm_text, (WIDTH//4 - wpm_text.get_width()//2, 50))
    
    # Draw accuracy
    accuracy_text = stats_font.render(f"Accuracy: {typing_test.get_accuracy()}%", True, HIGHLIGHT)
    screen.blit(accuracy_text, (WIDTH//2 - accuracy_text.get_width()//2, 50))
    
    # Draw time
    time_text = stats_font.render(f"Time: {int(typing_test.get_elapsed_time())}s", True, HIGHLIGHT)
    screen.blit(time_text, (3*WIDTH//4 - time_text.get_width()//2, 50))

# Function to draw results
def draw_results():
    result_bg = pygame.Rect(WIDTH//4, HEIGHT//4, WIDTH//2, HEIGHT//2)
    pygame.draw.rect(screen, (40, 40, 60), result_bg, 0, 15)
    pygame.draw.rect(screen, ACCENT, result_bg, 3, 15)
    
    # Draw title
    title = result_font.render("Test Results", True, HIGHLIGHT)
    screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//4 + 30))
    
    # Draw stats
    wpm_text = text_font.render(f"Words Per Minute: {typing_test.get_wpm()}", True, TEXT_COLOR)
    screen.blit(wpm_text, (WIDTH//2 - wpm_text.get_width()//2, HEIGHT//4 + 100))
    
    accuracy_text = text_font.render(f"Accuracy: {typing_test.get_accuracy()}%", True, TEXT_COLOR)
    screen.blit(accuracy_text, (WIDTH//2 - accuracy_text.get_width()//2, HEIGHT//4 + 140))
    
    time_text = text_font.render(f"Time: {round(typing_test.get_elapsed_time(), 1)} seconds", True, TEXT_COLOR)
    screen.blit(time_text, (WIDTH//2 - time_text.get_width()//2, HEIGHT//4 + 180))
    
    # Draw restart button
    restart_btn = pygame.Rect(WIDTH//2 - 100, HEIGHT//4 + 250, 200, 50)
    pygame.draw.rect(screen, ACCENT, restart_btn, 0, 10)
    restart_text = text_font.render("Try Again", True, TEXT_COLOR)
    screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//4 + 265))
    
    return restart_btn

# Main game loop
clock = pygame.time.Clock()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            typing_test.handle_input(event)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if not typing_test.active:
                # Check if restart button was clicked
                mouse_pos = pygame.mouse.get_pos()
                if restart_btn.collidepoint(mouse_pos):
                    typing_test.reset_test()
    
    # Clear the screen
    screen.fill(BACKGROUND)
    
    # Draw title
    title = title_font.render("Typing Speed Test", True, HIGHLIGHT)
    screen.blit(title, (WIDTH//2 - title.get_width()//2, 20))
    
    # Draw the text area
    draw_text_area()
    
    # Draw the keyboard
    draw_keyboard()
    
    # Draw stats
    draw_stats()
    
    # Draw results if test is finished
    if not typing_test.active:
        restart_btn = draw_results()
    
    # Update the display
    pygame.display.flip()
    
    # Cap the frame rate
    clock.tick(60)

pygame.quit()
sys.exit()