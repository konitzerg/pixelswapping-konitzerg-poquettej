import json
import random
from PIL import Image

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

    def swap(self, state, first, second):
        """Literally swaps two pixels in the state."""
        if second not in self._adjacent_indices(first):
            raise ValueError("Pixels must be orthogonal neighbors.")
        new_state = list(state)
        new_state[first], new_state[second] = new_state[second], new_state[first]
        return new_state

    def neighbors(self, state):
        """Literally yields neighbors of the state by swapping adjacent pixels"""
        for first, second in self.adjacent_pairs:
            yield self.swap(state, first, second)

    def scramble(self, seed=None):
        """Literally returns a shuffled version of the target state."""
        result = list(self.target_state)
        random.Random(seed).shuffle(result)
        return result

    def heuristic(self, state):
        """Literally calculates the heuristic score of a state compared to the target state"""
        #TODO we should find an admissible heuristic that isnt slow as balls i bet
        return 0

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