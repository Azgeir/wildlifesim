from creatures.creature import Creature, CreatureType
from constants import (
    HEALTH, SATIATION, WEIGHT_DISTANCE, WEIGHT_HEALTH, WEIGHT_SATIATION,
    CREATURE_MAX_SPEED, PREDATOR_COLOR, PREDATOR_ATTACK_RANGE, PREDATOR_ATTACK_DAMAGE, 
    BASE_HUNTING_RADIUS, MAX_HUNTING_BONUS, PREDATOR_HUNTING_TIMER,  PREDATOR_ATTACK_TIMER,
    CREATURE_ACCELERATION, 
)

class Predator(Creature):
    def __init__(self, position):
        super().__init__(CREATURE_MAX_SPEED, position, CreatureType.PREDATOR, PREDATOR_COLOR, SATIATION/2)
        self.hunting_radius = BASE_HUNTING_RADIUS
        self.hunting_timer = 0
        self.attack_timer = PREDATOR_ATTACK_TIMER
        self.target = None
    
    
    def decide_behavior(self, dt, creature_list):
        if self.hunt(dt, creature_list):
            return
        super().decide_behavior(dt, creature_list)

    #Hunt returns either false or true depending on whether there was a hunting attempt made.
    def hunt(self, dt, creature_list):
        self.hunting_timer, ready = self.throttle(self.hunting_timer, PREDATOR_HUNTING_TIMER, 0, dt)
        #Throttled attempt at finding a valid target
        if ready:
            self.hunting_radius = BASE_HUNTING_RADIUS + (MAX_HUNTING_BONUS * (1 - self.satiation/100))
            candidates = self.scan_for_creatures(creature_list, self.hunting_radius, lambda c: not c.is_alive or c.creature_type == CreatureType.PREY)
            if not candidates:
                return False
            if self.target not in candidates:
                self.target = None
            for creature in candidates:
                if creature.is_eaten:
                    continue
                if creature is self.target:
                    continue
                if self.target is None:
                    self.target = creature
                if self.calc_target_score(creature) < self.calc_target_score(self.target):
                    self.target = creature

        if not self.target is None and self.target.is_eaten:
            self.target = None
        if self.target is None:
            return False
        if self.position.distance_to(self.target.position) < PREDATOR_ATTACK_RANGE:
            #Throttled attempt at attacking a target in range.
            self.attack_timer, ready = self.throttle(self.attack_timer, PREDATOR_ATTACK_TIMER, 0, dt)
            if ready:
                self.bite(self.target, PREDATOR_ATTACK_DAMAGE)
        else:
            self.move(creature_list, dt, CREATURE_ACCELERATION, (self.target.position - self.position).normalize(), self.max_velocity)
        return True

    #Bite deals damage to the targets health if its alive or the targets satiation if its dead. Dealing damage to satiation restores the same amount to the predator.
    def bite(self, target, amount):
        if target.is_alive:
            target.damage_health(amount)
            return
        self.satiation += target.damage_satiation(amount/2)

    #This determines a score based on the targets health, satiation and distance to the target, with weight modifiers for tuning. I didnt actually use these modifiers much. The predator chooses target based on the which candidate has the lowest score.
    def calc_target_score(self, target):
        distance = self.position.distance_to(target.position)
        return ((1 - WEIGHT_HEALTH) * target.health / HEALTH) + ((1 - WEIGHT_DISTANCE) * distance / self.hunting_radius) + ((1 - WEIGHT_SATIATION) * (1 - target.satiation / SATIATION))
    
