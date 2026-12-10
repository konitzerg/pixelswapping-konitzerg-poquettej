"""
This file contains the modifed version of hill climbing.
Normal hill climbing usually just checks out the results of each action given the current state
and picks the best action based on the heuristic. Our heuristic is MAE, which normally 
requires iterating over every pixel in both images to compare the values. 

This can be costly,especially when done over every valid action 
(which is swapping any adjacent pair of pixels in the entire image). 
To better this performancem we've introduced a delta error as well as a delta cache.

The motivation for the delta error is this:
Consider we have 3 pixels (crazy image, I know). In MAE we'd sum the absolute difference 
for each pair of pixels. If we wanted to swap pixels 2 and 3, pixel 1 is contributing the same error
with or without the swap. If the error was 1 for pixel 1, it will continue to be 1 even if 2 and 3 swap.
As such, we just don't compute that and instead only compute the error pixels 2 and 3 provide before
and the error pixels 2 and 3 provide after. This gives us a "delta error" which hill climbing can
make use of. We could technically add up deltas to the original error to get a rolling
error, but hill climbing realistically only needs to know which action improves the state the most,
not really what the total error is after an action.

This motivation also somewhat extends to the cache. Since errors only work locally, we can
actually cache the delta errors for each action and only recompute them once one of the
pixels from that action has been involved in a swap. For example, if we extended our 3 pixel example
to be 4 pixels and introduced pixel 0, swapping pixels 2 and 3 would not affect the error for swapping
0 and 1, though the cache for 1 and 2 would need to get updated since pixel 3 is now in 2's place.

I hadn't considered this until making the presentation, but the effectiveness of the delta cache
is questionable in terms of how much actual performance gain it provides. The delta swap 
computation already reduces the necessary calculation for error significantly, so caching
such a now-efficient computation might not actually provide that much benefit, but whatever,
it felt smarter in the moment and I don't think it hurts performance (unless you consider memory overhead)

Holy yappathon part 2. Once again only the first two paragraphs are really necessary to read.
Unfortunately (at least on my laptop), this section isn't even visible from the top of the
file so you'll likely end up reading all of that stuff anyways before seeing this.

YAY, optimizations!
"""

from image_problem import ImageProblem

def hill_climbing(problem : ImageProblem, initial_state, iterations=10000, seed=None):
    """
    Modified hill climbing algorithm for image pixel swapping problem.
    
    Due to the unique nature of the problem, the errors for pixel swaps only matter locally,
    as such, we can actually cache the errors for each swap to avoid iterating over all swaps
    repeatedly. This also requires us to update the cache if either pixel in a pair has been
    moved by the last swap, though it should be significantly more performant. 
    
    Args:
        problem (ImageProblem): The image problem instance.
        initial_state (list): The initial state of the image.
        iterations (int, optional): Maximum number of iterations. Defaults to 10000.
        seed (int, optional): Random seed for reproducibility. Defaults to None.

    Yields:
        tuple: A tuple containing the current state and its heuristic score.
    """
    current = list(initial_state)
    current_score = problem.heuristic(current)

    delta_cache = {}

    for first, second in problem.adjacent_pairs:
        delta_cache[(first, second)] = problem.value_swap(current, first, second)
    
    for _ in range(iterations):
        lowest_delta = 0
        best_pair = None
        for first, second in problem.adjacent_pairs:
            delta = delta_cache[(first, second)]
            if delta < lowest_delta:
                lowest_delta = delta
                best_pair = (first, second)
        if best_pair is not None:
            current = problem.swap(current, best_pair[0], best_pair[1])
            current_score += lowest_delta
            _update_cache(delta_cache, current, best_pair[0], best_pair[1], problem)

        else: 
            break # There is no good swap
        yield current, current_score

def _update_cache(delta_cache, state, first, second, problem):
    """
    Updates the delta cache based on what pixels and neighbors have been affected by the last swap.
    The delta_cache is modified in place

    Args:
        delta_cache (dict): The cache storing the delta values for each adjacent pair.
        state (list): The current state of the image.
        first (int): The first pixel index involved in the last swap.
        second (int): The second pixel index involved in the last swap.
        problem (ImageProblem): The image problem instance.
    """
    for f, s in problem.adjacent_pairs:
        if f == first or f == second or s == first or s == second:
            delta_cache[(f, s)] = problem.value_swap(state, f, s)