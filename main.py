import pygame
from creatures.prey import Prey
from creatures.predator import Predator
from constants import SCREEN_WIDTH, SCREEN_HEIGHT

def main():
    pygame.init()
    clock = pygame.time.Clock()
    creature_list = []
    dt = 0
    creature_list.append(Prey((SCREEN_WIDTH/2), (SCREEN_HEIGHT/2)))
    creature_list.append(Predator(SCREEN_WIDTH/4, SCREEN_HEIGHT/4))
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    while(True):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
        screen.fill("black")
        for creature in creature_list:
            creature.update(dt)
        for creature in creature_list:
            creature.draw(screen)
        pygame.display.flip()
        dt = clock.tick(60)/1000 


if __name__ == "__main__":
    main()