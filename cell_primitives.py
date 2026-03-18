"""
cell_primitives.py
------------------
Reusable biological cell primitives for Manim Community Edition.
"""

from manim import *
import numpy as np


class BiologicalCell(VGroup):
    """
    Medical Entity:
        Generic membrane-bound biological cell rendered as a two-dimensional
        compartment for medical animation.

    Biological Role:
        Provides the common membrane, intracellular body, and receptor anchor
        behavior shared by immune cells, tumor cells, and other cellular actors.

    Mathematical Representation:
        The membrane is a closed parametric curve sampled from the polar model
        r(theta, t) = R + A * sin(k * theta - omega * t + phi).

    Animation Interpretation:
        The single sinusoidal term creates a breathing-like membrane undulation
        that suggests fluid mosaic behavior while keeping whole-cell translation
        compatible with standard Manim transforms.

    Parameters:
        radius, amplitude, wave_number, omega, phase_offset, fill_color,
        fill_opacity, stroke_color, stroke_width, membrane_samples,
        nucleus_scale, nucleus_fill_color, nucleus_fill_opacity.

    Limitations:
        This class is a 2-D visual abstraction. It does not simulate lipid
        diffusion, viscoelastic membrane mechanics, stochastic receptor motion,
        or volumetric cell biology.
    """

    def __init__(
        self,
        radius=1.5,
        amplitude=0.12,
        wave_number=7,
        omega=2.0,
        phase_offset=0.0,
        fill_color=BLUE,
        fill_opacity=0.55,
        stroke_color=WHITE,
        stroke_width=2.5,
        membrane_samples=160,
        nucleus_scale=0.22,
        nucleus_fill_color=None,
        nucleus_fill_opacity=0.85,
        **kwargs,
    ):
        super().__init__(**kwargs)
        if radius <= 0:
            raise ValueError("radius must be positive.")
        if abs(amplitude) >= radius:
            raise ValueError("abs(amplitude) must stay smaller than radius.")
        if wave_number < 1:
            raise ValueError("wave_number must be at least 1.")
        if membrane_samples < 24:
            raise ValueError("membrane_samples must be at least 24.")

        self._radius = float(radius)
        self._amplitude = float(amplitude)
        self._wave_number = int(wave_number)
        self._phase_offset = float(phase_offset)
        self._membrane_samples = int(membrane_samples)
        self._elapsed_time = 0.0
        self._theta_samples = np.linspace(
            0.0, TAU, self._membrane_samples, endpoint=False
        )
        self._oscillation_updater = None
        self._receptor_bindings = []

        self.omega_tracker = ValueTracker(float(omega))

        self.membrane = ParametricFunction(
            lambda theta: self._membrane_local_point(theta, time=0.0),
            t_range=[0.0, TAU],
        )
        self.membrane.set_fill(fill_color, opacity=fill_opacity)
        self.membrane.set_stroke(stroke_color, width=stroke_width)
        self.membrane.set_z_index(0)

        if nucleus_fill_color is None:
            nucleus_fill_color = interpolate_color(
                ManimColor(fill_color), WHITE, 0.35
            )

        self.nucleus = Circle(
            radius=self._radius * nucleus_scale,
            fill_color=nucleus_fill_color,
            fill_opacity=nucleus_fill_opacity,
            stroke_width=0,
        )
        self.nucleus.set_z_index(1)

        self.intracellular_layer = VGroup(self.nucleus)
        self.receptor_layer = VGroup()
        self.receptors = self.receptor_layer

        self.add(self.membrane, self.intracellular_layer, self.receptor_layer)
        self._refresh_membrane_geometry(center=np.array(ORIGIN, dtype=float))

    @property
    def radius(self):
        """Nominal radius of the medical cell model."""
        return self._radius

    @property
    def amplitude(self):
        """Amplitude of the membrane breathing waveform."""
        return self._amplitude

    @property
    def wave_number(self):
        """Spatial wave number of the membrane breathing waveform."""
        return self._wave_number

    def _current_time(self, time=None):
        return self._elapsed_time if time is None else float(time)

    def _membrane_radius(self, angle, time=None):
        current_time = self._current_time(time)
        omega = self.omega_tracker.get_value()
        return self._radius + self._amplitude * np.sin(
            self._wave_number * angle - omega * current_time + self._phase_offset
        )

    def _membrane_radius_derivative(self, angle, time=None):
        current_time = self._current_time(time)
        omega = self.omega_tracker.get_value()
        return self._amplitude * self._wave_number * np.cos(
            self._wave_number * angle - omega * current_time + self._phase_offset
        )

    def _membrane_local_point(self, angle, time=None):
        radius = self._membrane_radius(angle, time=time)
        return np.array(
            [radius * np.cos(angle), radius * np.sin(angle), 0.0],
            dtype=float,
        )

    def _sample_membrane_points(self, center, time=None):
        current_time = self._current_time(time)
        omega = self.omega_tracker.get_value()
        radii = self._radius + self._amplitude * np.sin(
            self._wave_number * self._theta_samples
            - omega * current_time
            + self._phase_offset
        )
        x_coords = center[0] + radii * np.cos(self._theta_samples)
        y_coords = center[1] + radii * np.sin(self._theta_samples)
        points = np.column_stack(
            (x_coords, y_coords, np.zeros_like(self._theta_samples))
        )
        return np.vstack((points, points[0]))

    def _refresh_membrane_geometry(self, center=None, time=None):
        if center is None:
            center = self.get_cell_center()
        membrane_points = self._sample_membrane_points(
            np.array(center, dtype=float), time=time
        )
        self.membrane.set_points_as_corners(membrane_points)
        self.membrane.make_smooth()
        self.membrane.close_path()
        self.nucleus.move_to(center)
        return self

    def _update_receptor_pose(self, binding):
        receptor = binding["receptor"]
        angle = binding["angle"]
        anchor = self.get_membrane_point(
            angle,
            radial_offset=binding["radial_offset"],
            tangential_offset=binding["tangential_offset"],
        )

        if binding["follow_membrane_normal"]:
            normal = self.get_membrane_normal(angle)
            pose_angle = (
                np.arctan2(normal[1], normal[0]) + binding["orientation_offset"]
            )
        else:
            pose_angle = angle + binding["orientation_offset"]

        if hasattr(receptor, "set_pose"):
            receptor.set_pose(anchor, pose_angle)
        else:
            receptor.move_to(anchor)
        return receptor

    def get_cell_center(self):
        """
        Medical Entity:
            Geometric center of a membrane-bound biological cell.

        Biological Role:
            Supplies a stable positional reference for intracellular organelles,
            labels, and membrane-anchored molecular actors.

        Mathematical Representation:
            Returns the centroid of the live membrane geometry in world space.

        Animation Interpretation:
            Separates whole-cell translation from local membrane deformation so
            scene-level motion can be choreographed independently.

        Parameters:
            None.

        Limitations:
            The returned center is geometric rather than mass-based and does not
            model intracellular crowding or nonuniform tissue forces.
        """

        if len(self.membrane.points) == 0:
            return self.nucleus.get_center()
        return self.membrane.get_center()

    def get_label_anchor(self, direction=DOWN, padding=0.4):
        """
        Medical Entity:
            Stable external label anchor for a membrane-bound biological cell.

        Biological Role:
            Provides a beginner-friendly placement target for text and markers
            that should remain visually attached to the cell without touching
            its membrane.

        Mathematical Representation:
            Normalizes the requested direction vector and offsets the cell center
            by the nominal cell radius plus the requested padding distance.

        Animation Interpretation:
            Keeps labels readable and stable while the membrane breathes, which
            avoids forcing scene authors to read private geometry fields.

        Parameters:
            direction is a world-space vector that points away from the cell.
            padding is an additional world-space offset beyond the nominal cell
            radius.

        Limitations:
            This helper uses the nominal radius for stable label placement and
            does not follow the instantaneous membrane undulation.
        """

        direction_vector = np.array(direction, dtype=float)
        if direction_vector.shape == (2,):
            direction_vector = np.array(
                [direction_vector[0], direction_vector[1], 0.0], dtype=float
            )
        norm = np.linalg.norm(direction_vector[:2])
        if norm < 1e-8:
            direction_vector = np.array(DOWN, dtype=float)
            norm = np.linalg.norm(direction_vector[:2])
        return self.get_cell_center() + direction_vector / norm * (
            self.radius + float(padding)
        )

    def enable_oscillation(self):
        """
        Medical Entity:
            Dynamic plasma membrane motion of a living biological cell.

        Biological Role:
            Starts the continuous surface undulation that keeps the cell visually
            alive during immune and tumor interaction sequences.

        Mathematical Representation:
            Advances the time variable t and resamples the closed membrane curve
            defined by r(theta, t) = R + A * sin(k * theta - omega * t + phi).

        Animation Interpretation:
            Activates a breathing-like membrane motion while preserving native
            Manim support for move_to, shift, and animate-based translations.

        Parameters:
            None.

        Limitations:
            Uses one deterministic sinusoidal mode and does not approximate
            thermal fluctuations, cytoskeletal coupling, or receptor diffusion.
        """

        if self._oscillation_updater is None:

            def _tick(membrane, dt):
                self._elapsed_time += dt
                self._refresh_membrane_geometry(center=membrane.get_center())

            self._oscillation_updater = _tick

        if self._oscillation_updater not in self.membrane.updaters:
            self.membrane.add_updater(self._oscillation_updater)
        return self

    def disable_oscillation(self):
        """
        Medical Entity:
            Plasma membrane motion state of a biological cell.

        Biological Role:
            Stops the continuous membrane undulation while leaving the cell and
            its anchored receptors available for translational scene choreography.

        Mathematical Representation:
            Removes the updater that advances the time-dependent sinusoidal
            membrane function.

        Animation Interpretation:
            Freezes the current membrane silhouette at its last sampled state.

        Parameters:
            None.

        Limitations:
            The membrane is paused rather than physically relaxed to an
            equilibrium shape derived from biomechanics.
        """

        if self._oscillation_updater is not None:
            self.membrane.remove_updater(self._oscillation_updater)
        return self

    def get_membrane_radius(self, angle, time=None):
        """
        Medical Entity:
            Radial distance from the cell center to the plasma membrane.

        Biological Role:
            Measures the local membrane extent needed for docking, receptor
            anchoring, and intercellular spacing calculations.

        Mathematical Representation:
            Evaluates r(theta, t) = R + A * sin(k * theta - omega * t + phi)
            at the requested angular position.

        Animation Interpretation:
            Exposes the current membrane pulse as a simple scalar that other
            animation systems can query without rebuilding geometry themselves.

        Parameters:
            angle is the membrane polar angle in radians. time optionally
            overrides the internally accumulated animation time.

        Limitations:
            The radial measurement assumes a star-shaped contour around one
            center and does not support membrane folds or topological changes.
        """

        return float(self._membrane_radius(float(angle), time=time))

    def get_membrane_tangent(self, angle, time=None):
        """
        Medical Entity:
            Local tangent direction of the plasma membrane.

        Biological Role:
            Defines the in-plane surface orientation needed to derive membrane
            frames and support tangential offset calculations.

        Mathematical Representation:
            Normalizes the first derivative of the polar membrane curve with
            respect to theta.

        Animation Interpretation:
            Provides a stable direction vector for molecules or labels that need
            to slide along the membrane rather than away from it.

        Parameters:
            angle is the membrane polar angle in radians. time optionally
            overrides the internally accumulated animation time.

        Limitations:
            The tangent is computed from a smooth 2-D curve and does not encode
            membrane thickness, leaflet asymmetry, or 3-D surface twisting.
        """

        angle = float(angle)
        radius = self.get_membrane_radius(angle, time=time)
        radius_derivative = self._membrane_radius_derivative(angle, time=time)
        tangent = np.array(
            [
                radius_derivative * np.cos(angle) - radius * np.sin(angle),
                radius_derivative * np.sin(angle) + radius * np.cos(angle),
                0.0,
            ],
            dtype=float,
        )
        norm = np.linalg.norm(tangent[:2])
        if norm < 1e-8:
            tangent = np.array([-np.sin(angle), np.cos(angle), 0.0], dtype=float)
            norm = np.linalg.norm(tangent[:2])
        return tangent / norm

    def get_membrane_normal(self, angle, time=None):
        """
        Medical Entity:
            Local outward normal direction of the plasma membrane.

        Biological Role:
            Supplies the default extracellular orientation used when receptors
            are mounted on the membrane.

        Mathematical Representation:
            Rotates the unit membrane tangent by minus ninety degrees to obtain
            the outward normal of the counterclockwise membrane curve.

        Animation Interpretation:
            Keeps anchored receptors pointing away from the cell body as the
            membrane breathes and the whole cell moves through the scene.

        Parameters:
            angle is the membrane polar angle in radians. time optionally
            overrides the internally accumulated animation time.

        Limitations:
            The normal is derived from a planar contour and cannot represent
            three-dimensional curvature or membrane invagination depth.
        """

        angle = float(angle)
        tangent = self.get_membrane_tangent(angle, time=time)
        normal = np.array([tangent[1], -tangent[0], 0.0], dtype=float)
        norm = np.linalg.norm(normal[:2])
        if norm < 1e-8:
            normal = np.array([np.cos(angle), np.sin(angle), 0.0], dtype=float)
            norm = np.linalg.norm(normal[:2])
        return normal / norm

    def get_membrane_point(
        self,
        angle,
        radial_offset=0.0,
        tangential_offset=0.0,
        time=None,
    ):
        """
        Medical Entity:
            World-space anchor point on or near the plasma membrane.

        Biological Role:
            Provides the docking coordinate used by receptors, ligands, labels,
            and scene logic that must follow the live cell boundary.

        Mathematical Representation:
            Converts the polar membrane radius into Cartesian coordinates and
            optionally offsets the result along the local normal and tangent.

        Animation Interpretation:
            Keeps attached objects synchronized with both whole-cell translation
            and the time-varying membrane waveform.

        Parameters:
            angle is the membrane polar angle in radians. radial_offset moves
            along the outward normal. tangential_offset moves along the local
            tangent. time optionally overrides the internal animation time.

        Limitations:
            The anchor assumes a single-valued radial membrane profile and does
            not account for receptor crowding or steric exclusion.
        """

        angle = float(angle)
        center = self.get_cell_center()
        radius = self.get_membrane_radius(angle, time=time)
        point = center + np.array(
            [radius * np.cos(angle), radius * np.sin(angle), 0.0],
            dtype=float,
        )
        if radial_offset != 0.0:
            point = point + self.get_membrane_normal(angle, time=time) * radial_offset
        if tangential_offset != 0.0:
            point = point + self.get_membrane_tangent(angle, time=time) * tangential_offset
        return point

    # Example:
    #     cell.add_receptor(PD1(), angle=PI)
    def add_receptor(
        self,
        receptor,
        angle,
        radial_offset=0.0,
        tangential_offset=0.0,
        follow_membrane_normal=True,
        orientation_offset=0.0,
    ):
        """
        Medical Entity:
            Membrane-anchored receptor or ligand mounted on a biological cell.

        Biological Role:
            Registers a molecular actor such as PD-1 or PD-L1 so it remains
            locked to the live membrane at a medically meaningful surface angle.

        Mathematical Representation:
            Uses polar membrane coordinates plus optional normal and tangential
            offsets to compute an anchor point, then orients the receptor using
            the local outward membrane normal by default.

        Animation Interpretation:
            Ensures the receptor follows cell translation and membrane breathing
            without requiring scene code to manage per-frame geometry updates.

        Parameters:
            receptor is a Manim mobject, preferably with a set_pose(anchor,
            angle) method. angle is the membrane polar angle in radians.
            radial_offset and tangential_offset adjust the anchor position.
            follow_membrane_normal defaults to True. orientation_offset applies
            an extra rotation in radians after the base orientation is chosen.

        Limitations:
            This method locks molecules to deterministic membrane coordinates and
            does not simulate lateral diffusion, clustering, or binding kinetics.
        """

        angle = float(angle)

        for binding in list(self._receptor_bindings):
            if binding["receptor"] is receptor:
                receptor.remove_updater(binding["updater"])
                self._receptor_bindings.remove(binding)

        self.receptor_layer.add(receptor)
        receptor.set_z_index(2)

        binding = {
            "receptor": receptor,
            "angle": angle,
            "radial_offset": float(radial_offset),
            "tangential_offset": float(tangential_offset),
            "follow_membrane_normal": bool(follow_membrane_normal),
            "orientation_offset": float(orientation_offset),
            "updater": None,
        }

        def _follow(mob, dt):
            self._update_receptor_pose(binding)

        binding["updater"] = _follow
        self._receptor_bindings.append(binding)
        self._update_receptor_pose(binding)
        receptor.add_updater(_follow)
        return receptor


