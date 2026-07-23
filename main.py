import pygame
from creatures.prey import Prey
from creatures.predator import Predator
from creatures.creature import CreatureType
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, TIME_MODIFIER

def main():
    pygame.init()
    clock = pygame.time.Clock()
    creature_list = []
    dt = 0
    creature_list.append(Prey((SCREEN_WIDTH/2), (SCREEN_HEIGHT/2)))
    creature_list.append(Predator(SCREEN_WIDTH/3, SCREEN_HEIGHT/3))
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    while(True):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
        screen.fill("black")

        for creature in creature_list:
            creature.update(dt, creature_list)

        for creature in creature_list:
            creature.draw(screen)

        new_creature_list = []
        for creature in creature_list:
            if not creature.is_alive and creature.satiation <= 0:
                continue
            new_creature_list.append(creature)
        creature_list = new_creature_list
        
        pygame.display.flip()
        dt = clock.tick(60)/1000 * TIME_MODIFIER

def spawn_creature(creature_type, creature_list):
    if creature_type == CreatureType.PREDATOR:
        creature_list.append(Predator())
    if creature_type == CreatureType.PREY:
        creature_list.append(Prey())


def spawn_group(creature_type, count, creature_list):
    while count > 0:
        spawn_creature(creature_type, creature_list)
        count -= 1


if __name__ == "__main__":
    main()