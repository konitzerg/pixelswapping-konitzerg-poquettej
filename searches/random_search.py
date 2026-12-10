"""
I honestly don't have much to say about this one. It's a random search. More about
it in the docstring literally a couple lines down from here (teammate banter included)
"""
import random

def random_search(problem, initial_state, iterations=10000, seed=None):
    """
    You will never guess what this one does
    
    Oh, oh! I'll guess!

    This search simply searches the problem space by making random swaps and praying to
    rngesus that the swaps will lead to a better state.
    Used mostly to gauge that our problem is set up correctly and our functions behave as expected.
    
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

    for _ in range(iterations):
        first, second = rng.choice(problem.adjacent_pairs)

        current = list(current)
        current[first], current[second] = current[second], current[first]

        score = problem.heuristic(current)
        yield current, score