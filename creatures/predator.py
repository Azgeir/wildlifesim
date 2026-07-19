from creatures.creature import Creature, CreatureType
from constants import (
    PREDATOR_SPEED, 
    PREDATOR_COLOR,
)

class Predator(Creature):
    def __init__(self, x, y):
        super().__init__(PREDATOR_SPEED, CreatureType.PREDATOR, PREDATOR_COLOR, x, y)
    
    def update(self, dt):
        pass

    def move(self):
        pass