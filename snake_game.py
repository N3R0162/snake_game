#!/usr/bin/env python3
"""
Snake Game - Full Featured Python Implementation
Created with pygame for enhanced graphics and UI
"""

import pygame
import random
import sys
import json
import os
from enum import Enum
from typing import List, Tuple, Optional

# Initialize Pygame
pygame.init()

# Game Constants
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
GRID_SIZE = 20
GRID_WIDTH = WINDOW_WIDTH // GRID_SIZE
GRID_HEIGHT = WINDOW_HEIGHT // GRID_SIZE

# Colors (RGB)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
GRAY = (128, 128, 128)
DARK_GREEN = (0, 128, 0)
LIGHT_GREEN = (144, 238, 144)

# Game Settings
FPS = 10
INITIAL_SPEED = 5

class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

class GameState(Enum):
    MENU = 1
    PLAYING = 2
    PAUSED = 3
    GAME_OVER = 4
    HIGH_SCORES = 5
    SETTINGS = 6

class Food:
    def __init__(self):
        self.position = (0, 0)
        self.color = RED
        self.spawn()
    
    def spawn(self):
        """Spawn food at random position"""
        self.position = (
            random.randint(0, GRID_WIDTH - 1),
            random.randint(0, GRID_HEIGHT - 1)
        )
    
    def draw(self, surface):
        """Draw food on the surface"""
        rect = pygame.Rect(
            self.position[0] * GRID_SIZE,
            self.position[1] * GRID_SIZE,
            GRID_SIZE,
            GRID_SIZE
        )
        pygame.draw.rect(surface, self.color, rect)
        pygame.draw.rect(surface, WHITE, rect, 2)

class Snake:
    def __init__(self):
        self.reset()
    
    def reset(self):
        """Reset snake to initial state"""
        self.body = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = Direction.RIGHT
        self.grow_pending = 0
        
    def move(self):
        """Move snake in current direction"""
        head_x, head_y = self.body[0]
        dx, dy = self.direction.value
        new_head = (head_x + dx, head_y + dy)
        
        self.body.insert(0, new_head)
        
        if self.grow_pending > 0:
            self.grow_pending -= 1
        else:
            self.body.pop()
    
    def grow(self, amount=1):
        """Make snake grow"""
        self.grow_pending += amount
    
    def check_collision(self) -> bool:
        """Check if snake collided with walls or itself"""
        head_x, head_y = self.body[0]
        
        # Wall collision
        if (head_x < 0 or head_x >= GRID_WIDTH or 
            head_y < 0 or head_y >= GRID_HEIGHT):
            return True
        
        # Self collision
        if self.body[0] in self.body[1:]:
            return True
        
        return False
    
    def change_direction(self, new_direction: Direction):
        """Change snake direction (prevent reverse)"""
        current_dx, current_dy = self.direction.value
        new_dx, new_dy = new_direction.value
        
        # Prevent moving in opposite direction
        if (current_dx, current_dy) != (-new_dx, -new_dy):
            self.direction = new_direction
    
    def draw(self, surface):
        """Draw snake on the surface"""
        for i, segment in enumerate(self.body):
            rect = pygame.Rect(
                segment[0] * GRID_SIZE,
                segment[1] * GRID_SIZE,
                GRID_SIZE,
                GRID_SIZE
            )
            
            # Head is brighter
            color = LIGHT_GREEN if i == 0 else DARK_GREEN
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, WHITE, rect, 1)

