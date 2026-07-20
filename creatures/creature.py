import pygame
import random
from enum import Enum
from constants import (
    HEALTH, BASE_HEALTH_REGEN, 
    ENERGY, BASE_ENERGY_REGEN, ENERGY_THRESHOLD, ENERGY_REGEN_THRESHOLD,
    SATIATION, BASE_SATIATION_DRAIN,
    MOVEMENT_TIMER, CREATURE_ACCELERATION,
    RADIUS, WANDER_CHANCE,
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
        self.direction = pygame.math.Vector2(0,0)
        self.position = pygame.math.Vector2(x, y)
        self.movement_timer = 0
        self.energy = ENERGY
        self.satiation = SATIATION
        self.creature_type = creature_type
        self.radius = RADIUS
        self.original_color = color
        self.color = color
        self.is_alive = True


    def update(self, dt):
        if self.satiation > 0:
            self.satiation -= BASE_SATIATION_DRAIN * dt
            if self.satiation < 0:
                self.satiation = 0
        if self.satiation == 0:
            self.take_damage(BASE_HEALTH_REGEN * dt)
        if self.health == 0:
            self.is_alive = False
            return
        
        if self.energy < ENERGY and self.velocity.length() == ENERGY_REGEN_THRESHOLD:
                self.energy += BASE_ENERGY_REGEN * (self.satiation/100) * dt
        if self.energy >= ENERGY_THRESHOLD:
            if self.health < HEALTH:
                self.health += BASE_HEALTH_REGEN * (self.satiation/100) * dt
        self.move(dt)



    def move(self, dt):
        if self.movement_timer <= 0:
            self.velocity.update(0,0)
            if self.should_wander():
                new_direction = pygame.math.Vector2(1, 0).rotate(random.uniform(0, 360))
                self.direction.update(new_direction)
                
            else:
                self.direction.update(0,0)
            self.movement_timer = MOVEMENT_TIMER

        else:
            if self.velocity.length() < self.max_velocity:
                self.velocity += self.direction * CREATURE_ACCELERATION * dt
                if self.velocity.length() > self.max_velocity:
                    self.velocity.scale_to_length(self.max_velocity)
            self.position += self.velocity * dt
            self.movement_timer -= dt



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

    def should_wander(self):
        return random.random() < WANDER_CHANCE
    
