import pygame
import random
from creatures.creature import Creature, CreatureType
from constants import (
    SATIATION, SATIATION_THRESHOLD,
    PREY_EAT_RATE, PREY_EAT_THRESHOLD, CREATURE_ACCELERATION,
    PREY_MAX_SPEED, PREY_DETECTION_RANGE, PREY_DETECTION_TIMER,
    PREY_COLOR, 
)

class Prey(Creature):
    def __init__(self, position):
        super().__init__(PREY_MAX_SPEED, position, CreatureType.PREY, PREY_COLOR, SATIATION)
        self.target = None
        self.detection_timer = 0


    
    def update_satiation(self, dt, satiation_drain):
        if self.satiation < PREY_EAT_THRESHOLD:
            self.stop_moving()
        if self.satiation < SATIATION and self.velocity.length() == 0:
            self.satiation += PREY_EAT_RATE * dt
            if self.satiation > SATIATION:
                self.satiation = SATIATION
        else:
            super().update_satiation(dt, satiation_drain)
    
    def decide_behavior(self, dt, creature_list):
        if self.flee(dt, creature_list):
            return
        if self.satiation < SATIATION_THRESHOLD:
            self.stop_moving()
            return
        super().decide_behavior(dt, creature_list)

    def flee(self, dt, creature_list):
        self.detection_timer, ready = self.throttle(self.detection_timer, 0, PREY_DETECTION_TIMER, dt)
        if ready:
            threats = self.scan_for_creatures(creature_list, PREY_DETECTION_RANGE, lambda c: c.creature_type == CreatureType.PREDATOR)
            if not threats:
                return False
            if self.target not in threats:
                self.target = None
            for creature in threats:
                if self.target is None:
                    self.target = creature
                if creature is self.target:
                    continue
                if self.position.distance_to(creature.position) < self.position.distance_to(self.target.position):
                    self.target = creature

        if self.target is None:
            self.stop_moving()
            return False
        
        distance_to_threat = self.position - self.target.position
        if distance_to_threat.length() == 0:
            direction = pygame.math.Vector2(1, 0).rotate(random.uniform(0, 360))
        else:
            direction = distance_to_threat.normalize()

        self.move(creature_list, dt, CREATURE_ACCELERATION, direction, self.max_velocity)
        if self.position.distance_to(self.target.position) > PREY_DETECTION_RANGE * 2:
            self.target = None
        return True
        
