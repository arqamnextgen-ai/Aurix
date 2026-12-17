# AURIX Dimension: 3D/4D Simulation & Interactive Visualization Specification

## 1. Overview
AURIX Dimension is an advanced simulation and visualization engine that bridges static 3D rendering with dynamic 4D time-dependent physical/biological models ($3D + t$) and true 4D spatial geometric projections.

---

## 2. Temporal 4D Simulation Engine ($3D + t$)
- **Module**: [`aurix/dimension/simulation_orchestrator.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/dimension/simulation_orchestrator.py)
- **Interactive Scrubber Controls**:
  - Continuous timeline slider ($t = 0.0 \to T_{\max}$).
  - Play, pause, restart, step forward ($+0.2$s), step backward ($-0.2$s).
  - Dynamic playback rate selection ($0.25\times, 0.5\times, 1.0\times, 2.0\times, 4.0\times$).
- **Integrated Domain Simulations**:
  1. **Cardiac Ventricular Electromechanics**: Systolic myocardial contraction, diastolic relaxation, and synchronized ventricular pressure curves ($P_{\text{LV}}$ mmHg).
  2. **Keplerian Orbital Multi-Body Mechanics**: Conservation of angular momentum with distance-dependent orbital velocities ($v \propto r^{-1/2}$).
  3. **Mechanical 4-Stroke Combustion Engine**: Synchronized piston reciprocation, connecting rod translation, and crankshaft journal rotation across Intake, Compression, Power, and Exhaust strokes.
  4. **Articulated Robotics Digital Twin**: End-effector trajectory interpolation, joint limits, and obstacle avoidance pathways.

---

## 3. True 4D Spatial Visualization
- **Tesseract Hypercube Projection**:
  - Visualizes true 4D Euclidean space ($\mathbb{R}^4$) rotating under the $SO(4)$ Lie group.
  - Stereographic and perspective projection into 3D, showing expanding and contracting hyper-faces that preserve 4D topological connectivity.

---

## 4. Standalone Interactive WebGL Artifacts
- Simulations export to standalone, zero-dependency HTML files leveraging Three.js and OrbitControls via CDN.
- In-canvas real-time telemetry panels provide instantaneous parameter metrics.
