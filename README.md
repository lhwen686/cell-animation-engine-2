# Cell Animation Engine 2 / 细胞动画引擎 2

一个基于 Manim Community Edition 的 2D 医学动画代码库，用于构建可复用的细胞、膜受体/配体，以及免疫肿瘤学主题的机制演示场景。当前仓库重点实现了 **PD-1 / PD-L1 免疫逃逸** 的完整动画流程，并提供了可继续扩展的细胞与分子组件。

A 2D medical animation codebase built with Manim Community Edition for reusable cells, membrane receptors/ligands, and mechanism-driven immuno-oncology scenes. The current repository focuses on a full **PD-1 / PD-L1 immune escape** animation workflow and provides reusable building blocks for future extensions.

## Overview / 项目概览

这个仓库不是通用 Web 应用或命令行工具，而是一个面向动画作者的 **Manim 场景工程**。它主要包含三层能力：可复用细胞基元、可挂载的膜分子对象，以及完整的医学机制演示场景。

This repository is not a generic web app or CLI tool. It is a **Manim scene project** for animation authors. It currently provides three layers of functionality: reusable cell primitives, membrane-anchored molecular actors, and full medical mechanism scenes.

## What Is Included / 包含内容

### 1. Cell Primitives / 细胞基元

`cell_primitives.py` defines reusable cell classes:

- `BiologicalCell`: 通用细胞基类 / Generic membrane-bound cell base class
- `TumorCell`: 肿瘤细胞风格化实现 / Stylized tumor cell implementation
- `TCell`: T 细胞风格化实现 / Stylized T-cell implementation

这些细胞基于极坐标膜方程生成边界，并支持膜振荡、标签锚点、膜法线/切线查询，以及受体或配体分子挂载。

These cells generate their membrane contours from a polar membrane equation and support membrane oscillation, label anchors, normal/tangent queries, and receptor/ligand mounting.

### 2. Membrane Molecules / 膜分子对象

`receptor_ligand.py` defines membrane-anchored molecule classes:

- `MembraneAnchoredMolecule`
- `PDL1`
- `PD1`

这些对象带有膜锚点和结合锚点，能够随着细胞位置变化和膜形变自动更新姿态。

These objects expose membrane anchors and binding anchors, so they can follow cell movement and membrane deformation automatically.

### 3. Full Scene / 完整场景

`pd1_pdl1_scene.py` provides the main scene `PD1PDL1Scene`, which visualizes PD-1 / PD-L1-mediated immune escape with continuous camera and object state transitions.

`pd1_pdl1_scene.py` 提供主场景 `PD1PDL1Scene`，用于演示 PD-1 / PD-L1 介导的免疫逃逸过程，并保持镜头与对象状态的连续衔接。

## Current Scenes / 当前场景

### `PD1PDL1Scene`

核心流程包括：

- 肿瘤细胞与 T 细胞靠近 / Tumor cell and T cell approach each other
- PD-L1 与 PD-1 对接 / PD-L1 docks with PD-1
- T 细胞内抑制性信号可视化 / Inhibitory signaling inside the T cell is visualized
- T 细胞进入失能状态 / The T cell enters an anergic state

这个场景使用 `MovingCameraScene`，并复用同一组细胞与分子实例完成整段动画，因此状态衔接自然，适合继续扩展为更完整的医学机制讲解视频。

This scene is implemented with `MovingCameraScene` and reuses the same cell and molecule instances throughout the sequence, which keeps state transitions visually continuous and makes the scene a strong foundation for longer educational videos.

### `QuickstartBiologicalCellScene`

仓库中还包含 `quickstart_scene.py`，用于快速预览或验证基础细胞组件是否能正常渲染。

The repository also includes `quickstart_scene.py`, which serves as a lightweight scene for previewing or validating the reusable cell components.

## Repository Structure / 目录结构

```text
cell_animation_engine.2/
|- cell_primitives.py      # Reusable cell primitives / 可复用细胞基元
|- receptor_ligand.py     # PD-1 / PD-L1 molecules / 膜分子对象
|- pd1_pdl1_scene.py      # Main immune escape scene / 主场景
|- quickstart_scene.py    # Quick preview scene / 快速示例场景
|- main.py                # Placeholder entry point / 占位入口
|- pyproject.toml         # Project metadata and dependencies / 项目元数据与依赖
|- uv.lock                # uv lock file / uv 锁文件
`- media/                 # Manim render outputs / Manim 渲染输出目录
```

## Requirements / 运行环境

- Python `>= 3.12`
- `manim >= 0.20.1`
- Manim Community Edition system dependencies installed / 已满足 Manim Community Edition 的系统依赖

仓库已经包含 `pyproject.toml` 和 `uv.lock`，因此推荐优先使用 `uv` 管理环境。

The repository already includes `pyproject.toml` and `uv.lock`, so `uv` is the recommended environment manager.

## Installation / 安装依赖

### Option 1: Using uv / 方式 1：使用 uv

```powershell
uv sync
```

### Option 2: Using venv + pip / 方式 2：使用虚拟环境 + pip

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install manim
```

如果你在 Windows 上直接复用仓库内现有虚拟环境，也可以运行：

If you are reusing the existing virtual environment on Windows, you can also run:

```powershell
.\.venv\Scripts\manim.exe --version
```

## Rendering / 渲染命令

### Quickstart Scene / 快速示例场景

