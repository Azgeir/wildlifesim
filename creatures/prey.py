from creatures.creature import Creature, CreatureType
from constants import (
    SATIATION, 
    PREY_EAT_RATE, 
    PREY_SPEED, 
    PREY_COLOR,
)

class Prey(Creature):
    def __init__(self,x, y):
        super().__init__(PREY_SPEED, CreatureType.PREY, PREY_COLOR, x, y)

    def update(self, dt):
        super().update(dt)
        if self.velocity == 0:
            if self.satiation < SATIATION:
                self.satiation += PREY_EAT_RATE * dt
        
    def move(self):
        pass
        
            
        
        
