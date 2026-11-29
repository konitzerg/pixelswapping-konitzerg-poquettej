import json
import random
from PIL import Image
import time # Used for benchmarking during testing

class ImageProblem:
    def __init__(self, target_image):
        """Literally initializes the problem with a target image"""
        self.width, self.height = target_image.size
        self.target_state = list(target_image.convert("RGB").getdata())
        self.adjacent_pairs = self._build_adjacent_pairs()

    @property
    def pixel_count(self):
        """Literally returns the number of pixels in the image"""
        return self.width * self.height

    def index(self, x, y):
        """Literally returns the index of a pixel given its (x, y) coordinates"""
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise IndexError("Pixel coordinate is outside the image.")
        return y * self.width + x

    def coordinates(self, index):
        """Literally returns the (x, y) coordinates of a pixel given its index"""
        if not 0 <= index < self.pixel_count:
            raise IndexError("Pixel index is outside the image.")
        return index % self.width, index // self.width

    def swap(self, state, first, second, copy=False):
        """
        Literally swaps two pixels in the state.

        For performance reasons, this function now does not make a copy and return the modified copy.
        This was done since swap-heavy operations such as the new scramble saw a significant performance
        increase. (Scrambling Jack Black used to take almost 8 seconds for 100k iterations of scramble,
        it now takes 0.1 seconds)
        
        If returning a copy is needed, set the `copy` parameter to True.
        """
        if second not in self._adjacent_indices(first):
            raise ValueError("Pixels must be orthogonal neighbors.")
        if copy:
            new_state = list(state)
        else:
            new_state = state
        new_state[first], new_state[second] = new_state[second], new_state[first]
        return new_state

    def neighbors(self, state):
        """Literally yields neighbors of the state by swapping adjacent pixels"""
        for first, second in self.adjacent_pairs:
            yield self.swap(state, first, second, copy=True) # I'm unsure if plans for this require copy

    def scramble(self, seed=None, iterations=1000):
        """Literally returns a shuffled version of the target state."""
        result = list(self.target_state)
        rng = random.Random(seed)
        for _ in range(iterations):
            first, second = rng.choice(self.adjacent_pairs)
            result = self.swap(result, first, second)
        return result

    def heuristic(self, state):
        """
        Literally calculates the heuristic score of a state compared to the target state.
        Uses the MAE of the target vs current image. MSE could be good too, so we may want
        to experiment with that.
        """
        #TODO we should find an admissible heuristic that isnt slow as balls i bet
        
        #TODO A simple admissible heuristic could be the number of misplaced pixels
        # but this would make it so any swaps that don't immediately yield a reduction 
        # in misplaced pixels would not be favored. Will we be using any algorithm that 
        # requires an admissible heuristic? 

        target = self.target_state
        total_error = 0
        for i in range(self.pixel_count):
            tr, tg, tb = target[i]
            sr, sg, sb = state[i]
            total_error += abs(tr - sr) + abs(tg - sg) + abs(tb - sb)

        return total_error / self.pixel_count

    def value_swap(self, state : list, first : int, second : int):
        """
        Calculates a delta score based on if two pixels were to swap

        Reevaluating the heuristic for each swap would require recalculating the error
        for every possible action which is stupidly inefficient. 
        The idea behind calculating a delta based on the swap is that during a swap
        all other pixels in the source and target image remain the same, only the swapped pixels change.
        As such, the error all other pixels contribute are constant and only the swapped pixels 
        need to be recalculated.

        This will be significantly more performant than recalculating the whole heuristic
        for each action on each step.
        """

        target = self.target_state
        
        first_target = target[first]
        second_target = target[second]
        first_state = state[first]
        second_state = state[second]

        first_error_before = sum(abs(a - b) for a, b in zip(first_target, first_state))
        second_error_before = sum(abs(a - b) for a, b in zip(second_target, second_state))

    
        first_error_after = sum(abs(a - b) for a, b in zip(first_target, second_state))
        second_error_after = sum(abs(a - b) for a, b in zip(second_target, first_state))

        delta = (first_error_after + second_error_after) - (first_error_before + second_error_before)

        return delta / self.pixel_count


    def state_to_image(self, state):
        """Literally converts a state back to a PIL Image"""
        image = Image.new("RGB", (self.width, self.height))
        image.putdata(state)
        return image

    def save_json(self, path, current_state):
        """Literally saves the problem data to a JSON file"""
        data = {
            "width": self.width,
            "height": self.height,
            "mode": "RGB",
            "target_state": self.target_state,
            "current_state": current_state,
        }
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file)

    # Internal helper methods
    def _build_adjacent_pairs(self):
        """Literally builds all adjacent pixel index pairs."""
        pairs = []
        for y in range(self.height):
            for x in range(self.width):
                here = y * self.width + x
                if x + 1 < self.width:
                    pairs.append((here, here + 1))
                if y + 1 < self.height:
                    pairs.append((here, here + self.width))
        return pairs

    def _adjacent_indices(self, index):
        """Literally returns the indices of pixels adjacent to the given index"""
        x, y = self.coordinates(index)
        result = []
        if y > 0:
            result.append(self.index(x, y - 1))
        if y < self.height - 1:
            result.append(self.index(x, y + 1))
        if x > 0:
            result.append(self.index(x - 1, y))
        if x < self.width - 1:
            result.append(self.index(x + 1, y))
        return result