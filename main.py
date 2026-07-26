import pygame
import random
from creatures.prey import Prey
from creatures.predator import Predator
from creatures.creature import CreatureType
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, TIME_MODIFIER, RADIUS, PREY_PER_PREDATOR, SPAWN_ATTEMPTS, MAX_CREATURES

def main():
    pygame.init()
    clock = pygame.time.Clock()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    creature_list = []
    dt = 0
    num_preds = 0
    num_preys = 0
    #Initial spawn of creatures
    num_preds, num_preys = spawn_group(creature_list, num_preds, num_preys, MAX_CREATURES)
    while(True):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
        screen.fill("black")

        for creature in creature_list:
            creature.update(dt, creature_list)

        for creature in creature_list:
            creature.draw(screen)

        #This part builds a new creature list with all the dead and eaten creatures removed.
        new_creature_list = []
        for creature in creature_list:
            if not creature.is_alive and creature.satiation <= 0:
                if creature.creature_type == CreatureType.PREY:
                    num_preys -= 1
                else:
                    num_preds -= 1
                continue
            new_creature_list.append(creature)
        creature_list = new_creature_list

        #This part spawns new creatures, if the number has fallen below MAX_CREATURES
        if len(creature_list) < MAX_CREATURES:
            num_preds, num_preys = spawn_group(creature_list, num_preds, num_preys, MAX_CREATURES - len(creature_list))

        #These two are for debugging
        #print(f"Number of prey      = {num_preys}")
        #print(f"Number of predators = {num_preds}")
        pygame.display.flip()

        #dt is used in almost every place where something happens per second. It scales the values based on how many frames per second the sim is running at, 
        # meaning things like health regen and movement speed dont depend on frames per second, but instead has the same effect regardless of fps
        dt = clock.tick(60)/1000 * TIME_MODIFIER

#Spawns creatures based on position and current and expected ratio of prey/predators
def spawn_creature(creature_list, number_of_predators, number_of_prey, position=None):
    has_original_position = True
    #Creates random position if one isnt provided. I never actually used the provided position, but its there as future proofing (I initially considered adding group spawns that would spawn close to eachother)
    if position is None:
        position = pygame.math.Vector2((random.uniform(RADIUS, SCREEN_WIDTH - RADIUS)), (random.uniform(RADIUS, SCREEN_HEIGHT - RADIUS)))
        has_original_position = False

    #Attempts to spawn a creature, while not allowing overlap. If a creature is already in the chosen position, then it will either generate a new random one (if no position was initally given) or shift it slightly
    #It also returns the counts for both predators and creatures to keep track in between calls
    for _ in range(SPAWN_ATTEMPTS):
        if  is_position_free(position, creature_list, RADIUS * 2):
            if number_of_predators * PREY_PER_PREDATOR  < number_of_prey:
                creature_list.append(Predator(position))
                number_of_predators += 1
                return number_of_predators, number_of_prey
            else:
                creature_list.append(Prey(position))
                number_of_prey += 1
                return number_of_predators, number_of_prey
        else:
            if has_original_position:
                position +=  pygame.math.Vector2(1,0).rotate(random.uniform(0,360)) * RADIUS
            else:
                position = pygame.math.Vector2((random.uniform(RADIUS, SCREEN_WIDTH - RADIUS)), (random.uniform(RADIUS, SCREEN_HEIGHT - RADIUS)))
    return number_of_predators, number_of_prey

def spawn_group(creature_list, number_of_predators, number_of_prey, count):
    while count > 0:
        number_of_predators, number_of_prey = spawn_creature(creature_list, number_of_predators, number_of_prey,)
        count -= 1
    return number_of_predators, number_of_prey

def is_position_free(position, creature_list, min_distance):
    for creature in creature_list:
        if position.distance_to(creature.position) < min_distance:
            return False
    return True


if __name__ == "__main__":
    main()