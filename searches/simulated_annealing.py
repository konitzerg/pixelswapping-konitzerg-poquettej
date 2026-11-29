import random
import math
from image_problem import ImageProblem

def simulated_annealing(problem : ImageProblem, initial_state, iterations=10000, seed=None):
    """
    A relatively standard simulated annealing algorithm.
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
