"""
This file contains the simmulated annealing problem for the image problem. 
It uses the same delta swap approach as the hill climbing to further optimize it,
but lowkey simmulated annealing doesn't evaluate every action in each step
so it doesn't help nearly as much as it did in hill climbing.
Also the temperature schedule is not that great, simmulated annealing is kinda
the neglected middle child that was just tossed in when we first were making the project and were
just testing stuff out so it was like an "ooo look at all these algorithms, wow look at them go"
but I never really bothered to actually make it that great. 
"""

import random
import math
from image_problem import ImageProblem

def simulated_annealing(problem : ImageProblem, initial_state, iterations=10000, seed=None):
    """
    A relatively standard simulated annealing algorithm (aside from the delta swap).
    Selects a random adjacent pair of pixels and decides whether to swap them based
    on the change in heuristic value and a temperature schedule.

    Args:
        problem (ImageProblem): The image problem instance.
        initial_state (list): The initial state of the image.
        iterations (int, optional): Maximum number of iterations. Defaults to 10000.
        seed (int, optional): Random seed for reproducibility. Defaults to None.

    Yields:
        tuple: A tuple containing the current state and its heuristic score.
    """
    rng = random.Random(seed)
    current = list(initial_state)
    current_score = problem.heuristic(current)
    
    for iteration in range(iterations):
        first, second = rng.choice(problem.adjacent_pairs)
        delta = problem.value_swap(current, first, second)
        if delta < 0 or rng.random() < math.exp((-delta * problem.pixel_count) / max(0.01, (1 - iteration / iterations))):
            current = problem.swap(current, first, second)
            current_score += delta 
        yield current, current_score