```powershell
uv run manim -pql quickstart_scene.py QuickstartBiologicalCellScene
```

or / 或：

```powershell
.\.venv\Scripts\manim.exe -pql quickstart_scene.py QuickstartBiologicalCellScene
```

### Main Scene / 主场景

```powershell
uv run manim -pql pd1_pdl1_scene.py PD1PDL1Scene
```

For a higher-quality render, use / 如需更高质量输出，可使用：

```powershell
uv run manim -pqh pd1_pdl1_scene.py PD1PDL1Scene
```

## Output Location / 输出位置

Manim renders are written to the `media/` directory by default. The current repository already contains outputs such as:

Manim 默认会把渲染结果写入 `media/` 目录。当前仓库中已经可以看到类似产物：

- `media/videos/pd1_pdl1_scene/480p15/PD1PDL1Scene.mp4`
- `media/videos/pd1_pdl1_scene/720p30/PD1PDL1Scene.mp4`
- `media/videos/pd1_pdl1_scene/1080p60/PD1PDL1Scene.mp4`
- `media/videos/quickstart_scene/480p15/QuickstartBiologicalCellScene.mp4`

## Core API / 核心 API

### 1. Create Cells / 创建细胞

```python
from cell_primitives import TumorCell, TCell

tumor = TumorCell()
tcell = TCell()
```

### 2. Mount Receptors or Ligands / 挂载受体或配体

```python
from manim import PI
from receptor_ligand import PD1, PDL1

tumor.add_receptor(PDL1(), angle=0.0, follow_membrane_normal=False)
tcell.add_receptor(PD1(), angle=PI, follow_membrane_normal=False)
```

### 3. Enable Membrane Oscillation / 启用膜振荡

```python
tumor.enable_oscillation()
tcell.enable_oscillation()
```

### 4. Geometry Helpers / 几何辅助方法

`BiologicalCell` provides several geometry helpers that are useful for choreography and layout:

`BiologicalCell` 提供了一组非常适合场景编排和定位的几何辅助方法：

- `get_membrane_point()`
- `get_membrane_normal()`
- `get_membrane_tangent()`
- `get_label_anchor()`
- `get_membrane_radius()`

这些 API 适合用于放置标签、控制分子朝向、对齐细胞接触面，或者驱动更复杂的动画逻辑。

These APIs are useful for label placement, molecule orientation, cell-contact alignment, and more advanced animation logic.

## Minimal Example / 最小示例

```python
from manim import *
from cell_primitives import TumorCell, TCell
from receptor_ligand import PD1, PDL1

class DemoScene(Scene):
    def construct(self):
        tumor = TumorCell().shift(LEFT * 3)
        tcell = TCell().shift(RIGHT * 3)

        tumor.add_receptor(PDL1(), angle=0.0, follow_membrane_normal=False)
        tcell.add_receptor(PD1(), angle=PI, follow_membrane_normal=False)

        tumor.enable_oscillation()
        tcell.enable_oscillation()

        self.add(tumor, tcell)
        self.wait(2)
```

这个示例展示了如何在一个新场景中直接复用当前仓库的核心组件。

This example shows how to reuse the repository's core building blocks in a new scene.

## Extension Ideas / 扩展建议

如果你准备把这个仓库继续发展成更完整的医学动画引擎，可以优先考虑：

If you plan to evolve this repository into a broader medical animation engine, good next steps include:

- 增加更多细胞类型，例如 NK cell、macrophage、B cell / Add more cell types such as NK cells, macrophages, and B cells
- 增加更多膜分子和信号通路组件 / Add more membrane molecules and signaling pathway components
- 把常见镜头语言沉淀为可复用 helper / Extract reusable choreography helpers for common cinematic patterns
- 为不同疾病机制建立独立 scene 文件 / Create dedicated scene files for different disease mechanisms
- 为公共组件补充渲染验证场景或回归脚本 / Add render-validation scenes or regression scripts for shared components

## Known Limitations / 已知边界

当前实现更偏向 **医学可视化与教学演示**，而不是严格的生物物理仿真：

The current implementation is optimized for **medical visualization and teaching**, not strict biophysical simulation:

- 细胞是 2D 风格化表示，不是 3D 形态学模型 / Cells are stylized 2D representations rather than 3D morphology models
- 膜波动由单一正弦函数驱动，不模拟真实膜力学 / Membrane motion is driven by a single sine term rather than realistic membrane mechanics
- 受体位置是确定性锚定，不模拟扩散、聚集或结合动力学 / Receptor placement is deterministic and does not simulate diffusion, clustering, or binding kinetics
- 场景重点是机制表达与视觉连贯性，而不是定量模拟 / The focus is mechanism communication and visual continuity rather than quantitative simulation

## Intended Users / 适用人群

这个仓库适合：

This repository is a good fit for:

- 需要制作医学机制动画的研究者或讲师 / Researchers or educators producing mechanism animations
- 想用 Manim 搭建可复用生物动画组件的人 / People building reusable biology animation components with Manim
- 希望把 PD-1 / PD-L1 主题扩展成系列内容的创作者 / Creators expanding PD-1 / PD-L1 content into a larger series

如果你只是想快速开始，优先渲染 `quickstart_scene.py`；如果你想直接查看完整效果，渲染 `PD1PDL1Scene` 即可。

If you only want a fast sanity check, start with `quickstart_scene.py`. If you want the full narrative result immediately, render `PD1PDL1Scene`.
