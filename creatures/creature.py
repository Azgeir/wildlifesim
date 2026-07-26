import pygame
import random
from enum import Enum
from constants import (
    HEALTH, BASE_HEALTH_REGEN, 
    SATIATION, BASE_SATIATION_DRAIN,
    WANDER_DECISION_TIMER, CREATURE_ACCELERATION, WANDER_CHANCE, WANDER_DIRECTION_TIMER,
    RADIUS, SCREEN_HEIGHT, SCREEN_WIDTH, WALL_AVOID_RANGE, WALL_AVOID_MAGNITUDE, 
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
        self.direction_timer = 0
        self.wander_timer = 0
        self.am_wandering = False
        self.satiation = satiation
        self.creature_type = creature_type
        self.radius = RADIUS
        self.original_color = color
        self.color = color
        self.is_alive = True
        self.is_eaten = False
        self.velocity_threshold = self.wander_velocity + 10
        self.debug_timer = 0
        


    def update(self, dt, creature_list):
        self.update_satiation(dt, BASE_SATIATION_DRAIN)
        self.update_health(dt, BASE_HEALTH_REGEN)
        if not self.is_alive:
            return
        self.decide_behavior(dt, creature_list)
        #self.debug_print(dt)


    def update_satiation(self, dt, satiation_drain):
        if self.satiation > 0:
            self.satiation -= satiation_drain * dt
            if self.satiation < 0:
                self.satiation = 0
                self.is_eaten = True
    
    def update_health(self, dt, health_regen):
        if self.satiation == 0 and self.is_alive:
            self.damage_health((health_regen/2) * dt)
        if self.health <= 0:
            self.is_alive = False
            return
        if self.health < HEALTH:
            self.health += health_regen * (self.satiation/100) * dt

        

    def move(self, creature_list, dt, acceleration, direction, max_velocity):
        
        self.velocity += direction * acceleration * dt


        #This section creates a force that pushes creatures away from the walls, so they dont get stuck on the walls or in corners.

        #Distance up, down, left, right respectively, with push direction as second value
        #Remember the y axis is flipped in graphics
        distance_to_walls = [
            (self.position.y, pygame.math.Vector2(0,1)),
            ((SCREEN_HEIGHT - self.position.y), pygame.math.Vector2(0,-1)),
            (self.position.x, pygame.math.Vector2(1,0)),
            ((SCREEN_WIDTH - self.position.x),pygame.math.Vector2(-1,0))
        ]
        avoidance_vector = pygame.math.Vector2(0,0)
        for distance in distance_to_walls:
            if distance[0] > WALL_AVOID_RANGE:
                continue
            strength = ((1 - (distance[0] / WALL_AVOID_RANGE)) ** 3) * WALL_AVOID_MAGNITUDE
            avoidance_vector += strength * distance[1] * dt
        self.velocity += avoidance_vector
        if self.velocity.length() > max_velocity:
            self.velocity.scale_to_length(max_velocity)
        intended_position = self.position + (self.velocity * dt)

        #This section creates hard hitboxes for the creatures by preventing them from walking through eachother
        creatures_in_range = self.scan_for_creatures(creature_list, RADIUS * 2)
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

        #This is where the creatures actually move
        self.position = intended_position

        #This is a hard clamp if creatures reach the walls
        if self.position.x < self.radius or self.position.x > SCREEN_WIDTH - self.radius:
            self.position.x = max(self.radius, min(self.position.x, SCREEN_WIDTH - self.radius))
            self.velocity.x = 0
        if self.position.y < self.radius or self.position.y > SCREEN_HEIGHT - self.radius:
            self.position.y = max(self.radius, min(self.position.y, SCREEN_HEIGHT - self.radius))
            self.velocity.y = 0


    def draw(self, screen):
        self.update_color()
        pygame.draw.circle(screen, self.color, self.position, self.radius)

    #This shifts the original color of the creature (green for prey, red for predator) towards grey as they take damage, and then toward black as they get eaten.
    #As the only way for predators to die is to starve to death, this shifting from grey to black never happens for them, as they are immediately removed for having 0 satiation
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
        if self.satiation <= 0:
            self.is_eaten = True
        return amount
    
    def stop_moving(self):
        if self.velocity.length() > 0:
            self.velocity.update(0,0)


    #This is the default behavior that creatures default to, on a WANDER_CHANCE chance of happening. It makes the creature wander slightly around whereever they are
    def wander(self, creature_list, dt):
        self.direction_timer, ready = self.throttle(self.direction_timer, WANDER_DIRECTION_TIMER, 0, dt)
        if ready:
            self.stop_moving()
            new_direction = pygame.math.Vector2(1, 0).rotate(random.uniform(0, 360))
            self.direction.update(new_direction)
        self.move(creature_list, dt, CREATURE_ACCELERATION, self.direction, self.max_velocity/2)

    #Default decide behavior method, that is updated slightly for each creature type (they add their own type specific mechanics and then call this as a default)
    def decide_behavior(self, dt, creature_list):
        self.wander_timer, ready = self.throttle(self.wander_timer, WANDER_DECISION_TIMER, 0, dt)
        if ready:
            if random.random() < WANDER_CHANCE:
                self.am_wandering = True
            else:
                self.am_wandering = False
        if self.am_wandering:
            self.wander(creature_list, dt)

    #This returns a list of creatures within radius range, with the additional filter function applied if one is provided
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

    #This throttles other methods, allowing timers to dictate how often the method or other block of code can occur, scaled with delta time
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


    #Debug method for printing state of the creature in the terminal.
    def debug_print(self, dt):
        self.debug_timer, ready = self.throttle(self.debug_timer, 0, 2, dt)
        if ready:
            #print(f"Health = {self.health}")
            #print(f"Energy = {self.energy}")
            print(f"Satiation = {self.satiation}")
            print(f"Velocity = {self.velocity}")
            print(f"Velocity length = {self.velocity.length()}")
            print(f"Position = {self.position}")
            print(f"Direction Timer = {self.direction_timer}")
            print(f"Direction = {self.direction}")
            print(f"Decision Timer = {self.direction_timer}")
            print(f"Am_wandering = {self.am_wandering}")
            print(f"-----------------------------------------")
    
