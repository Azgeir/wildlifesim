import pygame
import random
from creatures.creature import Creature, CreatureType
from constants import (
    SATIATION,
    PREY_EAT_RATE, PREY_EAT_THRESHOLD, CREATURE_ACCELERATION,
    CREATURE_MAX_SPEED, PREY_DETECTION_RANGE, PREY_DETECTION_TIMER,
    PREY_COLOR, 
)

class Prey(Creature):
    def __init__(self, position):
        super().__init__(CREATURE_MAX_SPEED, position, CreatureType.PREY, PREY_COLOR, SATIATION)
        self.target = None
        self.detection_timer = 0


    #Unique satiation restoration for prey, if they're stationary they eat whatever vegetation is around them.
    def update_satiation(self, dt, satiation_drain):
        if not self.is_alive:
            return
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
        super().decide_behavior(dt, creature_list)

    #Flee, same as hunt, returns a true or a false depending on whether fleeing was necessary that frame. It has the same throttled attempt at finding nearby threats as predator found targets.
    def flee(self, dt, creature_list):
        self.detection_timer, ready = self.throttle(self.detection_timer, 0, PREY_DETECTION_TIMER, dt)
        if ready:
            threats = self.scan_for_creatures(creature_list, PREY_DETECTION_RANGE, lambda c: c.creature_type == CreatureType.PREDATOR)
            if not threats:
                return False
            if self.target not in threats:
                self.target = None
            for creature in threats:
                if creature is self.target:
                    continue
                if self.target is None:
                    self.target = creature
                if self.position.distance_to(creature.position) < self.position.distance_to(self.target.position):
                    self.target = creature

        if self.target is None:
            return False

        #This is the part that actually determines what "away" means, when trying to run away. It needs the random direction if they're somehow on top of eachother since normalizing a zerovector will crash the sim
        distance_to_threat = self.position - self.target.position
        if distance_to_threat.length() == 0:
            direction = pygame.math.Vector2(1, 0).rotate(random.uniform(0, 360))
        else:
            direction = distance_to_threat.normalize()

        self.move(creature_list, dt, CREATURE_ACCELERATION, direction, self.max_velocity)
        #This stops the prey from running once its gotten far enough away from the predator
        if self.position.distance_to(self.target.position) > PREY_DETECTION_RANGE * 2:
            self.target = None
            self.stop_moving()
        return True
        
