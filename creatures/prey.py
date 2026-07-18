from creature import Creature, CreatureType

class Prey(Creature):
    def __init__(health, speed, max_energy, satiation):
        super.__init__(health, speed, max_energy, satiation, CreatureType.PREY)
        
