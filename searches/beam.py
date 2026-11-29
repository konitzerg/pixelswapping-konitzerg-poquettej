import random
import math

from image_problem import ImageProblem

def random_beam_search_annealed(problem : ImageProblem, initial_state, iterations=10000, seed=None):
    """
    A modified version of beam search that generates random successors instead of all possible
    successors with a temperature that controls how many swaps are performed to generate each successor.
    The temperature reduces the number of swaps slowly, theoretically allowing the search
    to converge better as the search nears the end. The beam is included in the sucessors
    to ensure that good states aren't lost as a form of "elitism".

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
    T = math.sqrt(problem.pixel_count)
    cooling = T
    for i in range(iterations):
        successors = []
        for state in beam:
            for _ in range(bf):
                new_state = _random_successor(problem, state, rng, T)
                successors.append(new_state)

        successors.extend(beam)
        successors.sort(key=lambda s: problem.heuristic(s))
        beam = successors[:width]

        T = cooling - (cooling * i / iterations) + 1

        yield beam[0], problem.heuristic(beam[0])


def _random_successor(problem, state, rng, T):
    new_state = list(state)
    for _ in range(int(T)):
        i, j = rng.choice(problem.adjacent_pairs)
        problem.swap(new_state, i, j)
    return new_state