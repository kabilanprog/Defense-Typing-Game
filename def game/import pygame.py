import pygame
import random
import math
import sys
import time

# --- Constants ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Neon Color Palette
COLOR_BG = (15, 15, 26)         # Dark Blue/Black
COLOR_CYAN = (0, 243, 255)      # Neon Cyan
COLOR_PINK = (255, 0, 255)      # Neon Pink
COLOR_PURPLE = (188, 19, 254)   # Accent Purple
COLOR_WHITE = (255, 255, 255)
COLOR_GRID = (188, 19, 254)     # Dim Purple for grid

# Word List
WORD_LIST = [
    "CYBER", "NEON", "GLITCH", "MATRIX", "SYSTEM", "DATA", "NODE", "LINK",
    "PYTHON", "JAVA", "RUBY", "REACT", "KOTLIN", "DOCKER", "LINUX", "CLOUD",
    "QUANTUM", "ORBIT", "GALAXY", "ASTRO", "COMET", "NEBULA", "PULSAR",
    "SYNTH", "WAVE", "LASER", "OPTIC", "FIBER", "SERVER", "PROXY", "TOKEN",
    "CRYPTO", "CHAIN", "BLOCK", "HASH", "CIPHER", "LOGIC", "QUERY", "STACK",
    "KERNEL", "SHELL", "BASH", "ROOT", "ADMIN", "USER", "GUEST", "HOST",
    "VIRTUAL", "REALITY", "AUGMENT", "VISION", "SOUND", "NOISE", "SIGNAL",
    "WIRE", "LESS", "BLUE", "TOOTH", "WIFI", "RADIO", "FREQ", "HERTZ"
]

# --- Classes ---

class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2, 5)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = random.randint(20, 40)
        self.size = random.randint(2, 4)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.size = max(0, self.size - 0.1)

    def draw(self, surface):
        if self.life > 0:
            # Create a glowing effect by drawing a larger translucent circle
            s = pygame.Surface((int(self.size*4), int(self.size*4)), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, 100), (int(self.size*2), int(self.size*2)), int(self.size*2))
            surface.blit(s, (self.x - self.size*2, self.y - self.size*2))
            # Core
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), int(self.size))

class Laser:
    def __init__(self, start_pos, end_pos):
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.life = 10 

    def update(self):
        self.life -= 1

    def draw(self, surface):
        if self.life > 0:
            width = max(1, int(self.life / 2))
            # Outer glow
            pygame.draw.line(surface, COLOR_CYAN, self.start_pos, self.end_pos, width + 2)
            # Inner core
            pygame.draw.line(surface, COLOR_WHITE, self.start_pos, self.end_pos, 1)

class Enemy:
    def __init__(self, text, speed_mult=1.0):
        self.text = text
        self.font = pygame.font.SysFont("Courier New", 24, bold=True)
        self.width, self.height = self.font.size(self.text)
        self.x = random.randint(50, SCREEN_WIDTH - 150)
        self.y = -50
        self.speed = (random.uniform(0.3, 0.6) + 0.1) * speed_mult
        self.active_index = 0
        self.is_target = False

    def update(self):
        self.y += self.speed

    def draw(self, surface):
        typed_str = self.text[:self.active_index]
        untyped_str = self.text[self.active_index:]

        current_x = self.x
        
        # Draw Typed Part
        if typed_str:
            color = COLOR_PINK if self.is_target else (100, 100, 100)
            img = self.font.render(typed_str, True, color)
            surface.blit(img, (current_x, self.y))
            current_x += img.get_width()

        # Draw Untyped Part
        if untyped_str:
            if self.is_target:
                # Next char highlighted white
                first_char = untyped_str[0]
                rest = untyped_str[1:]
                
                img_char = self.font.render(first_char, True, COLOR_WHITE)
                surface.blit(img_char, (current_x, self.y))
                current_x += img_char.get_width()
                
                if rest:
                    img_rest = self.font.render(rest, True, COLOR_CYAN)
                    surface.blit(img_rest, (current_x, self.y))
            else:
                img = self.font.render(untyped_str, True, COLOR_CYAN)
                surface.blit(img, (current_x, self.y))
        
        # Target Indicator
        if self.is_target:
            pygame.draw.circle(surface, COLOR_PINK, (int(self.x + self.width/2), int(self.y + 10)), 25, 1)

    def check_letter(self, char):
        if self.active_index < len(self.text):
            if self.text[self.active_index].lower() == char:
                self.active_index += 1
                return True
        return False

    def is_destroyed(self):
        return self.active_index >= len(self.text)

    def get_next_char_pos(self):
        # Estimate position of next char
        typed_width = self.font.size(self.text[:self.active_index])[0]
        char_width = self.font.size(self.text[self.active_index:self.active_index+1])[0]
        return (self.x + typed_width + char_width/2, self.y + 10)

