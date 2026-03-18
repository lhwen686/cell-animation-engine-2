"""
pd1_pdl1_scene.py - Master Scene: PD-1/PD-L1 Immune Escape
-----------------------------------------------------------
Single MovingCameraScene. All four acts share the SAME cell / receptor
instances with no re-instantiation and no state discontinuity.

Render:  manim -qm pd1_pdl1_scene.py PD1PDL1Scene
Manim CE, 2-D, Cairo renderer.
"""

from manim import *
import numpy as np
from cell_primitives import TumorCell, TCell
from receptor_ligand import PDL1, PD1


class PD1PDL1Scene(MovingCameraScene):
    def construct(self):
        # -- shared instances (full lifecycle) --------------------
        tumor = TumorCell()
        tcell = TCell()
        pdl1 = PDL1()
        pd1 = PD1()

        # initial positions
        tumor.shift(LEFT * 4.5)
        tcell.shift(RIGHT * 4.5)

        # mount receptors on the cells using the public cell API
        tumor.add_receptor(pdl1, angle=0.0, follow_membrane_normal=False)
        tcell.add_receptor(pd1, angle=PI, follow_membrane_normal=False)

        binding_gap = ValueTracker(
            pd1.get_binding_anchor()[0] - pdl1.get_binding_anchor()[0]
        )
        synapse_center = 0.5 * (pdl1.get_binding_anchor() + pd1.get_binding_anchor())

        def update_cell_center(cell, angle, membrane_target):
            direction = np.array([np.cos(angle), np.sin(angle), 0.0])
            center_target = membrane_target - direction * cell.get_membrane_radius(angle)
            cell.move_to(center_target)

        def update_tumor(cell, dt):
            half_gap = binding_gap.get_value() / 2.0
            binding_target = synapse_center + LEFT * half_gap
            membrane_target = binding_target - RIGHT * pdl1.extracellular_length
            update_cell_center(cell, 0.0, membrane_target)

        def update_tcell(cell, dt):
            half_gap = binding_gap.get_value() / 2.0
            binding_target = synapse_center + RIGHT * half_gap
            membrane_target = binding_target + RIGHT * pd1.extracellular_length
            update_cell_center(cell, PI, membrane_target)

        tumor.add_updater(update_tumor)
        tcell.add_updater(update_tcell)
        update_tumor(tumor, 0.0)
        update_tcell(tcell, 0.0)

        # labels
        t_label = Text("Tumor Cell", font_size=20, color="#EF9A9A")
        c_label = Text("CD8⁺ T-Cell", font_size=20, color=TEAL_A)
        t_label.add_updater(
            lambda m, dt: m.move_to(tumor.get_label_anchor(DOWN, padding=0.4))
        )
        c_label.add_updater(
            lambda m, dt: m.move_to(tcell.get_label_anchor(DOWN, padding=0.4))
        )

        # -- title card -------------------------------------------
        title = VGroup(
            Text("PD-1 / PD-L1 免疫逃逸机制", font_size=40, color=WHITE),
            Text("Immune Escape Mechanism", font_size=22, color=GREY_B),
        ).arrange(DOWN, buff=0.3)
        self.play(FadeIn(title, shift=UP * 0.3), run_time=1.2)
        self.wait(0.8)
        self.play(FadeOut(title), run_time=0.6)

        # -- add everything & start oscillation -------------------
        self.add(tumor, tcell, t_label, c_label)
        tumor.enable_oscillation()
        tcell.enable_oscillation()

        # ==================== ACT 1 - APPROACH ===================
        approach_gap = 0.30
        self.play(
            binding_gap.animate.set_value(approach_gap),
            rate_func=smooth,
            run_time=3.5,
        )
        self.wait(0.5)

        # ==================== ACT 2 - DOCKING ====================
        docking_pt = 0.5 * (pdl1.get_binding_anchor() + pd1.get_binding_anchor())
        self.play(
            self.camera.frame.animate.scale(0.45).move_to(docking_pt),
            FadeOut(t_label),
            FadeOut(c_label),
            rate_func=smooth,
            run_time=2,
        )

        self.play(
            binding_gap.animate.set_value(0.0),
            rate_func=smooth,
            run_time=2,
        )
        self.play(
            Indicate(VGroup(pdl1, pd1), color=YELLOW, scale_factor=1.1),
            run_time=0.6,
        )
        self.wait(0.3)

        # ================= ACT 3 - SIGNAL BLOCKADE ===============
        tail_anchor = pd1.get_intracellular_anchor()
        tcx = tcell.get_cell_center()[0]

        def signal_field(pos):
            x, y = pos[0], pos[1]
            tail = pd1.get_intracellular_anchor()
            tail_x = tail[0]
            tail_y = tail[1]
            tcell_center_x = tcell.get_cell_center()[0]
            dx = x - tail_x
            dy = y - tail_y
            envelope = np.exp(-dy**2 / 0.12 - np.clip(-dx, 0, None) ** 2 / 0.4)
            mask = 1.0 if tail_x <= x <= tcell_center_x + 0.4 else 0.0
            vx = 1.8 * envelope * mask
            vy = -0.25 * dy * envelope * mask
            return np.array([vx, vy, 0.0])

        stream = StreamLines(
            signal_field,
            x_range=[tail_anchor[0] - 0.08, tcx + 0.5, 0.12],
            y_range=[tail_anchor[1] - 0.5, tail_anchor[1] + 0.5, 0.10],
            stroke_width=2.0,
            max_anchors_per_line=18,
            padding=0.1,
            color=PURPLE_B,
            opacity=0.8,
        )
        self.add(stream)
        stream.start_animation(warm_up=True, flow_speed=1.5)
        self.wait(3.5)
        stream.end_animation()
        self.play(FadeOut(stream), run_time=0.8)

        # ==================== ACT 4 - T-CELL ANERGY ==============
        self.play(
            tcell.membrane.animate.set_fill(GREY_D, opacity=0.5).set_stroke(
                GREY_B, width=1.8
            ),
            tcell.nucleus.animate.set_fill(GREY_C),
            tcell.omega_tracker.animate.set_value(0.3),
            rate_func=smooth,
            run_time=3,
        )
        self.play(
            self.camera.frame.animate.scale(1 / 0.45).move_to(ORIGIN),
            rate_func=smooth,
            run_time=2,
        )

        label = Text(
            "T-Cell Anergy（T 细胞失能）",
            font_size=36,
            color=GREY_A,
        ).to_edge(DOWN, buff=0.5)
        self.play(Write(label), run_time=1.5)
        self.wait(1.5)

        # -- end card ---------------------------------------------
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=1.2)
        end = Text(
            "Immune Escape Complete",
            font_size=32,
            color=GREY_B,
            slant=ITALIC,
        )
        self.play(FadeIn(end), run_time=1)
        self.wait(1.5)
