import random
import math

from image_problem import ImageProblem

def random_beam_search(problem : ImageProblem, initial_state, iterations=10000, seed=None):
    """
    A modified version of beam search that generates random successors instead of all possible
    successors. The beam is included in the sucessors to ensure that good states 
    aren't lost as a form of "elitism".

    Args:
        problem (ImageProblem): The image problem instance.
        initial_state (list): The initial state of the image.
        iterations (int, optional): Maximum number of iterations. Defaults to 10000.
        seed (int, optional): Random seed for reproducibility. Defaults to None.

    Yields:
        tuple: A tuple containing the current state and its heuristic score.
    """
    rng = random.Random(seed)
    beam = [list(initial_state)]
    width = 5
    bf = 20
    for i in range(iterations):
        successors = []
        for state in beam:
            for _ in range(bf):
                new_state = _random_successor(problem, state, rng)
                successors.append(new_state)

        successors.extend(beam)
        successors.sort(key=lambda s: problem.heuristic(s))
        beam = successors[:width]

        yield beam[0], problem.heuristic(beam[0])


def _random_successor(problem, state, rng):
    new_state = list(state)
    i, j = rng.choice(problem.adjacent_pairs)
    problem.swap(new_state, i, j)
    return new_state