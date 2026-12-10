"""
This file contains the algorithm for a random beam search.
Similar to BFS, beam search expands successor states level by level.
However, beam search keeps a specified number of the best performing states at each level,
based on the scores and the beam_width (number of states to keep at each level).

Our optimization for this algorithm is that successors are randomly generated rather than
generating every successor for a state, since the number of successors is based on the number of
adjacent pairs of pixels, which even for small images can be easily hit the thousands.
Randomly generating a successor by swapping a random adjacent pair of pixels in respect to
a fixed branching factor allows is to significantly cut down compute time and allow greater exploration
at the cost of of less optimal or even redundant swaps. 

A secondary reason for using random successors is because I think if we were to use normal beam search
where the top k successors are chosen, the successor states would converge on each other more. 
For example, let's say our first step identifies the two best swaps.
Swap 1 reduces error by 1 and swap 2 reduces error by 0.8. Successor 1 will take swap 1 since it's
the best, successor 2 will take swap 2. However, each successor may now want to make the other swap
as well, so successor 1 makes swap 2 and successor 2 may make swap 1.
Now both successor 1 and successor 2 may have the same states (assuming neither swap interacted with the
pixels present in the other swap).
However this is mostly my speculation and I haven't actually tested or worked through the
behavior, it's just based on my understanding of the algorithm and how it would interact with
this specific problem. (I don't think many typical cycle detections would apply or be feasible,
but I could be wrong)

Holy yappathon, anyways, only the first two paragraphs here are really that important,
the rest is just me rambling. If you've already read the third paragraph, oops. 
"""

import random
import math

from image_problem import ImageProblem

def random_beam_search(problem : ImageProblem, initial_state, iterations=10000, seed=None):
    """
    A modified version of beam search that generates random successors instead of all possible
    successors. 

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

        successors.sort(key=lambda s: problem.heuristic(s))
        beam = successors[:width]

        yield beam[0], problem.heuristic(beam[0])


def _random_successor(problem, state, rng):
    """
    Generates a random successor of the parent state by swapping a random adjacent pair of pixels

    Args:
        problem (ImageProblem): The image problem instance.
        state (list): The current state of the image.
        rng (random.Random): The random number generator.
            (man, it's going to get tiring seeing this in basically every function,
            it probably would've been better to have all these algorithms be classes
            and then all this could just be the a variable, but it's too late now (it really isn't))

    Returns:
        list: The new state after applying a random swap.
    """
    new_state = list(state)
    i, j = rng.choice(problem.adjacent_pairs)
    problem.swap(new_state, i, j)
    return new_state