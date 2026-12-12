# Pixel Swapping
A python application that uses search algorithms to reconstruct scrambled images by rearranging their pixels.

Project documents and presentation are located in `pdfs_docs_presentations`

### Authors
- Konitzer, Gavin (konitzerg@msoe.edu)
- Poquette, John (poquettej@msoe.edu)

## Overview
Pixel Swapping models image reconstruction as a search problem.

An image is represented as a collection of RGB tuples arranged in a grid (an image, crazy!). The original image serves as the target state, while a scrambled version (and optionally an arbitrary source image) serves as an initial state. Search algorithms attempt to transform the initial image back into the target by performing neighboring pixel swaps. In other words, the algorithms swap pixels with neighboring pixels until the target image is recreated or the iteration limit is reached.

The app uses a tkinter GUI to display the target/current images as well as display settings. The display of the current image updates as the search algorithm works the problem.

The intention of this project is to explore how search algorithms respond to the challenge of larger search and action spaces as well as make attempts at optimizing the search algorithms for better runtime performance for this specific problem as traditional implementations may not be feasible to run on such a problem. 

## Setup
Requirements:
- Python 3.10+ (not a fossil install)
- Pillow (```pip install Pillow```)
- Matplotlib (```pip install matplotlib```)


## Running the application
### Starting
Run the main application file (shocker)
```python main.py```

### Using
1. Load image using the giant "load image" button. It is recommended to use a small image (personally tested using 25x25 or smaller) to start. I have included a couple of low res images in /images/ for testing purposes. There are also much larger images of Jack Black available for testing on much larger images (don't question our image choices)
2. Scramble the current image by entering your scramble iterations and using the "Scramble" button. If using a set seed, ensure this is typed in the "Seed" box before clicking scramble. If not using a seed, leaving the box blank is sufficient.
- Alternatively, you can select to load an arbitrary source image. The scramble items are then replaced with a source upload. 
3. Select algorithm by clicking on the dropdown menu (random search default). Random search abides by the same random seed that the scramble does.
4. Set iterations and optionally the seed by changing the numbers in the boxes labeled "Iterations" and "Seed" respectively.
5. Run the search by clicking the giant "run search" button
6. You can view the current state on the right side being manipulated in real time
7. You may use the stop button to stop the search at any time.  
8. If you really want to, you can save the pixel data after the search has run.

## How it works

### File Overview

main.py:
- Contains the main application logic and the GUI setup for the problem. It also handles user interactions and controls the main loop for the algorithms.

image_problem.py:
- Defines the ImageProblem class with many functions necessary for the algorithms to interface with. The implementation is unique to this problem and does not follow the implementation from our labs. This means adding algorithms are not quite drag and drop.

searches/:
- Contains the search algorithms implementations and their registration.
__init__.py: Handles the registration of search algorithms and provides a central point to access them.

random_search.py: 
- Implements a random search

beam_search.py: 
- Implements a random beam search that creates successors by randomly sampling actions from the current state. The top k states from that layer are kept.

genetic_algorithm.py: 
- Implements a progressive genetic algorithm that maintains an population of action sequences that grow over time. Uses tournament selection, multi-point crossover, and mutation.

hill_climbing.py:
- Implements a modified hill climbing algorithm that makes use of a delta value and cache for faster evaluations. Chooses the next state that reduces the error the most.

simulated_annealing.py:
- Implements a simulated annealing algorithm that may accept worse states given their score and temperature. It has not been properly tuned and has been mostly neglected (poor simmulated annealing D:)

images/:
- Contains some example images we've added (don't judge our image choices)

### Obtaining Results

When running the application you can observe the progress of the search algorithms as they attempt to turn the current image into the target image. You see the displayed error score update to reflect the current state's error relative to the target image. This error is MAE. At the end of the algorithm (runs out of iterations or stops), the final state and it's error score can be seen in the GUI. Additionally, a graph of the error over time is displayed to better visualize the algorithm's progress. This graph can be optionally saved to `out/` as a png if the toggle in the GUI is enabled. 

For re-obtaining the results demonstrated in the presentation use the Obama image with a scramble iterations of 1000 and simply set the seed to 42.
![](images/pointing_soyjack.png)

### Image Representation
Input images are converted into a 1D list of RGB tuples. Each pixel is represented as ```(red,green,blue)``` as is standard in RGB (which stands for Red, Green Blue btw).

Although stored as a list, the pixel tuples retain their original 2D arrangement via indices and math thereof. The relationship between a pixel's coordinates and its list index is described by the following conversions:

```index = y * width + x``` for (x,y) to index


```x = index % width``` for x coord from index

```y = index // width``` for y coord from index

These conversions are available as utility methods in the ImageProblem class.

### Search states and Actions
A search state represents the current arrangement of pixels. The problem provides several operations related to this:
```swap()``` exchanges two orthogonally adjacent pixels
```neighbors()``` generates all states reachable through one adjacent pixel swap
```scramble()``` randomly shuffles the target image IOT produce an initial state

### Search Algorithms
Search algorithms are implemented separately from the GUI ad are registered in SEARCHES. This allows new algorithms to be added without modifying the main app. See ```/searches/__init__.py``` for the registry.

Each algorithm receives the image problem, initial state, iteration limit, and the random seed (pass None if not using one). Algorithms use generators to yield intermediate scores/states to allow for live visualization in the GUI.

### Heuristic
The ImageProblem class provides a heuristic function. This function calculates an error score based on MAE. There is a cheaper alternative that uses a delta score when available. 

### Saving Data
I had a though that it might be useful to save the states for inspection at some point. The application can therefore save the current problem as as JSON containing:
- Image height/width
- Image colors (as RGB)
- Target pixel data
- Current pixel arrangement

### Extending the project
New search algorithms can be added by:
1. Creating a new python file in the /searches directory
2. Implementing an algorithm that accepts thee problem initial state, iteration limit, and the random seed
3. Yielding intermediate states and the scores of those states
4. Importing the algorithm into the __init__.py file in the searches dir
5. adding it to the SEARCHES dictionary

The GUI will automatically make the registered algs available in the dropdown menu