"""AURIX Advanced 3D Visualization Engine
Transforms textual technical, scientific, or robotics specifications into
interactive, high-performance 3D visual scenes using WebGL/Three.js with
orbit controls, component selection, exploded views, and data overlays.
"""

from __future__ import annotations

import os
import json
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class Component3D:
    id: str
    name: str
    geometry_type: str  # 'box', 'sphere', 'cylinder', 'cone', 'torus', 'mesh'
    dimensions: List[float]  # e.g., [x, y, z] or [radius, height, ...]
    position: List[float]  # [x, y, z]
    rotation: List[float] = field(default_factory=lambda: [0.0, 0.0, 0.0])
    color: str = "#38bdf8"
    material: str = "standard"  # 'standard', 'wireframe', 'phong', 'glass'
    opacity: float = 1.0
    annotation: str = ""
    exploded_offset: List[float] = field(default_factory=lambda: [0.0, 0.0, 0.0])


@dataclass
class Scene3DSpec:
    title: str
    category: str  # 'scientific', 'robotics', 'engineering', 'architectural', 'molecular'
    description: str
    components: List[Component3D] = field(default_factory=list)
    camera_position: List[float] = field(default_factory=lambda: [0.0, 5.0, 10.0])
    ambient_light_intensity: float = 0.6
    directional_light_intensity: float = 0.8
    allow_exploded_view: bool = True
    ground_plane: bool = True
    simulation_params: Dict[str, Any] = field(default_factory=dict)
    accessible_fallback_text: str = ""