# --- Game Engine ---

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Defense Type: Neon Horizon")
        self.clock = pygame.time.Clock()
        
        # Fonts
        self.font_ui = pygame.font.SysFont("Courier New", 20)
        self.font_title = pygame.font.SysFont("Courier New", 60, bold=True)
        self.font_sub = pygame.font.SysFont("Courier New", 24)
        
        # Game State
        self.state = "MENU" # MENU, PLAY, GAMEOVER
        self.grid_offset = 0
        self.selected_difficulty = "middle"
        
        # Difficulty Config
        self.difficulties = {
            "beginner": {"mult": 0.6, "spawn": 120},
            "middle": {"mult": 1.2, "spawn": 90},
            "expert": {"mult": 2.0, "spawn": 50}
        }

    def reset_game(self):
        self.enemies = []
        self.particles = []
        self.lasers = []
        self.score = 0
        self.level = 1
        self.spawn_timer = 0
        
        # Apply difficulty
        diff = self.difficulties[self.selected_difficulty]
        self.difficulty_mult = diff["mult"]
        self.spawn_delay = diff["spawn"]
        
        self.target_enemy = None
        self.player_pos = (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 60)
        
        # Stats
        self.start_time = time.time()
        self.total_keystrokes = 0
        self.correct_keystrokes = 0

    def draw_grid(self):
        # Draw retro grid background
        self.grid_offset = (self.grid_offset + 1) % 40
        
        # Vertical lines
        for x in range(0, SCREEN_WIDTH, 40):
            pygame.draw.line(self.screen, (*COLOR_GRID, 50), (x, 0), (x, SCREEN_HEIGHT), 1)
            
        # Horizontal lines
        for y in range(0, SCREEN_HEIGHT, 40):
            draw_y = (y + self.grid_offset) % SCREEN_HEIGHT
            pygame.draw.line(self.screen, (*COLOR_GRID, 50), (0, draw_y), (SCREEN_WIDTH, draw_y), 1)

    def draw_menu(self):
        self.screen.fill(COLOR_BG)
        self.draw_grid()
        
        # Title
        title_surf = self.font_title.render("DEFENSE TYPE", True, COLOR_WHITE)
        sub_surf = self.font_sub.render("NEON HORIZON", True, COLOR_CYAN)
        
        rect_t = title_surf.get_rect(center=(SCREEN_WIDTH/2, 150))
        rect_s = sub_surf.get_rect(center=(SCREEN_WIDTH/2, 210))
        
        self.screen.blit(title_surf, rect_t)
        self.screen.blit(sub_surf, rect_s)
        
        # Difficulty Buttons
        y_base = 300
        options = ["beginner", "middle", "expert"]
        for i, opt in enumerate(options):
            color = COLOR_PINK if self.selected_difficulty == opt else (100, 100, 100)
            text = f"[ {opt.upper()} ]" if self.selected_difficulty == opt else opt.upper()
            
            opt_surf = self.font_sub.render(text, True, color)
            rect = opt_surf.get_rect(center=(SCREEN_WIDTH/2, y_base + i * 50))
            self.screen.blit(opt_surf, rect)
            
        start_msg = self.font_ui.render("Press ENTER to Initiate Link", True, COLOR_WHITE)
        rect_msg = start_msg.get_rect(center=(SCREEN_WIDTH/2, 500))
        self.screen.blit(start_msg, rect_msg)
        
        # Instructions
        instr = self.font_ui.render("Use UP/DOWN to select difficulty", True, COLOR_CYAN)
        rect_i = instr.get_rect(center=(SCREEN_WIDTH/2, 530))
        self.screen.blit(instr, rect_i)

    def draw_game_over(self):
        # Transparent Overlay
        s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        s.set_alpha(200)
        s.fill((0,0,0))
        self.screen.blit(s, (0,0))
        
        title = self.font_title.render("SYSTEM FAILURE", True, COLOR_PINK)
        rect_t = title.get_rect(center=(SCREEN_WIDTH/2, 100))
        self.screen.blit(title, rect_t)
        
        # Calculate Stats
        elapsed = (time.time() - self.start_time) / 60
        wpm = int((self.correct_keystrokes / 5) / elapsed) if elapsed > 0 else 0
        acc = int((self.correct_keystrokes / self.total_keystrokes) * 100) if self.total_keystrokes > 0 else 0
        
        # Rank
        rank = "D"
        rank_color = (100, 100, 100)
        if self.score > 1000 and acc > 90: rank, rank_color = "S", COLOR_PINK
        elif self.score > 600 and acc > 80: rank, rank_color = "A", COLOR_CYAN
        elif self.score > 300 and acc > 70: rank, rank_color = "B", (0, 255, 0)
        elif self.score > 100: rank, rank_color = "C", (255, 165, 0)
        
        # Draw Stats
        stats = [
            f"DATA SECURED: {self.score}",
            f"SPEED: {wpm} WPM",
            f"INTEGRITY: {acc}%",
            f"WAVE: {self.level}"
        ]
        
        for i, stat in enumerate(stats):
            surf = self.font_sub.render(stat, True, COLOR_WHITE)
            self.screen.blit(surf, (SCREEN_WIDTH/2 - 100, 200 + i * 40))
            
        # Draw Rank
        rank_txt = self.font_title.render(f"RANK: {rank}", True, rank_color)
        self.screen.blit(rank_txt, rank_txt.get_rect(center=(SCREEN_WIDTH/2, 400)))
        
        # Restart
        retry = self.font_ui.render("Press ENTER to Reboot", True, COLOR_CYAN)
        self.screen.blit(retry, retry.get_rect(center=(SCREEN_WIDTH/2, 500)))
        
        menu = self.font_ui.render("Press ESC for Menu", True, (100, 100, 100))
        self.screen.blit(menu, menu.get_rect(center=(SCREEN_WIDTH/2, 530)))

    def draw_play(self):
        self.screen.fill(COLOR_BG)
        self.draw_grid()
        
        # Draw Player Ship
        points = [
            (self.player_pos[0], self.player_pos[1] - 20),
            (self.player_pos[0] - 15, self.player_pos[1] + 15),
            (self.player_pos[0] + 15, self.player_pos[1] + 15)
        ]
        pygame.draw.polygon(self.screen, (0, 0, 0), points) # Fill black
        pygame.draw.polygon(self.screen, COLOR_CYAN, points, 2) # Outline Cyan
        
        # Lasers
        for l in self.lasers: l.draw(self.screen)
        
        # Enemies
        for e in self.enemies: e.draw(self.screen)
        
        # Particles
        for p in self.particles: p.draw(self.screen)
        
        # UI
        score_surf = self.font_ui.render(f"SCORE: {self.score}", True, COLOR_WHITE)
        level_surf = self.font_ui.render(f"LEVEL: {self.level}", True, COLOR_PINK)
        self.screen.blit(score_surf, (20, 20))
        self.screen.blit(level_surf, (20, 50))

    def update_play(self):
        # Spawning
        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_delay:
            self.spawn_timer = 0
            word = random.choice(WORD_LIST)
            # Avoid duplicate starting letters if possible
            starts = [e.text[0] for e in self.enemies]
            tries = 0
            while word[0] in starts and tries < 10:
                word = random.choice(WORD_LIST)
                tries += 1
            self.enemies.append(Enemy(word, self.difficulty_mult))

        # Update Entities
        for e in self.enemies:
            e.update()
            if e.y > SCREEN_HEIGHT - 50:
                self.state = "GAMEOVER"
        
        for l in self.lasers[:]:
            l.update()
            if l.life <= 0: self.lasers.remove(l)
            
        for p in self.particles[:]:
            p.update()
            if p.life <= 0: self.particles.remove(p)

    def create_explosion(self, x, y):
        for _ in range(15):
            color = random.choice([COLOR_CYAN, COLOR_PINK, COLOR_WHITE])
            self.particles.append(Particle(x, y, color))

    def run(self):
        running = True
        while running:
            # Event Handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    
                if event.type == pygame.KEYDOWN:
                    if self.state == "MENU":
                        if event.key == pygame.K_UP:
                            opts = ["beginner", "middle", "expert"]
                            curr_idx = opts.index(self.selected_difficulty)
                            self.selected_difficulty = opts[(curr_idx - 1) % 3]
                        elif event.key == pygame.K_DOWN:
                            opts = ["beginner", "middle", "expert"]
                            curr_idx = opts.index(self.selected_difficulty)
                            self.selected_difficulty = opts[(curr_idx + 1) % 3]
                        elif event.key == pygame.K_RETURN:
                            self.reset_game()
                            self.state = "PLAY"
                            
                    elif self.state == "GAMEOVER":
                        if event.key == pygame.K_RETURN:
                            self.reset_game()
                            self.state = "PLAY"
                        elif event.key == pygame.K_ESCAPE:
                            self.state = "MENU"
                            
                    elif self.state == "PLAY":
                        char = event.unicode.lower()
                        if char.isalpha():
                            self.total_keystrokes += 1
                            hit = False
                            
                            if self.target_enemy:
                                if self.target_enemy.check_letter(char):
                                    hit = True
                                    self.correct_keystrokes += 1
                                    # Shoot Laser
                                    start = (self.player_pos[0], self.player_pos[1]-20)
                                    end = self.target_enemy.get_next_char_pos()
                                    self.lasers.append(Laser(start, end))
                                    
                                    if self.target_enemy.is_destroyed():
                                        self.score += len(self.target_enemy.text) * 10
                                        self.create_explosion(self.target_enemy.x + self.target_enemy.width/2, self.target_enemy.y)
                                        self.enemies.remove(self.target_enemy)
                                        self.target_enemy = None
                                        
                                        # Level up logic
                                        if self.score // 300 + 1 > self.level:
                                            self.level += 1
                                            self.difficulty_mult += 0.1
                                            self.spawn_delay = max(30, self.spawn_delay - 10)
                            else:
                                # Find new target
                                candidates = [e for e in self.enemies if e.text.lower().startswith(char)]
                                if candidates:
                                    candidates.sort(key=lambda e: e.y, reverse=True) # Target closest to bottom
                                    self.target_enemy = candidates[0]
                                    self.target_enemy.is_target = True
                                    self.target_enemy.check_letter(char)
                                    self.correct_keystrokes += 1
                                    
                                    start = (self.player_pos[0], self.player_pos[1]-20)
                                    end = self.target_enemy.get_next_char_pos()
                                    self.lasers.append(Laser(start, end))
                                    
                                    # Instant kill 1-letter words
                                    if self.target_enemy.is_destroyed():
                                        self.score += 10
                                        self.create_explosion(self.target_enemy.x, self.target_enemy.y)
                                        self.enemies.remove(self.target_enemy)
                                        self.target_enemy = None

            # Update & Draw
            if self.state == "MENU":
                self.draw_menu()
            elif self.state == "PLAY":
                self.update_play()
                self.draw_play()
            elif self.state == "GAMEOVER":
                self.draw_game_over()

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()