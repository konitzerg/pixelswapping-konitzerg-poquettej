import random
import math
from image_problem import ImageProblem

def simulated_annealing(problem : ImageProblem, initial_state, iterations=10000, seed=None):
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