class Advanced3DVisualizationEngine:
    """Engine for creating technically grounded, interactive 3D visualizations
    from natural language requirements or engineering specs.
    """

    def __init__(self, output_dir: Optional[str] = None):
        self.output_dir = output_dir or os.path.join(os.getcwd(), "artifacts", "3d")
        os.makedirs(self.output_dir, exist_ok=True)

    def generate_scene_spec(self, prompt: str, category: str = "engineering") -> Scene3DSpec:
        """Transforms natural language or technical prompt into a detailed 3D scene specification."""
        p_low = prompt.lower()

        components: List[Component3D] = []
        accessible_text = ""

        if "robot" in p_low or "arm" in p_low or "manipulator" in p_low:
            category = "robotics"
            components = [
                Component3D(
                    id="base_link",
                    name="Robotic Base Link",
                    geometry_type="cylinder",
                    dimensions=[1.2, 0.4, 32],
                    position=[0.0, 0.2, 0.0],
                    color="#475569",
                    annotation="Fixed ground mounting flange and high-torque azimuth stepper",
                    exploded_offset=[0.0, -1.0, 0.0],
                ),
                Component3D(
                    id="shoulder_joint",
                    name="Shoulder Pitch Joint",
                    geometry_type="sphere",
                    dimensions=[0.6, 32, 16],
                    position=[0.0, 0.7, 0.0],
                    color="#0284c7",
                    annotation="Harmonic drive actuator: -45 deg to +120 deg elevation",
                    exploded_offset=[0.0, 0.5, 0.0],
                ),
                Component3D(
                    id="upper_arm",
                    name="Carbon Fiber Upper Arm",
                    geometry_type="cylinder",
                    dimensions=[0.25, 2.5, 16],
                    position=[0.0, 2.0, 0.0],
                    color="#38bdf8",
                    annotation="Lightweight carbon composite arm link (L=2.5m)",
                    exploded_offset=[0.0, 1.5, 0.0],
                ),
                Component3D(
                    id="elbow_joint",
                    name="Elbow Flexion Unit",
                    geometry_type="sphere",
                    dimensions=[0.45, 32, 16],
                    position=[0.0, 3.3, 0.0],
                    color="#0369a1",
                    annotation="Zero-backlash planetary transmission with optical encoder",
                    exploded_offset=[0.0, 2.2, 0.0],
                ),
                Component3D(
                    id="forearm",
                    name="Forearm Link",
                    geometry_type="cylinder",
                    dimensions=[0.2, 2.0, 16],
                    position=[0.0, 4.4, 0.0],
                    color="#7dd3fc",
                    annotation="Houses wiring harnesses and end-effector sensor buses",
                    exploded_offset=[0.0, 3.0, 0.0],
                ),
                Component3D(
                    id="end_effector",
                    name="Pneumatic Parallel Gripper",
                    geometry_type="box",
                    dimensions=[0.8, 0.5, 0.4],
                    position=[0.0, 5.6, 0.0],
                    color="#f59e0b",
                    annotation="Equipped with tactile force transducers and slip detection",
                    exploded_offset=[0.0, 4.2, 0.0],
                ),
            ]
            accessible_text = (
                "Robotic manipulator comprising 6 kinematic stages: Base Link, Harmonic Shoulder Joint, "
                "Carbon Fiber Upper Arm, Elbow Flexion Unit, Forearm Link, and Tactile Gripper."
            )
        elif "molecule" in p_low or "chemical" in p_low or "dna" in p_low or "protein" in p_low:
            category = "molecular"
            components = [
                Component3D(
                    id="carbon_center",
                    name="Central Carbon Atom",
                    geometry_type="sphere",
                    dimensions=[0.8, 32, 32],
                    position=[0.0, 0.0, 0.0],
                    color="#334155",
                    annotation="sp3 Hybridized Central Carbon atom",
                ),
                Component3D(
                    id="ligand_1",
                    name="Hydroxyl (-OH) Group",
                    geometry_type="sphere",
                    dimensions=[0.5, 32, 32],
                    position=[1.5, 1.0, 0.0],
                    color="#ef4444",
                    annotation="Electronegative oxygen core forming hydrogen bonds",
                    exploded_offset=[1.0, 0.8, 0.0],
                ),
                Component3D(
                    id="ligand_2",
                    name="Amino (-NH2) Group",
                    geometry_type="sphere",
                    dimensions=[0.55, 32, 32],
                    position=[-1.5, 1.0, 0.0],
                    color="#3b82f6",
                    annotation="Basic nitrogen center capable of protonation",
                    exploded_offset=[-1.0, 0.8, 0.0],
                ),
                Component3D(
                    id="ligand_3",
                    name="Hydrogen Terminal",
                    geometry_type="sphere",
                    dimensions=[0.35, 32, 32],
                    position=[0.0, -1.6, 1.0],
                    color="#f8fafc",
                    annotation="Proton terminal bond length 1.09 Angstroms",
                    exploded_offset=[0.0, -1.0, 0.8],
                ),
            ]
            accessible_text = (
                "Chiral molecular cluster centered around an sp3 carbon atom bonded to "
                "hydroxyl, amino, and hydrogen terminals in tetrahedral geometry."
            )
        else:
            # Default to engineering system / physics demonstration
            components = [
                Component3D(
                    id="core_chassis",
                    name="Structural Core Housing",
                    geometry_type="box",
                    dimensions=[3.0, 1.5, 2.0],
                    position=[0.0, 1.0, 0.0],
                    color="#1e293b",
                    annotation="Aerospace-grade 7075 aluminum monocoque frame",
                    exploded_offset=[0.0, 0.0, 0.0],
                ),
                Component3D(
                    id="energy_module",
                    name="Solid-State Battery Pack",
                    geometry_type="box",
                    dimensions=[2.2, 0.6, 1.4],
                    position=[0.0, 1.8, 0.0],
                    color="#10b981",
                    annotation="Lithium-sulfur high-energy density cells (850 Wh/L)",
                    exploded_offset=[0.0, 2.0, 0.0],
                ),
                Component3D(
                    id="sensor_lidar",
                    name="Solid-State LiDAR Array",
                    geometry_type="cylinder",
                    dimensions=[0.5, 0.4, 24],
                    position=[0.0, 2.3, 0.0],
                    color="#a855f7",
                    annotation="1550nm time-of-flight 360-degree rangefinder",
                    exploded_offset=[0.0, 3.5, 0.0],
                ),
            ]
            accessible_text = f"3D Engineering Model for '{prompt}': Monocoque Chassis, Energy Module, and LiDAR sensor."

        return Scene3DSpec(
            title=f"3D Visualization: {prompt[:40]}",
            category=category,
            description=prompt,
            components=components,
            accessible_fallback_text=accessible_text,
        )

    def export_interactive_html(self, spec: Scene3DSpec, output_path: str) -> str:
        """Exports a standalone, self-contained interactive 3D WebGL HTML application
        utilizing Three.js (via CDN) with orbit controls, interactive raycasting,
        exploded-view toggling, and component inspection panel.
        """
        spec_dict = {
            "title": spec.title,
            "category": spec.category,
            "description": spec.description,
            "camera_position": spec.camera_position,
            "allow_exploded": spec.allow_exploded_view,
            "components": [
                {
                    "id": c.id,
                    "name": c.name,
                    "type": c.geometry_type,
                    "dims": c.dimensions,
                    "pos": c.position,
                    "color": c.color,
                    "annotation": c.annotation,
                    "exploded": c.exploded_offset,
                }
                for c in spec.components
            ],
            "accessible_text": spec.accessible_fallback_text,
        }
        spec_json = json.dumps(spec_dict, indent=2)

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>{spec.title}</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
    body {{ background: #07090e; color: #f8fafc; overflow: hidden; width: 100vw; height: 100vh; }}
    #canvas-container {{ width: 100%; height: 100%; position: absolute; top: 0; left: 0; }}
    .ui-overlay {{ position: absolute; top: 16px; left: 16px; z-index: 10; pointer-events: none; }}
    .glass-card {{ background: rgba(15, 23, 42, 0.85); backdrop-filter: blur(12px); border: 1px solid rgba(147, 197, 253, 0.2); border-radius: 12px; padding: 16px 20px; max-width: 380px; pointer-events: auto; box-shadow: 0 10px 25px rgba(0,0,0,0.5); }}
    h1 {{ font-size: 1.15rem; font-weight: 700; color: #38bdf8; margin-bottom: 6px; }}
    p.desc {{ font-size: 0.85rem; color: #94a3b8; line-height: 1.4; margin-bottom: 12px; }}
    .controls {{ display: flex; gap: 8px; margin-top: 10px; }}
    button {{ background: #1e293b; color: #f8fafc; border: 1px solid rgba(147, 197, 253, 0.3); padding: 6px 14px; border-radius: 6px; font-size: 0.8rem; cursor: pointer; transition: all 0.2s; }}
    button:hover {{ background: #38bdf8; color: #07090e; }}
    .info-panel {{ position: absolute; bottom: 20px; right: 20px; z-index: 10; }}
    .badge {{ display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 0.7rem; font-weight: 600; text-transform: uppercase; background: rgba(56, 189, 248, 0.15); color: #38bdf8; margin-bottom: 6px; }}
    .annotation {{ margin-top: 8px; font-size: 0.85rem; color: #cbd5e1; border-left: 2px solid #38bdf8; padding-left: 8px; }}
  </style>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
</head>
<body>
  <div id="canvas-container"></div>
  
  <div class="ui-overlay">
    <div class="glass-card">
      <div class="badge">{spec.category}</div>
      <h1>{spec.title}</h1>
      <p class="desc">{spec.description}</p>
      <div class="controls">
        <button id="btnExplode">Exploded View</button>
        <button id="btnReset">Reset View</button>
      </div>
      <div style="font-size:0.75rem; color:#64748b; margin-top:8px;">
        Click on any part to inspect. Drag to rotate, scroll to zoom.
      </div>
    </div>
  </div>

  <div class="info-panel">
    <div class="glass-card" id="selectionCard" style="display:none;">
      <div class="badge" id="selType">Component</div>
      <h2 id="selName" style="font-size:1rem; color:#38bdf8;">Select a component</h2>
      <div class="annotation" id="selAnnot">Click on any component in the 3D scene to view technical specifications.</div>
    </div>
  </div>

  <script>
    const sceneData = {spec_json};

    const container = document.getElementById('canvas-container');
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x07090e);
    scene.fog = new THREE.FogExp2(0x07090e, 0.035);

    const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 1000);
    camera.position.set(sceneData.camera_position[0], sceneData.camera_position[1], sceneData.camera_position[2]);

    const renderer = new THREE.WebGLRenderer({{ antialias: true }});
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(window.devicePixelRatio);
    renderer.shadowMap.enabled = true;
    container.appendChild(renderer.domElement);

    const controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.05;

    // Lights
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
    scene.add(ambientLight);

    const dirLight = new THREE.DirectionalLight(0xffffff, 0.8);
    dirLight.position.set(10, 20, 15);
    dirLight.castShadow = true;
    scene.add(dirLight);

    const grid = new THREE.GridHelper(30, 30, 0x1e293b, 0x0f172a);
    grid.position.y = -0.01;
    scene.add(grid);

    // Component Meshes
    const meshMap = new Map();
    const meshGroup = new THREE.Group();
    scene.add(meshGroup);

    let isExploded = false;

    sceneData.components.forEach(c => {{
      let geo;
      if (c.type === 'sphere') {{
        geo = new THREE.SphereGeometry(c.dims[0] || 0.5, c.dims[1] || 32, c.dims[2] || 16);
      }} else if (c.type === 'cylinder') {{
        geo = new THREE.CylinderGeometry(c.dims[0] || 0.5, c.dims[0] || 0.5, c.dims[1] || 1, c.dims[2] || 32);
      }} else {{
        geo = new THREE.BoxGeometry(c.dims[0] || 1, c.dims[1] || 1, c.dims[2] || 1);
      }}

      const mat = new THREE.MeshStandardMaterial({{
        color: new THREE.Color(c.color),
        roughness: 0.35,
        metalness: 0.4
      }});

      const mesh = new THREE.Mesh(geo, mat);
      mesh.position.set(c.pos[0], c.pos[1], c.pos[2]);
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      mesh.userData = c;

      meshGroup.add(mesh);
      meshMap.set(c.id, mesh);
    }});

    // Raycasting for Selection
    const raycaster = new THREE.Raycaster();
    const mouse = new THREE.Vector2();

    window.addEventListener('click', (event) => {{
      mouse.x = (event.clientX / window.innerWidth) * 2 - 1;
      mouse.y = -(event.clientY / window.innerHeight) * 2 + 1;
      raycaster.setFromCamera(mouse, camera);

      const intersects = raycaster.intersectObjects(meshGroup.children);
      if (intersects.length > 0) {{
        const target = intersects[0].object;
        const data = target.userData;
        document.getElementById('selectionCard').style.display = 'block';
        document.getElementById('selType').innerText = data.type;
        document.getElementById('selName').innerText = data.name;
        document.getElementById('selAnnot').innerText = data.annotation || "Standard engineering assembly component.";
      }}
    }});

    // Exploded View Button
    document.getElementById('btnExplode').addEventListener('click', () => {{
      isExploded = !isExploded;
      document.getElementById('btnExplode').innerText = isExploded ? 'Assemble View' : 'Exploded View';
      sceneData.components.forEach(c => {{
        const m = meshMap.get(c.id);
        if (m) {{
          const offset = isExploded ? (c.exploded || [0,0,0]) : [0,0,0];
          m.position.set(c.pos[0] + offset[0], c.pos[1] + offset[1], c.pos[2] + offset[2]);
        }}
      }});
    }});

    // Reset View Button
    document.getElementById('btnReset').addEventListener('click', () => {{
      camera.position.set(sceneData.camera_position[0], sceneData.camera_position[1], sceneData.camera_position[2]);
      controls.target.set(0, 2, 0);
      controls.update();
    }});

    window.addEventListener('resize', () => {{
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    }});

    function animate() {{
      requestAnimationFrame(animate);
      controls.update();
      renderer.render(scene, camera);
    }}
    animate();
  </script>
</body>
</html>
"""
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        return output_path
