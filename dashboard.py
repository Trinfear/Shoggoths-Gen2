import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
from collections import defaultdict


class Dashboard:
    def __init__(self):
        # ---- CRITICAL: interactive mode ----
        plt.ion()

        self.emotion_history = defaultdict(list)
        self.timestamps = []

        # ---- persistent figure + axes ----
        self.fig = plt.figure(figsize=(14, 8))
        self.ax_emotions = self.fig.add_subplot(2, 2, 1)
        self.ax_trends = self.fig.add_subplot(2, 2, 2)
        self.ax_mental = self.fig.add_subplot(2, 1, 2)

        self.fig.suptitle("Agent Dashboard", fontsize=16, fontweight="bold")

        self.fig.show()
        self.fig.canvas.draw()

    def update(self, internal_state, world_state=None, output_text=None):
        """
        Call this once per agent turn.
        """

        # ---- clear axes (NOT figure) ----
        self.ax_emotions.clear()
        self.ax_trends.clear()
        self.ax_mental.clear()

        # =============================
        # EMOTION BAR CHART
        # =============================
        emotions = internal_state.emotions
        if emotions:
            for emotion, value in emotions.items():
                self.emotion_history[emotion].append(value)
            
            names = list(emotions.keys())
            values = list(emotions.values())

            self.ax_emotions.bar(names, values)
            self.ax_emotions.set_ylim(0, 1)
            self.ax_emotions.set_title("Current Emotions")

        # =============================
        # EMOTION TRENDS
        # =============================
        for emotion, values in self.emotion_history.items():
            self.ax_trends.plot(values, label=emotion)

        self.ax_trends.set_title("Emotion Trends Over Time")
        self.ax_trends.legend(loc="upper left")

        # =============================
        # MENTAL STATE TEXT
        # =============================
        mental_text = ""

        thoughts = internal_state.thoughts

        if thoughts:
            mental_text += "THOUGHTS:\n"
            for t in thoughts:
                mental_text += f"- {t}\n"

        goals = internal_state.goals
        if goals:
            mental_text += "\nGOALS:\n"
            for g in goals:
                mental_text += f"- {g}\n"

        plans = internal_state.plans

        if plans:
            mental_text += "\nPLANS:\n"
            for p in plans:
                mental_text += f"- {p}\n"

        memories = internal_state.memories

        if memories:
            mental_text += "\nMEMORIES:\n"
            for m in memories:
                mental_text += f"- {m}\n"

        self.ax_mental.text(
            0.01, 0.99,
            mental_text,
            transform=self.ax_mental.transAxes,
            verticalalignment="top",
            fontfamily="monospace",
            fontsize=9,
        )

        self.ax_mental.set_title("Mental State")
        self.ax_mental.axis("off")

        # ---- redraw (NON-BLOCKING) ----
        self.fig.canvas.draw()
        self.fig.canvas.flush_events()
        plt.pause(0.001)