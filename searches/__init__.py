"""
As the comment below says, this file is just used to have an easy access source of 
"registering" the different algorithms for the project.
Import it and add a name, function pair to the dict
"""

# add new algorithms here to make them available in the GUI :)

from searches.random_search import random_search
from searches.hill_climbing import hill_climbing
from searches.simulated_annealing import simulated_annealing
from searches.beam import random_beam_search
from searches.genetic_algorithm import progressive_genetic_algorithm

SEARCHES = {
    "Random Search": random_search,
    "Hill Climbing": hill_climbing,
    "Simulated Annealing": simulated_annealing,
    "Random Beam Search": random_beam_search,
    "Genetic Algorithm": progressive_genetic_algorithm,
}