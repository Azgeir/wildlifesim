import pygame
import random
from creatures.prey import Prey
from creatures.predator import Predator
from creatures.creature import CreatureType
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, TIME_MODIFIER, RADIUS, PREY_RATIO, SPAWN_ATTEMPTS, MAX_CREATURES

def main():
    pygame.init()
    clock = pygame.time.Clock()
    creature_list = []
    dt = 0
    spawn_indicator = 0
    spawn_indicator = spawn_group(creature_list, spawn_indicator, MAX_CREATURES)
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
                if creature.creature_type == CreatureType.PREDATOR:
                    spawn_indicator += 1
                else:
                    spawn_indicator -= PREY_RATIO
                continue
            new_creature_list.append(creature)
        creature_list = new_creature_list
        if len(creature_list) < MAX_CREATURES:
            spawn_group(creature_list, spawn_indicator, MAX_CREATURES - len(creature_list))
        pygame.display.flip()
        dt = clock.tick(60)/1000 * TIME_MODIFIER

def spawn_creature(creature_list, spawn_indicator, position=None):
    has_original_position = True
    if position is None:
        position = pygame.math.Vector2((random.uniform(RADIUS, SCREEN_WIDTH - RADIUS)), (random.uniform(RADIUS, SCREEN_HEIGHT - RADIUS)))
        has_original_position = False
    
    for _ in range(SPAWN_ATTEMPTS):
        if  is_position_free(position, creature_list, RADIUS * 2):
            if spawn_indicator >= 1:
                creature_list.append(Predator(position))
                spawn_indicator -= 1
                return spawn_indicator
            else:
                creature_list.append(Prey(position))
                spawn_indicator += PREY_RATIO
                return spawn_indicator
        else:
            if has_original_position:
                position +=  pygame.math.Vector2(1,0).rotate(random.uniform(0,360)) * RADIUS
            else:
                position = pygame.math.Vector2((random.uniform(RADIUS, SCREEN_WIDTH - RADIUS)), (random.uniform(RADIUS, SCREEN_HEIGHT - RADIUS)))
    return spawn_indicator

def spawn_group(creature_list, spawn_indicator, count):
    while count > 0:
        spawn_indicator = spawn_creature(creature_list, spawn_indicator)
        count -= 1
    return spawn_indicator

def is_position_free(position, creature_list, min_distance):
    for creature in creature_list:
        if position.distance_to(creature.position) < min_distance:
            return False
    return True


if __name__ == "__main__":
    main()