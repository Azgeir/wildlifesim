import pygame
from enum import Enum
from constants import (
    HEALTH, BASE_HEALTH_REGEN, 
    ENERGY, BASE_ENERGY_REGEN, ENERGY_THRESHOLD, 
    SATIATION, BASE_SATIATION_DRAIN,
    RADIUS, 
    DEAD_COLOR, EATEN_COLOR,
)
class CreatureType(Enum):
    PREDATOR = 1
    PREY = 2

class Creature():
    def __init__(self, max_velocity, creature_type, color, x, y):
        self.health = HEALTH
        self.max_velocity = max_velocity
        self.velocity = pygame.math.Vector2(0,0)
        self.energy = ENERGY
        self.satiation = SATIATION
        self.creature_type = creature_type
        self.radius = RADIUS
        self.position = pygame.math.Vector2(x, y)
        self.original_color = color
        self.color = color
        self.is_alive = True
        

    def update(self, dt):
        if self.health == 0:
            self.is_alive = False
            if self.satiation > 0:
                self.satiation -= BASE_SATIATION_DRAIN * dt
                if self.satiation < 0:
                    self.satiation = 0
            return
        
        if self.energy < ENERGY and self.velocity == 0:
                self.energy += BASE_ENERGY_REGEN * (self.satiation/100) * dt
        if self.satiation > 0:
            self.satiation -= BASE_SATIATION_DRAIN * dt
        else:
            self.take_damage(BASE_HEALTH_REGEN * dt)
        if self.energy >= ENERGY_THRESHOLD:
            if self.health < HEALTH:
                self.health += BASE_HEALTH_REGEN * (self.satiation/100) * dt
        

    def draw(self, screen):
        self.update_color()
        pygame.draw.circle(screen, self.color, self.position, self.radius)

    def update_color(self):
        if self.is_alive:
            ratio = self.health / HEALTH
            other_r, other_g, other_b = DEAD_COLOR
        else:
            ratio = self.satiation / SATIATION
            other_r, other_g, other_b = EATEN_COLOR

        r, g, b = self.original_color
        self.color = (
            other_r + (r - other_r) * ratio,
            other_g + (g - other_g) * ratio,
            other_b + (b - other_b) * ratio,
        )


    def take_damage(self, amount):
        self.health -= amount
        if self.health < 0:
            self.health = 0
    
    def move(self):
        pass