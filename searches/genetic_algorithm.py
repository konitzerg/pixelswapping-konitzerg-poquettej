"""
This file contains a genetic algorithm used for solving the image problem.
The algorithm progressively grows its sequence with each generation, allowing it to
"grow into" a solution rather than relying on being able to hack together a full
solution from a randomized starting solution. 
"""
import random
import math

from image_problem import ImageProblem

def progressive_genetic_algorithm(problem: ImageProblem, initial_state, iterations=1000, seed=None):
    """
    A genetic algorithm that progressively grows its sequence with each generation, allowing
    the algorithm to "grow into" a solution better than mixing and mutating 
    hundreds of random actions from the start. Current limitation is growth is fixed
    and uncapped

    Args:
        problem (ImageProblem): The image problem instance.
        initial_state (list): The initial state of the image.
        iterations (int, optional): Maximum number of iterations. Defaults to 10000.
        seed (int, optional): Random seed for reproducibility. Defaults to None.

    Yields:
        tuple: A tuple containing the current state and its heuristic score.
    """
    
    rng = random.Random(seed)
    population_size = 50
    mutation_rate = 0.3
    mutation_prop = 0.15
    sequence_length = 5
    multi_point_crossover = 3

    # Initialize population of random actions from problem.adjecent_pairs
    population = []
    for _ in range(population_size):
        actions = rng.choices(problem.adjacent_pairs, k=sequence_length)
        population.append(actions)

    for generation in range(iterations):
        fitness = []
        for actions in population:
            _, score = _evaluate_sequence(problem, initial_state, actions)
            fitness.append((actions, score))

        fitness.sort(key=lambda x: x[1])
        best = fitness[0] 
        population = [best[0]]
        while len(population) < population_size:
            parent1 = _tournament_selection(fitness, rng)
            parent2 = _tournament_selection(fitness, rng)
            child = _crossover(parent1, parent2, rng, multi_point_crossover)
            if rng.random() < mutation_rate:  
                child = _mutate(problem, child, rng, mutation_prop) 

            child.append(rng.choice(problem.adjacent_pairs)) # Growth (not really the best strat)
            population.append(child)
        
        yield _evaluate_sequence(problem, initial_state, best[0])


def _evaluate_sequence(problem: ImageProblem, initial_state, actions):
    """
    Evaluates a sequence of actions on the initial state.

    Args:
        problem (ImageProblem): The image problem instance.
        initial_state (list): The initial state of the image.
        actions (list): A list of actions to apply.

    Returns:
        tuple: A tuple containing the resulting state and its heuristic score.
    """
    state = initial_state.copy()
    for first, second in actions:
        problem.swap(state, first, second)
    return state, problem.heuristic(state)

def _tournament_selection(fitness, rng, k=3):
    """
    Samples k individuals from the population and returns the one with the best fitness.

    Args:
        fitness (list): A list of tuples containing sequences and their fitness scores.
        rng (random.Random): The random number generator.
        k (int): The number of individuals to sample for the tournament.

    Returns:
        list: The selected parent sequence.
    """
    selected = rng.sample(fitness, k=min(k, len(fitness)))
    selected.sort(key=lambda x: x[1])
    return selected[0][0]

def _crossover(parent1, parent2, rng, num_points):
    """
    Performs crossover between two parent sequences to produce a child sequence.

    Args:
        parent1 (list): The first parent sequence.
        parent2 (list): The second parent sequence.
        rng (random.Random): The random number generator.
        num_points (int): The number of crossover points. (currently hardcoded)
            Would probably had been better to make that dynamic based on sequence length

    Returns:
        list: The resulting child sequence.
    """
    length = len(parent1)
    points = sorted(rng.sample(range(length), k=num_points))
    points.append(length)  # Add last chunk
    child = []
    last = 0
    for i, point in enumerate(points):
        if i % 2 == 0:
            child.extend(parent1[last:point])
        else:
            child.extend(parent2[last:point])
        last = point
    return child

def _mutate(problem: ImageProblem, child, rng, mutation_prop=0.15):
    """
    Mutates a proportion of the child's actions sampled at random. A proportion was chosen
    instead of a single mutation as the sequence of actions can be quite long
    Args:
        problem (ImageProblem): The image problem instance.
        child (list): The child sequence to mutate.
        rng (random.Random): The random number generator.
        mutation_prop (float): The proportion of actions to mutate.

    Returns:
        list: The mutated child sequence.
    """
    to_mutate = math.ceil(len(child) * mutation_prop)
    for _ in range(to_mutate):
        i = rng.randrange(len(child))
        child[i] = rng.choice(problem.adjacent_pairs)
    return child