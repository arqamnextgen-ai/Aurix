# AURIX Simulation Architecture & Engineering Foundations

## 1. Simulation Pipeline
The simulation pipeline decouples physics/kinematic updates from graphics rendering, enabling deterministic replay, checkpoint restoration, and time scrubbing:

$$\text{User / Agent Prompt} \longrightarrow \text{State Trajectory Generation} \longrightarrow \text{Keyframed Epoch Invariants} \longrightarrow \text{WebGL Three.js Rendering} \longrightarrow \text{Interactive Controls}$$

---

## 2. Keyframe & Metric Architecture
Every simulation step is encapsulated in a deterministic `SimulationStateKeyframe`:
- `time_step_sec`: Timestamp index $t \in [0, T_{\max}]$.
- `description`: Human-readable explanation of current physical/biological phase.
- `object_transforms`: Affine transformation tensors (translation, rotation, scale, color).
- `metrics`: Quantitative physical measurements (pressure, velocity, angle, orbital radius).

---

## 3. Robotics & Safety Integration
Simulations of robotic systems connect directly to AURIX's [`PhysicalSafetyGovernor`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/robotics/safety_governor.py). Before motion commands can be transferred from simulation to physical actuators, explicit supervisor credentials and emergency-stop interlock status are verified.
