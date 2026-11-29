# add new algorithms here to make them available in the GUI :)

from searches.random_search import random_search
from searches.hill_climbing import hill_climbing
from searches.simulated_annealing import simulated_annealing

SEARCHES = {
    "Random Search": random_search,
    "Hill Climbing": hill_climbing,
    "Simulated Annealing": simulated_annealing,
}