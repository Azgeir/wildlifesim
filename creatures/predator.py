from creatures.creature import Creature, CreatureType
from constants import (
    HEALTH, SATIATION, WEIGHT_DISTANCE, WEIGHT_HEALTH, WEIGHT_SATIATION,
    PREDATOR_MAX_SPEED, PREDATOR_COLOR, PREDATOR_ATTACK_RANGE, PREDATOR_ATTACK_DAMAGE, 
    BASE_HUNTING_RADIUS, MAX_HUNTING_BONUS, PREDATOR_HUNTING_TIMER,  PREDATOR_ATTACK_TIMER,
    CREATURE_ACCELERATION, 
)

class Predator(Creature):
    def __init__(self, position):
        super().__init__(PREDATOR_MAX_SPEED, position, CreatureType.PREDATOR, PREDATOR_COLOR, SATIATION/2)
        self.hunting_radius = BASE_HUNTING_RADIUS
        self.hunting_timer = 0
        self.attack_timer = PREDATOR_ATTACK_TIMER
        self.target = None
    
    
    def decide_behavior(self, dt, creature_list):
        if self.hunt(dt, creature_list):
            return
        super().decide_behavior(dt, creature_list)
    
    def hunt(self, dt, creature_list):
        self.hunting_timer, ready = self.throttle(self.hunting_timer, PREDATOR_HUNTING_TIMER, 0, dt)
        if ready:
            self.hunting_radius = BASE_HUNTING_RADIUS + (MAX_HUNTING_BONUS * (1 - self.satiation/100))
            candidates = self.scan_for_creatures(creature_list, self.hunting_radius, lambda c: not c.is_alive or c.creature_type == CreatureType.PREY)
            if not candidates:
                return False
            if self.target not in candidates:
                self.target = None
            for creature in candidates:
                if self.target is None:
                    self.target = creature
                if creature is self.target:
                    continue
                if self.calc_target_score(creature) < self.calc_target_score(self.target):
                    self.target = creature

        if self.target is None:
            self.stop_moving()
            return False
        if self.position.distance_to(self.target.position) < PREDATOR_ATTACK_RANGE:
            self.attack_timer, ready = self.throttle(self.attack_timer, PREDATOR_ATTACK_TIMER, 0, dt)
            if ready:
                self.bite(self.target, PREDATOR_ATTACK_DAMAGE)
        else:
            self.move(creature_list, dt, CREATURE_ACCELERATION, (self.target.position - self.position).normalize(), self.max_velocity)
        return True
                
    def bite(self, target, amount):
        if target.is_alive:
            target.damage_health(amount)
            return
        self.satiation += target.damage_satiation(amount)

    def calc_target_score(self, target):
        distance = self.position.distance_to(target.position)
        return ((1 - WEIGHT_HEALTH) * target.health / HEALTH) + ((1 - WEIGHT_DISTANCE) * distance / self.hunting_radius) + ((1 - WEIGHT_SATIATION) * (1 - target.satiation / SATIATION))
    
