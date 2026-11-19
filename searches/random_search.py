import random

def random_search(problem, initial_state, iterations=10000, seed=None):
    """You will never guess what this one does"""
    rng = random.Random(seed)
    current = list(initial_state)

    for _ in range(iterations):
        first, second = rng.choice(problem.adjacent_pairs)

        current = list(current)
        current[first], current[second] = current[second], current[first]

        score = problem.heuristic(current)
        yield current, score