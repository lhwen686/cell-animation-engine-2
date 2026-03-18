"""
quickstart_scene.py
------------------
Minimal beginner-friendly scene that uses only the public cell API.
"""

from manim import *

from cell_primitives import BiologicalCell
from receptor_ligand import PD1


class QuickstartBiologicalCellScene(Scene):
    def construct(self):
        cell = BiologicalCell(
            radius=1.6,
            amplitude=0.10,
            wave_number=6,
            omega=2.4,
            fill_color=TEAL_B,
            fill_opacity=0.60,
            stroke_color=TEAL_A,
            stroke_width=2.5,
        )
        receptor = PD1()
        cell.add_receptor(receptor, angle=PI / 5)

        label = Text("BiologicalCell + PD-1", font_size=28, color=WHITE)
        label.add_updater(
            lambda m, dt: m.move_to(cell.get_label_anchor(DOWN, padding=0.6))
        )

        self.add(cell, label)
        cell.enable_oscillation()

        self.play(FadeIn(cell), FadeIn(label), run_time=1.0)
        self.play(cell.animate.shift(LEFT * 2.0), run_time=2.0)
        self.play(cell.animate.shift(RIGHT * 4.0), run_time=3.0)
        self.wait(1.0)
