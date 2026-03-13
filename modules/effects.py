import pygame
import random
import math

class WingParticle:
    def __init__(self, position, velocity, lifetime, color, size):
        self.position = list(position)
        self.velocity = list(velocity)
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.color = color
        self.size = size

    def update(self):
        self.position[0] += self.velocity[0]
        self.position[1] += self.velocity[1]
        self.lifetime -= 1
        self.size = max(0, self.size - 0.2)
        return self.lifetime > 0

    def draw(self, surface):
        if self.lifetime > 0 and self.size > 0:
            alpha = int(255 * (self.lifetime / self.max_lifetime))
            s = pygame.Surface((int(self.size*2), int(self.size*2)), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, alpha), (int(self.size), int(self.size)), int(self.size))
            surface.blit(s, (int(self.position[0] - self.size), int(self.position[1] - self.size)))

class WingsEffect:
    def __init__(self):
        self.particles = []
        
    def spawn(self, shoulder_pos, is_left):
        amount = 5
        color = (0, 255, 255) # Cyan neon RGB
        
        for _ in range(amount):
            if is_left:
                angle = random.uniform(math.radians(135), math.radians(225))
            else:
                angle = random.uniform(math.radians(-45), math.radians(45))
                
            speed = random.uniform(5, 15)
            vel = [math.cos(angle) * speed, -math.sin(angle) * speed - 5]
            
            p = WingParticle(
                position=shoulder_pos,
                velocity=vel,
                lifetime=random.randint(20, 40),
                color=color,
                size=random.uniform(5, 12)
            )
            self.particles.append(p)

    def update_and_draw(self, surface, left_shoulder_pos, right_shoulder_pos):
        if left_shoulder_pos and right_shoulder_pos:
            self.spawn(left_shoulder_pos, is_left=True)
            self.spawn(right_shoulder_pos, is_left=False)
            
        alive_particles = []
        for p in self.particles:
            if p.update():
                p.draw(surface)
                alive_particles.append(p)
                
        self.particles = alive_particles

def trigger_perfect_moment(surface, start_ticks):
    current_ticks = pygame.time.get_ticks()
    elapsed = current_ticks - start_ticks
    
    if elapsed > 4000:
        return False
        
    dark = pygame.Surface((surface.get_width(), surface.get_height()), pygame.SRCALPHA)
    dark.fill((0, 0, 0, 150))
    surface.blit(dark, (0, 0))
    
    scale = min(2.0, 1.0 + (elapsed / 2000.0))
    font = pygame.font.SysFont('Arial', int(40 * scale), bold=True)
    txt = font.render("PERFECT FORM - APEX ACHIEVED", True, (0, 255, 255))
    
    cx = surface.get_width() // 2 - txt.get_width() // 2
    cy = surface.get_height() // 2 - txt.get_height() // 2
    surface.blit(txt, (cx, cy))
    
    return True
