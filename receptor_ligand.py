"""
receptor_ligand.py
------------------
PD-L1 and PD-1 molecules with explicit membrane and binding anchors.

The shapes are defined in local coordinates with the extracellular end
pointing to +x. Legacy helper `mount_on_membrane()` remains available for
backward compatibility, while new code should prefer `cell.add_receptor(...)`.
"""

from manim import *
import numpy as np


# -- PD-L1: key/tab (head to +x) ---------------------------------
_PDL1_VERTICES = [
    [-0.22, -0.10, 0],
    [0.00, -0.10, 0],
    [0.00, -0.22, 0],
    [0.28, -0.22, 0],
    [0.32, -0.18, 0],
    [0.34, 0.00, 0],
    [0.32, 0.18, 0],
    [0.28, 0.22, 0],
    [0.00, 0.22, 0],
    [0.00, 0.10, 0],
    [-0.22, 0.10, 0],
]
_PDL1_MEMBRANE_ANCHOR = np.array([-0.22, 0.0, 0.0])
_PDL1_BINDING_ANCHOR = np.array([0.34, 0.0, 0.0])

# -- PD-1: lock/notch (notch opens to +x, tail points to -x) -----
_PD1_VERTICES = [
    [-0.22, -0.32, 0],
    [-0.22, 0.32, 0],
    [0.12, 0.32, 0],
    [0.16, 0.28, 0],
    [0.18, 0.22, 0],
    [0.02, 0.22, 0],
    [0.02, -0.22, 0],
    [0.18, -0.22, 0],
    [0.16, -0.28, 0],
    [0.12, -0.32, 0],
]
_PD1_MEMBRANE_ANCHOR = np.array([-0.22, 0.0, 0.0])
_PD1_BINDING_ANCHOR = np.array([0.04, 0.0, 0.0])
_PD1_INTRACELLULAR_ANCHOR = np.array([-0.30, 0.0, 0.0])


def _rotation_matrix(angle: float) -> np.ndarray:
    c = np.cos(angle)
    s = np.sin(angle)
    return np.array(
        [
            [c, -s, 0.0],
            [s, c, 0.0],
            [0.0, 0.0, 1.0],
        ]
    )


class MembraneAnchoredMolecule(VGroup):
    def __init__(
        self,
        vertices,
        label_text,
        fill_color,
        stroke_color,
        label_color,
        membrane_anchor,
        binding_anchor,
        intracellular_anchor=None,
        label_offset=None,
        label_outline_color=BLACK,
        label_outline_width=2.5,
        label_width_ratio=0.8,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.body = Polygon(
            *[np.array(v, dtype=float) for v in vertices],
            fill_color=fill_color,
            fill_opacity=0.85,
            stroke_color=stroke_color,
            stroke_width=2.0,
        )
        self.label = Text(label_text, font_size=14, color=label_color, weight=BOLD)
        self.label.scale_to_fit_width(self.body.width * label_width_ratio)
        self.label.set_stroke(
            color=label_outline_color,
            width=label_outline_width,
            background=True,
        )
        self.body.set_z_index(1)
        self.label.set_z_index(2)
        self.add(self.body, self.label)

        self._base_body_points = self.body.points.copy()
        self._body_center_local = self.body.get_center().copy()
        self._label_offset_local = (
            np.zeros(3)
            if label_offset is None
            else np.array(label_offset, dtype=float)
        )
        self._membrane_anchor_local = np.array(membrane_anchor, dtype=float)
        self._binding_anchor_local = np.array(binding_anchor, dtype=float)
        self._intracellular_anchor_local = (
            None
            if intracellular_anchor is None
            else np.array(intracellular_anchor, dtype=float)
        )
        self._angle = 0.0
        self._translation = np.zeros(3)
        self.set_pose(self._membrane_anchor_local.copy(), angle=0.0)

    @property
    def extracellular_length(self) -> float:
        return float(
            np.linalg.norm(self._binding_anchor_local - self._membrane_anchor_local)
        )

    def set_pose(self, membrane_anchor, angle: float):
        rotation = _rotation_matrix(angle)
        self._angle = angle
        self._translation = np.array(membrane_anchor, dtype=float) - (
            rotation @ self._membrane_anchor_local
        )
        self.body.points[:] = self._base_body_points @ rotation.T + self._translation
        label_local = self._body_center_local + self._label_offset_local
        self.label.move_to(rotation @ label_local + self._translation)
        return self

    def _world_point(self, local_point: np.ndarray) -> np.ndarray:
        rotation = _rotation_matrix(self._angle)
        return rotation @ local_point + self._translation

    def get_membrane_anchor(self) -> np.ndarray:
        return self._world_point(self._membrane_anchor_local)

    def get_binding_anchor(self) -> np.ndarray:
        return self._world_point(self._binding_anchor_local)

    def get_intracellular_anchor(self) -> np.ndarray:
        if self._intracellular_anchor_local is None:
            return self.get_membrane_anchor()
        return self._world_point(self._intracellular_anchor_local)


class PDL1(MembraneAnchoredMolecule):
    """PD-L1 ligand with a membrane base and extracellular binding tip."""

    def __init__(self, **kwargs):
        super().__init__(
            vertices=_PDL1_VERTICES,
            label_text="PD-L1",
            fill_color="#FDD835",
            stroke_color="#F9A825",
            label_color=BLACK,
            membrane_anchor=_PDL1_MEMBRANE_ANCHOR,
            binding_anchor=_PDL1_BINDING_ANCHOR,
            label_offset=np.array([-0.10, 0.0, 0.0]),
            label_outline_color="#FFF8E1",
            label_outline_width=1.6,
            label_width_ratio=0.72,
            **kwargs,
        )


class PD1(MembraneAnchoredMolecule):
    """PD-1 receptor with an extracellular notch and intracellular tail."""

    def __init__(self, **kwargs):
        super().__init__(
            vertices=_PD1_VERTICES,
            label_text="PD-1",
            fill_color="#42A5F5",
            stroke_color="#1565C0",
            label_color=WHITE,
            membrane_anchor=_PD1_MEMBRANE_ANCHOR,
            binding_anchor=_PD1_BINDING_ANCHOR,
            intracellular_anchor=_PD1_INTRACELLULAR_ANCHOR,
            label_offset=np.array([-0.11, 0.0, 0.0]),
            label_outline_color="#0D47A1",
            label_outline_width=1.8,
            label_width_ratio=0.64,
            **kwargs,
        )


def mount_on_membrane(mol, cell, angle: float):
    """Compatibility wrapper for legacy scenes.

    Supported for backward compatibility. New code should prefer
    `cell.add_receptor(...)`. This wrapper preserves the legacy visual behavior
    where the molecule keeps the raw membrane angle instead of following the
    local outward membrane normal, and it does not rely on the cell owning the
    molecule in the scene graph.
    """

    mol.clear_updaters()
    mounted = cell.add_receptor(
        mol,
        angle=angle,
        follow_membrane_normal=False,
        orientation_offset=0.0,
    )
    if hasattr(cell, "receptor_layer") and mol in cell.receptor_layer.submobjects:
        cell.receptor_layer.remove(mol)
    return mounted
