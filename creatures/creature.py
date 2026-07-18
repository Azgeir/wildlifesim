import pygame
from enum import Enum

class CreatureType(Enum):
    PREDATOR = 1
    PREY = 2

class Creature():
    def __init__(health, speed, max_energy, satiation, creature_type):
        self.health = health
        self.speed = speed
        self.max_energy = max_energy
        self.satiation = satiation
        self.creature_type = creature_type