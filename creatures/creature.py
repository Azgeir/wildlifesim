import pygame
import random
from enum import Enum
from constants import (
    HEALTH, BASE_HEALTH_REGEN, 
    ENERGY, BASE_ENERGY_REGEN, RUNNING_ENERGY_COST,
    SATIATION, BASE_SATIATION_DRAIN,
    MOVEMENT_TIMER, CREATURE_ACCELERATION, WANDER_CHANCE,  
    RADIUS, SCREEN_HEIGHT, SCREEN_WIDTH, WALL_AVOID_RANGE, 
    DEAD_COLOR, EATEN_COLOR,
)
class CreatureType(Enum):
    PREDATOR = 1
    PREY = 2

class Creature():
    def __init__(self, max_velocity, position, creature_type, color, satiation):
        self.health = HEALTH
        self.max_velocity = max_velocity
        self.wander_velocity = self.max_velocity/2
        self.velocity = pygame.math.Vector2(0,0)
        self.direction = pygame.math.Vector2(0,0)
        self.position = position
        self.movement_timer = 0
        self.energy = ENERGY
        self.satiation = satiation
        self.creature_type = creature_type
        self.radius = RADIUS
        self.original_color = color
        self.color = color
        self.is_alive = True
        self.velocity_threshold = self.wander_velocity + 10
        self.debug_timer = 0
        


    def update(self, dt, creature_list):
        self.update_satiation(dt, BASE_SATIATION_DRAIN)
        self.update_health(dt, BASE_HEALTH_REGEN)
        if not self.is_alive:
            return
        self.update_energy(dt, BASE_ENERGY_REGEN)
        self.decide_behavior(dt, creature_list)
        #self.debug_print(dt)


    def update_satiation(self, dt, satiation_drain):
        if self.satiation > 0:
            self.satiation -= satiation_drain * dt
            if self.satiation < 0:
                self.satiation = 0
    
    def update_health(self, dt, health_regen):
        if self.satiation == 0 and self.is_alive:
            self.damage_health(health_regen * dt)
        if self.health <= 0:
            self.is_alive = False
            return
        if self.health < HEALTH:
            self.health += health_regen * (self.satiation/100) * dt

    def update_energy(self, dt, energy_regen):
        if self.energy <= 0:
            self.stop_moving()
            self.energy = 0
        if self.energy < ENERGY and self.velocity.length() == self.velocity_threshold:
                self.energy += energy_regen * (self.satiation/100) * dt
        if self.velocity.length() > self.velocity_threshold:
            self.energy -= RUNNING_ENERGY_COST * dt

        

    def move(self, creature_list, dt, acceleration, direction, max_velocity):
        creatures_in_range = self.scan_for_creatures(creature_list, RADIUS * 2)
        self.velocity += direction * acceleration * dt
        avoidance_vector = pygame.math.Vector2(0,0)
        #Distance up, down, left, right respectively, with push direction as second value
        #Remember the y axis is flipped in graphics
        distance_to_walls = [
            (self.position.y, pygame.math.Vector2(0,1)),
            ((SCREEN_HEIGHT - self.position.y), pygame.math.Vector2(0,-1)),
            (self.position.x, pygame.math.Vector2(1,0)),
            ((SCREEN_WIDTH - self.position.x),pygame.math.Vector2(-1,0))
        ]
        for distance in distance_to_walls:
            if distance[0] > WALL_AVOID_RANGE:
                continue
            strength = (1 - (distance[0] / WALL_AVOID_RANGE)) ** 3
            avoidance_vector += strength * distance[1] * dt
        self.velocity += avoidance_vector
        if self.velocity.length() > max_velocity:
            self.velocity.scale_to_length(max_velocity)
        intended_position = self.position + (self.velocity * dt)
        for creature in creatures_in_range:
            distance_vector = intended_position - creature.position
            distance = distance_vector.length()

            if distance < RADIUS * 2:
                if distance == 0:
                    into_obstacle = pygame.math.Vector2(1, 0).rotate(random.uniform(0, 360))
                else:
                    into_obstacle = distance_vector.normalize()
                movement = intended_position - self.position
                radial_component = movement.dot(into_obstacle * -1)
                if radial_component > 0:
                    movement -= (into_obstacle * -1) * radial_component
                    intended_position = self.position + movement
        self.position = intended_position
        
        if self.position.x < self.radius or self.position.x > SCREEN_WIDTH - self.radius:
            self.position.x = max(self.radius, min(self.position.x, SCREEN_WIDTH - self.radius))
            self.velocity.x = 0
        if self.position.y < self.radius or self.position.y > SCREEN_HEIGHT - self.radius:
            self.position.y = max(self.radius, min(self.position.y, SCREEN_HEIGHT - self.radius))
            self.velocity.y = 0


        # avoidance_direction = pygame.math.Vector2(0,0)
        # for creature in creatures_in_range:
        #     creature_direction = self.position - creature.position
        #     if creature_direction.length() > 0:
        #         strength = (1 - (creature_direction.length() / (RADIUS * 2.1))) ** 2
        #         creature_direction = creature_direction.normalize()
        #         avoidance_direction += creature_direction * strength
        # if avoidance_direction.length() > 1.0:
        #     avoidance_direction.scale_to_length(1.0)
        # combined_direction = direction + (avoidance_direction * 8)


    def draw(self, screen):
        self.update_color()
        pygame.draw.circle(screen, self.color, self.position, self.radius)

    def update_color(self):
        if self.is_alive:
            ratio = self.health / HEALTH
            r, g, b = self.original_color
            other_r, other_g, other_b = DEAD_COLOR
        else:
            ratio = self.satiation / SATIATION
            r, g, b = DEAD_COLOR
            other_r, other_g, other_b = EATEN_COLOR

        
        self.color = (
            other_r + (r - other_r) * ratio,
            other_g + (g - other_g) * ratio,
            other_b + (b - other_b) * ratio,
        )



    def damage_health(self, amount):
        self.health -= amount
        if self.health < 0:
            self.health = 0
            self.is_alive = False

    def damage_satiation(self, amount):
        amount = min(amount, self.satiation)
        self.satiation -= amount
        return amount
    
    def stop_moving(self):
        if self.velocity.length() > 0:
            self.velocity.update(0,0)

    def wander(self, creature_list, dt):
        self.movement_timer, ready = self.throttle(self.movement_timer, MOVEMENT_TIMER, 0, dt)
        if ready:
            self.stop_moving()
            new_direction = pygame.math.Vector2(1, 0).rotate(random.uniform(0, 360))
            self.direction.update(new_direction)
        else:
            self.move(creature_list, dt, CREATURE_ACCELERATION, self.direction, self.max_velocity/2)


    def decide_behavior(self, dt, creature_list):
        if random.random() < WANDER_CHANCE:
            self.wander(creature_list, dt)

    def scan_for_creatures(self, creature_list, radius, filter_func=None):
        candidates = []
        for creature in creature_list:
            if creature is self:
                continue
            distance = self.position.distance_to(creature.position)
        
            if distance <= radius:
                if filter_func is None:
                    candidates.append(creature)
                elif filter_func(creature):
                    candidates.append(creature)
        return candidates

    def throttle(self, current, start, end, dt):
        if start < end:
            if current < end:
                current += dt
                return current, False
            else:
                current = start
                return start, True
        else:
            if current > end:
                current -= dt
                return current, False
            else:
                current = end
                return start, True

        
    def debug_print(self, dt):
        self.debug_timer, ready = self.throttle(self.debug_timer, 0, 2, dt)
        if ready:
            #print(f"Health = {self.health}")
            #print(f"Energy = {self.energy}")
            print(f"Satiation = {self.satiation}")
            print(f"Velocity = {self.velocity}")
            print(f"Velocity length = {self.velocity.length()}")
            print(f"Position = {self.position}")
            print(f"Movement Timer = {self.movement_timer}")
            print(f"Direction = {self.direction}")
            print(f"-----------------------------------------")
    
