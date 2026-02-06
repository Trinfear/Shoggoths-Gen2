import tkinter as tk
from tkinter import scrolledtext
import whisper
import random
import time
from PIL import Image, ImageTk


class ChatBox:
    def __init__(self, controller):
        self.controller = controller

        self.root = tk.Tk()
        self.root.title("Agent Chat")
        self.root.geometry("400x900")
        # animation settings
        self.using_animations = True
        self.words_per_window = 6
        self.word_interval_ms = 450
        self.shake_pixels = 12
        self.monster_chance = 0.02
        self.monster_duration_ms = 1200

        # Load images for animations
        self.img_closed = self.load_img("assets/mouth_closed.png")
        self.img_open = self.load_img("assets/mouth_open.png")
        self.img_monster = self.load_img("assets/monster.png")

        # Top canvas for images/subtitles (separate from chat display)
        self.canvas = tk.Canvas(self.root, width=400, height=220, bg="black")
        self.canvas.pack(fill=tk.X, padx=10, pady=(10, 0))
        # place initial image and subtitle
        self.current_img = self.img_closed
        self.image_id = self.canvas.create_image(200, 90, image=self.current_img)
        # keep reference to avoid GC
        self.canvas._current_image = self.current_img
        self.subtitle_text = self.canvas.create_text(
            200, 180,
            text="",
            fill="white",
            font=("Helvetica", 12),
            width=360
        )

        # Chat display
        self.display = scrolledtext.ScrolledText(
            self.root,
            wrap=tk.WORD,
            state="disabled"
        )
        self.display.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Input field
        self.entry = tk.Entry(self.root)
        self.entry.pack(fill=tk.X, padx=10, pady=(0, 10))
        self.entry.bind("<Return>", self.on_send)

        self.entry.focus()
    
    def load_img(self, path):
        img = Image.open(path).resize((300, 300))
        # attach PhotoImage to this ChatBox's root to avoid cross-root issues
        return ImageTk.PhotoImage(img, master=self.root)

    def on_send(self, event=None):
        text = self.entry.get().strip()
        if not text:
            return

        self.entry.delete(0, tk.END)
        self.add_message("You", text)

        try:
            response = self.controller.process_input(text)
            self.add_message("Celestial Ruination", response)

            if self.using_animations:
                self.animate_response(response)
        except Exception as e:
            self.add_message("Error", str(e))

    def add_message(self, sender, text):
        self.display.config(state="normal")
        self.display.insert(tk.END, f"{sender}: {text}\n\n")
        self.display.see(tk.END)
        self.display.config(state="disabled")
        
    def animate_response(self, text):
        # iterate through a window of words
        # window length is defined by WORDS_PER_WINDOW
        # while doing this, set image to mouth open
        # add in a constant minor shake animation
        # when you get to the final word, set image to mouth closed

        self.current_img = self.img_open
        self.canvas.itemconfig(self.image_id, image=self.current_img)

        words = text.split()
        current_text = []

        for word in words:
            current_text.append(word)
            if len(current_text) > self.words_per_window:
                current_text.pop(0)
            
            subtitle = ' '.join(current_text)
            self.canvas.itemconfig(self.subtitle_text, text=subtitle)
            self.root.update()

            monster_check = random.random()
            if monster_check < self.monster_chance:
                self.current_img = self.img_monster
                self.canvas.itemconfig(self.image_id, image=self.current_img)
            else:
                self.current_img = self.img_open
                self.canvas.itemconfig(self.image_id, image=self.current_img)

            time.sleep(self.word_interval_ms / 1000.0)




        self.current_img = self.img_closed
        self.canvas.itemconfig(self.image_id, image=self.current_img)

    def run(self):
        self.root.mainloop()