#Screen resolution
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720

#This modifies how quickly the sim runs
TIME_MODIFIER = 5

RADIUS = 10
PREY_COLOR = (0, 255, 0)
PREDATOR_COLOR = (255, 0, 0)
DEAD_COLOR = (128, 128, 128)
EATEN_COLOR = (0, 0, 0)

#Decision timer means time between the creature decides to wander, direction means how often does it change wander direction
WANDER_DECISION_TIMER = 2
WANDER_DIRECTION_TIMER = 4

#This needs to be a value between 0 and 1, with 0 being a 0% chance and 1 being a 100% chance
WANDER_CHANCE = 0.5

CREATURE_MAX_SPEED = 40
CREATURE_ACCELERATION = 20

HEALTH = 200
BASE_HEALTH_REGEN = HEALTH * 0.05


SATIATION = 200
BASE_SATIATION_DRAIN = SATIATION * 0.01

BASE_HUNTING_RADIUS = 250
MAX_HUNTING_BONUS = 400
PREDATOR_HUNTING_TIMER = 0.5
PREDATOR_ATTACK_RANGE = RADIUS * 3
PREDATOR_ATTACK_DAMAGE = HEALTH * 0.3
PREDATOR_ATTACK_TIMER = 0.5

PREY_EAT_RATE = SATIATION * 0.5
PREY_EAT_THRESHOLD = SATIATION * 0.3
PREY_DETECTION_RANGE = (BASE_HUNTING_RADIUS + MAX_HUNTING_BONUS) / 4
PREY_DETECTION_TIMER = 1

#These are for the predator target scoring method
WEIGHT_HEALTH = 0.3
WEIGHT_DISTANCE = 0.5
WEIGHT_SATIATION = 1

MAX_CREATURES = 50
SPAWN_ATTEMPTS = 30
PREY_PER_PREDATOR = 3

#The range and magnitude of the wall repulsion that prevents creatures from getting stuck on the walls and corners
WALL_AVOID_RANGE = 150
WALL_AVOID_MAGNITUDE = CREATURE_MAX_SPEED * 1.5