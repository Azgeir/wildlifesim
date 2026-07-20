from creatures.creature import Creature, CreatureType
from constants import (
    SATIATION_THRESHOLD,
    PREY_EAT_RATE, 
    PREY_SPEED, 
    PREY_COLOR,
)

class Prey(Creature):
    def __init__(self,x, y):
        super().__init__(PREY_SPEED, CreatureType.PREY, PREY_COLOR, x, y)

    def update(self, dt):
        super().update(dt)
        if not self.is_alive:
            return
        if self.velocity.length() == 0:
            self.satiation += PREY_EAT_RATE * dt

    def move(self, dt):
        super().move(dt)
    
    def should_wander(self):
        if self.satiation < SATIATION_THRESHOLD:
            return False
        return super().should_wander()
        
        
