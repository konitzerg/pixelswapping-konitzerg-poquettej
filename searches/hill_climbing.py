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
    for f, s in problem.adjacent_pairs:
        if f == first or f == second or s == first or s == second:
            delta_cache[(f, s)] = problem.value_swap(state, f, s)