"""
Main driver for the application. Holds a lot of rendering logic and user interface setup.
Also contains the main logic and looping for actually running the algorithms and updating the UI.
It aint pretty, but it gets the job done. 

I also de-"Litterally"d the docstrings because they were "Literally" going to make me insane. 
"""
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk


from image_problem import ImageProblem
from searches import SEARCHES

import os
from datetime import datetime
import matplotlib.pyplot as plt


class ImageSearchApp:
    """
    Main application class for the image search tool.
    Handles UI setup, image loading, scrambling, and running search algorithms.
    """
    def __init__(self, root):
        """Initializes the application. Contains some UI setup and state stuff"""
        self.root = root
        self.root.title("Pixel Swap Search")
        self.root.geometry("1200x620")
        self.root.minsize(600, 450)

        # search stuff
        self.search_generator = None
        self.search_step_count = 0
        self.search_limit = 0

        # images
        self.problem = None
        self.current_state = None
        self.preview_image = None
        self.target_preview = None

        # search setting(s)
        self.iterations = tk.IntVar(value=1000) # No clue what this should be for other algs but its a number
        self.seed = tk.StringVar(value="")

        # Scramble settings
        self.scramble_iterations = tk.IntVar(value=1000)

        # graph stuff
        self.difference_scores = []
        self.save_graph_var = tk.BooleanVar(value=False)

        # Source toggle
        self.use_source_image = tk.BooleanVar(value=False)

        self._build_ui()

    def load_image(self):
        """Loads an image, wild, I know."""
        path = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg"), ("All files", "*.*")])
        if not path:
            return
        try:
            image = Image.open(path).convert("RGB")
            self.problem = ImageProblem(image)
            self.current_state = self.problem.target_state.copy()
            self._resize_images()

            self.status.config(text=f"Loaded {image.width} x {image.height} image ({self.problem.pixel_count} pixels)")
        except Exception as exc:
            messagebox.showerror("Load failed", str(exc))

    def load_source_image(self):
        """Loads an arbitrary source image."""
        if self.problem is None:
            messagebox.showinfo("No target image", "Load a target image first.")
            return
        path = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg"), ("All files", "*.*")])
        if not path:
            return
        try:
            image = Image.open(path).convert("RGB")

            image = image.resize((self.problem.width, self.problem.height))
            self.current_state = list(image.convert("RGB").getdata())
            self._resize_images()
            self.status.config(text=f"Loaded source image {image.width} x {image.height}")
        except Exception as exc:
            messagebox.showerror("Load failed", str(exc))
    
    def toggle_mode(self):
        """Toggles the use of the source image vs scrambling"""
        self.use_source_image.set(not self.use_source_image.get())
        self._update_source_controls()
 
    def scramble(self):
        """Scrambles the current image using an optional seed."""
        if self.problem is None:
            messagebox.showinfo("No image", "You should try loading an image")
            return
        try:
            seed = int(self.seed.get()) if self.seed.get().strip() else None
            self.current_state = self.problem.scramble(seed=seed, iterations=self.scramble_iterations.get())
            self._resize_images()
            score = self.problem.heuristic(self.current_state)
            self.status.config(text=f"Image scrambled. Difference score: {score:,}")
        except ValueError:
            messagebox.showerror("Invalid seed", "Seed must be an integer or left blank.")

    def run_search(self):
        """Runs the selected search algorithm."""
        if self.problem is None or self.current_state is None:
            messagebox.showinfo("No image", "Try loading and scrambling an image first.")
            return
        if self.search_generator is not None:
            messagebox.showinfo("Search running", "A search is already running.")
            return
        
        try:
            iterations = self.iterations.get()
            if iterations < 1:
                raise ValueError("Iterations must be positive.")

            algorithm = SEARCHES[self.search_name.get()]
            seed = int(self.seed.get()) if self.seed.get().strip() else None
            self.search_generator = algorithm(self.problem, self.current_state, iterations, seed=seed)
            self.search_step_count = 0
            self.search_limit = iterations
            self.difference_scores = []
            self.status.config(text="Search running...")
            self.root.after(1, self._search_step)
        except Exception as exc:
            messagebox.showerror("Search failed", str(exc))

    def save_data(self):
        """
        Saves the pixel data to a JSON file.
        
        Bro has this ever even been used?
        """
        if self.problem is None or self.current_state is None:
            messagebox.showinfo("No image", "You should try loading an image")
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")],
            initialfile="pixel_problem.json"
        )

        if not path:
            return

        try:
            self.problem.save_json(path, self.current_state)
            self.status.config(text=f"Saved pixel data to {path}")

        except Exception as exc:
            messagebox.showerror("Save failed", str(exc))

    def reset(self):
        """
        Resets the current image to the target image. Also stops current search.
        
        Maybe a little bit redundant, but I figure its good to have to make it easier
        to visually see what we are trying to do during the demo.
        """
        if self.problem is None:
            messagebox.showinfo("No image", "You should try loading an image")
            return
        self.stop_search()
        self.current_state = self.problem.target_state
        self.status.config(text=f"Image reset to target")
        self._resize_images()
            
    def _build_ui(self):
        """
        Builds the user interface. It looks like a lot, but it's just arrangement and boring stuff
        """
        
        controls = tk.Frame(self.root, padx=12, pady=8)
        controls.pack(fill="x")

        self._button(controls, "Load image", self.load_image, side="left", padx=6)

        self.scramble_controls_frame = tk.Frame(controls)
        self.scramble_controls_frame.pack(side="right")
        tk.Entry(self.scramble_controls_frame, textvariable=self.scramble_iterations, width=10).pack(side="right", padx=6)
        tk.Label(self.scramble_controls_frame, text="Scramble Iterations:").pack(side="right")
        self._button(self.scramble_controls_frame, "Scramble", self.scramble, side="right", padx=6)

        self.source_controls_frame = tk.Frame(controls)
        self.source_controls_frame.pack(side="right")
        self._button(self.source_controls_frame, "Upload", self.load_source_image, side="right", padx=6)

        self.search_name = tk.StringVar(value=next(iter(SEARCHES)))
        tk.OptionMenu(controls, self.search_name, *SEARCHES.keys()).pack(side="left")

        self._button(controls, "Run search", self.run_search, side="left", padx=6)
        self._button(controls, "Stop search", self.stop_search, side="left", padx=6)
        self._button(controls, "Save pixel data", self.save_data, side="left", padx=6)

        self._button(controls, "Reset", self.reset, side="left", padx=6)
        
        tk.Label(controls, text="Source Mode:").pack(side="left", padx=6)
        tk.Radiobutton(controls, text="Scramble", variable=self.use_source_image, value=False, command=self._update_source_controls).pack(side="left", padx=4)
        tk.Radiobutton(controls, text="Upload", variable=self.use_source_image, value=True, command=self._update_source_controls).pack(side="left", padx=4)
        settings = tk.Frame(self.root, padx=12, pady=4)
        settings.pack(fill="x")

        tk.Label(settings, text="Iterations:").pack(side="left")
        tk.Entry(settings, textvariable=self.iterations, width=10).pack(side="left", padx=6)

        tk.Label(settings, text="Seed:").pack(side="left")
        tk.Entry(settings, textvariable=self.seed, width=10).pack(side="left", padx=6)

        tk.Checkbutton(settings, text="Save graph to out/", variable=self.save_graph_var).pack(side="left", padx=12)

        self.status = tk.Label(self.root, text="No image loaded.",anchor="w", padx=12, pady=8)
        self.status.pack(fill="x")

        images_frame = tk.Frame(self.root, padx=12, pady=12)
        images_frame.pack(fill="both", expand=True)

        self.target_label = self._create_image_frame(images_frame, "Target Image", "No target image", (0, 6))
        self.image_label = self._create_image_frame(images_frame, "Current Image", "No current image", (6, 0))

        self.target_label.bind("<Configure>", self._resize_images)
        self.image_label.bind("<Configure>", self._resize_images)

        self._update_source_controls()

    def _button(self, parent, text, command, **kwargs):
        """
        Helper for creating a button and packing it into the parent frame.
        I did give Gavin crap for making this as it literally ends up being:
        self._button(parent, text, command, **kwargs)
        vs
        tk.Button(parent, text=text, command=command).pack(**kwargs)

        MASSIVE time save, I know
        """
        tk.Button(parent, text=text, command=command).pack(**kwargs)

    def _create_image_frame(self, parent, title, placeholder, padding):
        """Helper for creating an image display frame."""
        frame = tk.LabelFrame(parent, text=title, padx=8, pady=8)
        frame.pack(side="left", fill="both", expand=True, padx=padding)

        label = tk.Label(frame, text=placeholder, bg="#eeeeee", fg="#555555")
        label.pack(fill="both", expand=True)

        return label

    def _show_image(self, state, label, attribute):
        """Displays an image and resizes it to fit its frame."""
        if self.problem is None or state is None:
            return

        width, height = label.winfo_width(), label.winfo_height()

        if width <= 1 or height <= 1:
            return

        image = self.problem.state_to_image(state)
        scale = min(width / image.width, height / image.height)
        size = (max(1, int(image.width * scale)), max(1, int(image.height * scale)))

        preview = ImageTk.PhotoImage(image.resize(size, Image.Resampling.NEAREST))

        setattr(self, attribute, preview)
        label.config(image=preview)

    def _resize_images(self, event=None):
        """Refreshes both displayed images."""
        if self.problem is None:
            return

        self._show_image(self.problem.target_state, self.target_label, "target_preview")
        self._show_image(self.current_state, self.image_label, "preview_image")

    def _search_step(self):
        """
        Advances the search by one step. 
        I noticed some particularly quick algorithms actually slow down from 
        reloading the image every time so I do have a section in there to skip some iterations,
        though for most algorithms it doesn't matter much
        """
        if self.search_generator is None:
            return
        try:
            state, score = next(self.search_generator)
            self.current_state = state
            self.search_step_count += 1
            self.difference_scores.append(score)

            # Resizing images every step can slow performance of search algorithms.
            # Uncommenting the below code and commenting out the original resize call
            # may give a good performance boost

            # if self.search_step_count % 100 == 0:
            #     self._resize_images()

            self._resize_images()
            self.status.config(
                text=f"{self.search_name.get()} running... Step: "
                    f"{self.search_step_count:,} / {self.search_limit:,} | Difference: {score:,}"
            )

            self.root.after(1, self._search_step)
        except StopIteration:
            self._finish_search()
        except Exception as exc:
            self.search_generator = None
            messagebox.showerror("Search failed", str(exc))

    def _update_source_controls(self):
        """Shows/hides scramble controls for source controls"""
        if self.use_source_image.get():
            self.scramble_controls_frame.pack_forget()
            self.source_controls_frame.pack(fill="x")
        else:
            self.source_controls_frame.pack_forget()
            self.scramble_controls_frame.pack(fill="x")
           
    def _finish_search(self):
        """Handles search completion."""
        self.search_generator = None
        score = self.problem.heuristic(self.current_state)
        self._resize_images()
        self.status.config(text=f"{self.search_name.get()} finished. Difference score: {score:,}")
        self.save_graph()

    def save_graph(self):
        """Generates and optionally saves a difference graph"""
        if not self.difference_scores:
            return

        plt.figure(figsize=(10, 5))

        plt.plot(
            range(1, len(self.difference_scores) + 1),
            self.difference_scores,
            label="Difference Score"
        )
        plt.ylim(0, max(self.difference_scores))
        plt.xlabel("Search Step")
        plt.ylabel("Difference Score")
        plt.title(f"{self.search_name.get()} - Difference score per step")
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()

        if self.save_graph_var.get():
            os.makedirs("out", exist_ok=True)

            timestamp = datetime.now().strftime("%d-%m-%Y-%H-%M-%S")
            filename = f"{self.search_name.get()}-{timestamp}.png"
            path = os.path.join("out", filename)

            plt.savefig(path, dpi=150)
            self.status.config(text=f"Search finished. Graph saved to {path}")

        plt.show()
        plt.close()

    def stop_search(self):
        """Stops the currently running search."""
        if self.search_generator is None:
            return

        self.search_generator.close()
        self.search_generator = None
        self._resize_images()

        self.status.config(
            text=f"{self.search_name.get()} stopped at step "
                f"{self.search_step_count:,} / {self.search_limit:,}"
        )

        self.save_graph()

if __name__ == "__main__":
    root = tk.Tk()
    ImageSearchApp(root)
    root.mainloop()
