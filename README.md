# Pixel Swapping
A python application that uses search algoorithms to reconstruct scrambled images by rearranging their pixels.

## Overview
Pixel Swapping models image reconstruction as a search problem

An image is represented as a collection of RGB tuples arranged in a grid (an image, crazy!). The original image serves as the target state, while a scrambled version serves as an initial state. Search algorithms attempt to transform the scrambled image back into the OG by performing neighboring pixel swaps. In other words, the algorithms swap pixels with neighboring pixels until the target image is recreated or the iteration limit is reached.

The app uses a tkinter GUI to display the target/current images as well as display settings. The display of the current image updates as the search algorithm works the problem.

## Setup
Requirements:
- Python 3.10+ (not a fossil install)
- Pillow (```pip install Pillow```)

## Running the application
### Starting
Run the main application file (shocker)
```python main.py```

### Using
1. Load image using the giant "load image" button. It is recommended to use a small image (personally tested using 25x25 or smaller) to start. I have included a couple of low res images in /images/ for testing purposes.
2. Scramble the current image using the giant "Scramble" button. If using a random seed, ensure this is typed in the giant "Seed" box before clicking scramble. If not using a seed, leaving the box blank is sufficient.
3. Select algorithm by clicking on the dropdown menu (random search default). Random search abides by the same random seed that the scramble does.
4. Set iterations and optionally the seed by changing the numbers in the boxes labeled "Iterations" and "Seed" respectively.
5. Run the search by clicking the giant "run search" button
6. If you really want to, you can save the pixel data after the search has run.

## How it works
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
The ImageProblem class provides a heuristic function. This function is not implemented. It returns 0 :)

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