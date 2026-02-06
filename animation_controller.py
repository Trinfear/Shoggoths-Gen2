#!python3

'''
animations controller
us like tkinter or something...
    idk if tkinter works for this
basically just a custom veado

have like 3 jpgs
    Close mouth, open mouth, monster

add in subtitles
    - for now just have a running window of like 5-10 words?
    - every n seconds, remove the first word and add a new one to the end?
        base this off how fast humans speak or w/e?


simple controller:
    intake text
    iterate through text, word by word
    every n seconds, update the subtitle window
    while subtitle window is open, use open mouth image, and a shake animation?


    at random intervals, do a monster animation
        transform into shoggoth for a second or two then back to normal

'''


import tkinter as tk
from PIL import Image, ImageTk
import random
import time

# ---------------- CONFIG ----------------
WORDS_PER_WINDOW = 6
WORD_INTERVAL_MS = 450   # ~170 wpm
SHAKE_PIXELS = 12
MONSTER_CHANCE = 0.02    # per tick
MONSTER_DURATION_MS = 1200
# ----------------------------------------

class Animator:
    def __init__(self):

        self.root = tk.Tk()
        self.root.title("Agent Animation")
        self.root.geometry("400x500")

        # Load images
        self.img_closed = self.load_img("assets/mouth_closed.png")
        self.img_open = self.load_img("assets/mouth_open.png")
        self.img_monster = self.load_img("assets/monster.png")

        self.current_img = self.img_closed

        # Canvas
        self.canvas = tk.Canvas(self.root, width=400, height=400, bg="black")
        self.canvas.pack()

        self.image_id = self.canvas.create_image(200, 180, image=self.current_img)

        self.subtitle_text = self.canvas.create_text(
            200, 350,
            text="",
            fill="white",
            font=("Helvetica", 18),
            width=360
        )

    def load_img(self, path):
        img = Image.open(path).resize((300, 300))
        return ImageTk.PhotoImage(img)
    
    def read_text(self, text):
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
            if len(current_text) > WORDS_PER_WINDOW:
                current_text.pop(0)
            
            subtitle = ' '.join(current_text)
            self.canvas.itemconfig(self.subtitle_text, text=subtitle)
            self.root.update()

            monster_check = random.random()
            if monster_check < MONSTER_CHANCE:
                self.current_img = self.img_monster
                self.canvas.itemconfig(self.image_id, image=self.current_img)
            else:
                self.current_img = self.img_open
                self.canvas.itemconfig(self.image_id, image=self.current_img)

            time.sleep(WORD_INTERVAL_MS / 1000.0)




        self.current_img = self.img_closed
        self.canvas.itemconfig(self.image_id, image=self.current_img)



    
if __name__ == "__main__":
    sample_text = (
        "This is a prototype shoggoth animation controller that speaks "
        "word by word and occasionally reveals its true form."
    )

    animator = Animator()
    animator.read_text(sample_text)
    