class TumorCell(BiologicalCell):
    """
    Medical Entity:
        Generic tumor cell used in immune-oncology animation scenes.

    Biological Role:
        Supplies a malignant cellular actor with a warmer palette and a broader
        membrane waveform than the default biological cell.

    Mathematical Representation:
        Inherits the same single-sine membrane equation from BiologicalCell and
        specializes it with tumor-oriented visual parameters.

    Animation Interpretation:
        Produces a visibly active tumor membrane without changing the base
        receptor anchoring or updater architecture.

    Parameters:
        Accepts the same keyword overrides as BiologicalCell.

    Limitations:
        The style is illustrative and does not encode tumor subtype,
        heterogeneity, or measured patient morphology.
    """

    def __init__(self, **kwargs):
        defaults = dict(
            radius=1.8,
            amplitude=0.18,
            wave_number=8,
            omega=2.5,
            fill_color="#C62828",
            fill_opacity=0.60,
            stroke_color="#EF9A9A",
            stroke_width=2.5,
        )
        defaults.update(kwargs)
        super().__init__(**defaults)


class TCell(BiologicalCell):
    """
    Medical Entity:
        Cytotoxic T cell used in immune-response animation scenes.

    Biological Role:
        Supplies an immune effector cell with a cooler palette and a tighter
        membrane waveform suited to T-cell-focused signaling sequences.

    Mathematical Representation:
        Inherits the same single-sine membrane equation from BiologicalCell and
        specializes it with T-cell-oriented visual parameters.

    Animation Interpretation:
        Preserves the reusable membrane and receptor system while presenting a
        distinct visual identity for adaptive immune interactions.

    Parameters:
        Accepts the same keyword overrides as BiologicalCell.

    Limitations:
        The style is illustrative and does not encode activation state,
        clonal variation, or measured lymphocyte biomechanics.
    """

    def __init__(self, **kwargs):
        defaults = dict(
            radius=1.2,
            amplitude=0.10,
            wave_number=6,
            omega=3.0,
            fill_color=TEAL_B,
            fill_opacity=0.60,
            stroke_color=TEAL_A,
            stroke_width=2.5,
        )
        defaults.update(kwargs)
        super().__init__(**defaults)


ParametricCell = BiologicalCell
