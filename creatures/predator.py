from creature import Creature, CreatureType

class Predator(Creature):
    def __init__(health, speed, max_energy, satiation):
        super.__init__(health, speed, max_energy, satiation, CreatureType.PREDATOR)