class HighScores:
    def __init__(self, filename="high_scores.json"):
        self.filename = filename
        self.scores = self.load_scores()
    
    def load_scores(self) -> List[int]:
        """Load high scores from file"""
        try:
            if os.path.exists(self.filename):
                with open(self.filename, 'r') as f:
                    return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            pass
        return [0] * 10  # Default 10 empty scores
    
    def save_scores(self):
        """Save high scores to file"""
        try:
            with open(self.filename, 'w') as f:
                json.dump(self.scores, f)
        except Exception as e:
            print(f"Error saving scores: {e}")
    
    def add_score(self, score: int) -> int:
        """Add new score and return position (0-based, -1 if not high score)"""
        self.scores.append(score)
        self.scores.sort(reverse=True)
        self.scores = self.scores[:10]  # Keep only top 10
        
        try:
            position = self.scores.index(score)
            self.save_scores()
            return position
        except ValueError:
            return -1
    
    def get_high_score(self) -> int:
        """Get the highest score"""
        return max(self.scores) if self.scores else 0

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Python Snake Game")
        self.clock = pygame.time.Clock()
        
        # Game objects
        self.snake = Snake()
        self.food = Food()
        self.high_scores = HighScores()
        
        # Game state
        self.state = GameState.MENU
        self.score = 0
        self.speed = INITIAL_SPEED
        
        # Fonts
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 24)
        
        # Menu selection
        self.menu_selection = 0
        self.menu_options = ["Play", "High Scores", "Settings", "Quit"]
    
    def handle_events(self):
        """Handle all pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.PLAYING:
                    self.handle_playing_keys(event.key)
                elif self.state == GameState.MENU:
                    self.handle_menu_keys(event.key)
                elif self.state == GameState.PAUSED:
                    self.handle_paused_keys(event.key)
                elif self.state == GameState.GAME_OVER:
                    self.handle_game_over_keys(event.key)
                elif self.state == GameState.HIGH_SCORES:
                    self.handle_high_scores_keys(event.key)
        
        return True
    
    def handle_playing_keys(self, key):
        """Handle keys during gameplay"""
        direction_map = {
            pygame.K_UP: Direction.UP,
            pygame.K_w: Direction.UP,
            pygame.K_DOWN: Direction.DOWN,
            pygame.K_s: Direction.DOWN,
            pygame.K_LEFT: Direction.LEFT,
            pygame.K_a: Direction.LEFT,
            pygame.K_RIGHT: Direction.RIGHT,
            pygame.K_d: Direction.RIGHT,
        }
        
        if key in direction_map:
            self.snake.change_direction(direction_map[key])
        elif key == pygame.K_SPACE or key == pygame.K_p:
            self.state = GameState.PAUSED
        elif key == pygame.K_ESCAPE:
            self.state = GameState.MENU
    
    def handle_menu_keys(self, key):
        """Handle menu navigation"""
        if key == pygame.K_UP:
            self.menu_selection = (self.menu_selection - 1) % len(self.menu_options)
        elif key == pygame.K_DOWN:
            self.menu_selection = (self.menu_selection + 1) % len(self.menu_options)
        elif key == pygame.K_RETURN or key == pygame.K_SPACE:
            self.select_menu_option()
    
    def handle_paused_keys(self, key):
        """Handle keys when paused"""
        if key == pygame.K_SPACE or key == pygame.K_p:
            self.state = GameState.PLAYING
        elif key == pygame.K_ESCAPE:
            self.state = GameState.MENU
    
    def handle_game_over_keys(self, key):
        """Handle keys on game over screen"""
        if key == pygame.K_SPACE or key == pygame.K_RETURN:
            self.new_game()
        elif key == pygame.K_ESCAPE:
            self.state = GameState.MENU
    
    def handle_high_scores_keys(self, key):
        """Handle keys on high scores screen"""
        if key == pygame.K_ESCAPE or key == pygame.K_RETURN:
            self.state = GameState.MENU
    
    def select_menu_option(self):
        """Execute selected menu option"""
        option = self.menu_options[self.menu_selection]
        if option == "Play":
            self.new_game()
        elif option == "High Scores":
            self.state = GameState.HIGH_SCORES
        elif option == "Settings":
            self.state = GameState.SETTINGS
        elif option == "Quit":
            pygame.quit()
            sys.exit()
    
    def new_game(self):
        """Start a new game"""
        self.snake.reset()
        self.food.spawn()
        self.score = 0
        self.speed = INITIAL_SPEED
        self.state = GameState.PLAYING
        
        # Make sure food doesn't spawn on snake
        while self.food.position in self.snake.body:
            self.food.spawn()
    
    def update_game(self):
        """Update game logic"""
        if self.state != GameState.PLAYING:
            return
        
        # Move snake
        self.snake.move()
        
        # Check collision
        if self.snake.check_collision():
            self.game_over()
            return
        
        # Check food collision
        if self.snake.body[0] == self.food.position:
            self.score += 10
            self.snake.grow(1)
            self.food.spawn()
            
            # Make sure food doesn't spawn on snake
            while self.food.position in self.snake.body:
                self.food.spawn()
            
            # Increase speed slightly
            self.speed = min(15, self.speed + 0.2)
    
    def game_over(self):
        """Handle game over"""
        self.state = GameState.GAME_OVER
        position = self.high_scores.add_score(self.score)
        
        if position >= 0:
            print(f"New high score! Position: {position + 1}")
    
    def draw_text(self, text: str, font, color, x: int, y: int, center=False):
        """Draw text on screen"""
        text_surface = font.render(text, True, color)
        if center:
            text_rect = text_surface.get_rect(center=(x, y))
            self.screen.blit(text_surface, text_rect)
        else:
            self.screen.blit(text_surface, (x, y))
    
    def draw_menu(self):
        """Draw main menu"""
        self.screen.fill(BLACK)
        
        # Title
        self.draw_text("PYTHON SNAKE", self.font_large, GREEN, 
                      WINDOW_WIDTH // 2, 150, center=True)
        
        # Menu options
        for i, option in enumerate(self.menu_options):
            color = YELLOW if i == self.menu_selection else WHITE
            y_pos = 250 + i * 50
            self.draw_text(option, self.font_medium, color,
                          WINDOW_WIDTH // 2, y_pos, center=True)
        
        # Instructions
        self.draw_text("Use ↑↓ to navigate, ENTER to select", self.font_small, GRAY,
                      WINDOW_WIDTH // 2, 500, center=True)
    
    def draw_game(self):
        """Draw game screen"""
        self.screen.fill(BLACK)
        
        # Draw grid (optional)
        # for x in range(0, WINDOW_WIDTH, GRID_SIZE):
        #     pygame.draw.line(self.screen, GRAY, (x, 0), (x, WINDOW_HEIGHT))
        # for y in range(0, WINDOW_HEIGHT, GRID_SIZE):
        #     pygame.draw.line(self.screen, GRAY, (0, y), (WINDOW_WIDTH, y))
        
        # Draw game objects
        self.snake.draw(self.screen)
        self.food.draw(self.screen)
        
        # Draw UI
        self.draw_text(f"Score: {self.score}", self.font_medium, WHITE, 10, 10)
        self.draw_text(f"High: {self.high_scores.get_high_score()}", 
                      self.font_medium, WHITE, 10, 50)
        self.draw_text("Press P to pause, ESC for menu", self.font_small, GRAY,
                      WINDOW_WIDTH - 250, 10)
    
    def draw_paused(self):
        """Draw paused screen"""
        self.draw_game()  # Draw game in background
        
        # Semi-transparent overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Paused text
        self.draw_text("PAUSED", self.font_large, YELLOW,
                      WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2, center=True)
        self.draw_text("Press P to continue, ESC for menu", self.font_small, WHITE,
                      WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 50, center=True)
    
    def draw_game_over(self):
        """Draw game over screen"""
        self.screen.fill(BLACK)
        
        # Game over text
        self.draw_text("GAME OVER", self.font_large, RED,
                      WINDOW_WIDTH // 2, 200, center=True)
        
        # Score
        self.draw_text(f"Final Score: {self.score}", self.font_medium, WHITE,
                      WINDOW_WIDTH // 2, 280, center=True)
        
        # High score check
        if self.score == self.high_scores.get_high_score():
            self.draw_text("NEW HIGH SCORE!", self.font_medium, YELLOW,
                          WINDOW_WIDTH // 2, 320, center=True)
        
        # Instructions
        self.draw_text("Press SPACE to play again", self.font_small, GRAY,
                      WINDOW_WIDTH // 2, 400, center=True)
        self.draw_text("Press ESC for menu", self.font_small, GRAY,
                      WINDOW_WIDTH // 2, 430, center=True)
    
    def draw_high_scores(self):
        """Draw high scores screen"""
        self.screen.fill(BLACK)
        
        # Title
        self.draw_text("HIGH SCORES", self.font_large, YELLOW,
                      WINDOW_WIDTH // 2, 100, center=True)
        
        # Scores
        for i, score in enumerate(self.high_scores.scores[:10]):
            if score > 0:
                y_pos = 180 + i * 30
                self.draw_text(f"{i+1:2d}. {score:5d}", self.font_medium, WHITE,
                              WINDOW_WIDTH // 2, y_pos, center=True)
        
        # Instructions
        self.draw_text("Press ESC to return", self.font_small, GRAY,
                      WINDOW_WIDTH // 2, 520, center=True)
    
    def draw(self):
        """Draw current screen based on game state"""
        if self.state == GameState.MENU:
            self.draw_menu()
        elif self.state == GameState.PLAYING:
            self.draw_game()
        elif self.state == GameState.PAUSED:
            self.draw_paused()
        elif self.state == GameState.GAME_OVER:
            self.draw_game_over()
        elif self.state == GameState.HIGH_SCORES:
            self.draw_high_scores()
        
        pygame.display.flip()
    
    def run(self):
        """Main game loop"""
        running = True
        
        while running:
            # Handle events
            running = self.handle_events()
            
            # Update game
            self.update_game()
            
            # Draw everything
            self.draw()
            
            # Control game speed
            self.clock.tick(FPS if self.state == GameState.PLAYING else 30)
        
        pygame.quit()
        sys.exit()

def main():
    """Main function"""
    try:
        game = Game()
        game.run()
    except Exception as e:
        print(f"Error running game: {e}")
        pygame.quit()
        sys.exit(1)

if __name__ == "__main__":
    main()