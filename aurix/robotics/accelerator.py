"""AURIX Robotics Development Accelerator
Empowers robotics engineers and researchers with ROS / ROS 2 package analysis,
URDF/kinematic structure evaluation, simulation scenario generation (Gazebo/Webots),
and strict physical safety validation prior to hardware deployment.
"""

from __future__ import annotations

import os
import re
import json
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from aurix.robotics.safety_governor import PhysicalSafetyGovernor, PhysicalSafetyBoundary, EStopState


@dataclass
class ROSNodeInfo:
    name: str
    package: str
    publishers: List[str] = field(default_factory=list)
    subscribers: List[str] = field(default_factory=list)
    services: List[str] = field(default_factory=list)
    actions: List[str] = field(default_factory=list)


@dataclass
class JointSpec:
    name: str
    joint_type: str  # 'revolute', 'continuous', 'prismatic', 'fixed'
    parent_link: str
    child_link: str
    lower_limit_rad: float = -3.14159
    upper_limit_rad: float = 3.14159
    max_velocity_radps: float = 2.0
    max_effort_nm: float = 50.0


@dataclass
class RobotModelSpec:
    robot_name: str
    degrees_of_freedom: int
    links: List[str] = field(default_factory=list)
    joints: List[JointSpec] = field(default_factory=list)
    sensor_attachments: List[Dict[str, str]] = field(default_factory=list)


@dataclass
class RoboticsProjectAnalysis:
    workspace_path: str
    is_ros2: bool
    packages_found: List[str]
    nodes: List[ROSNodeInfo]
    models: List[RobotModelSpec]
    safety_violations: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


class RoboticsAccelerator:
    """Robotics Development & Simulation Accelerator."""

    def __init__(self, safety_governor: Optional[PhysicalSafetyGovernor] = None):
        self.safety_governor = safety_governor or PhysicalSafetyGovernor()

    def analyze_robotics_workspace(self, target_dir: str) -> RoboticsProjectAnalysis:
        """Inspects a robotics repository or folder for ROS/ROS 2 packages,
        launch scripts, node definitions, and URDF kinematics models.
        """
        packages: List[str] = []
        nodes: List[ROSNodeInfo] = []
        models: List[RobotModelSpec] = []
        is_ros2 = False

        if not os.path.exists(target_dir):
            return RoboticsProjectAnalysis(
                workspace_path=target_dir,
                is_ros2=False,
                packages_found=[],
                nodes=[],
                models=[],
                recommendations=["Directory does not exist."],
            )

        for root, dirs, files in os.walk(target_dir):
            # Check for package.xml
            if "package.xml" in files:
                pkg_path = os.path.join(root, "package.xml")
                try:
                    with open(pkg_path, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                        if 'format="3"' in content or 'format="2"' in content or "ament" in content:
                            is_ros2 = True
                        m = re.search(r"<name>([^<]+)</name>", content)
                        if m:
                            packages.append(m.group(1).strip())
                except Exception:
                    pass

            # Check for URDF / XACRO files
            for f in files:
                if f.endswith(".urdf") or f.endswith(".xacro"):
                    urdf_path = os.path.join(root, f)
                    model = self.parse_urdf(urdf_path)
                    if model:
                        models.append(model)

                # Check for python ROS nodes
                if f.endswith(".py"):
                    node_path = os.path.join(root, f)
                    try:
                        with open(node_path, "r", encoding="utf-8", errors="ignore") as pf:
                            src = pf.read(10000)
                            if "rclpy" in src or "rospy" in src:
                                is_ros2 = is_ros2 or ("rclpy" in src)
                                node_name = f.replace(".py", "")
                                pub_matches = re.findall(r"create_publisher\([^,]+,\s*['\"]([^'\"]+)['\"]", src)
                                sub_matches = re.findall(r"create_subscription\([^,]+,\s*['\"]([^'\"]+)['\"]", src)
                                nodes.append(
                                    ROSNodeInfo(
                                        name=node_name,
                                        package=packages[-1] if packages else "default_pkg",
                                        publishers=pub_matches,
                                        subscribers=sub_matches,
                                    )
                                )
                    except Exception:
                        pass

        # Perform safety check on models
        safety_violations = []
        for m in models:
            for j in m.joints:
                if j.joint_type == "revolute" and (j.upper_limit_rad - j.lower_limit_rad > 6.28):
                    safety_violations.append(f"Joint '{j.name}' revolute limit range exceeds 360 degrees without continuous flag.")

        recs = [
            "Enable strict hardware watchdog and E-STOP telemetry on all physical motor controllers.",
            "Test all navigation waypoints in Gazebo simulation before physical arming.",
        ]
        if is_ros2:
            recs.append("Ensure ROS 2 DDS middleware (FastDDS / CycloneDDS) domain IDs are isolated to prevent network crosstalk.")

        return RoboticsProjectAnalysis(
            workspace_path=target_dir,
            is_ros2=is_ros2,
            packages_found=packages,
            nodes=nodes,
            models=models,
            safety_violations=safety_violations,
            recommendations=recs,
        )

    def parse_urdf(self, urdf_path: str) -> Optional[RobotModelSpec]:
        """Parses a URDF file extracting links, joints, and kinematic limits."""
        try:
            with open(urdf_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

            robot_match = re.search(r'<robot\s+name=["\']([^"\']+)["\']', content)
            robot_name = robot_match.group(1) if robot_match else "generic_robot"

            links = re.findall(r'<link\s+name=["\']([^"\']+)["\']', content)
            joints: List[JointSpec] = []

            # Extract joint blocks
            joint_blocks = re.findall(r"<joint\s+name=[\"']([^\"']+)[\"'][^>]*type=[\"']([^\"']+)[\"']>(.*?)</joint>", content, re.DOTALL)
            for j_name, j_type, body in joint_blocks:
                p_match = re.search(r'<parent\s+link=["\']([^"\']+)["\']', body)
                c_match = re.search(r'<child\s+link=["\']([^"\']+)["\']', body)
                parent_link = p_match.group(1) if p_match else "world"
                child_link = c_match.group(1) if c_match else "link"

                lower = -3.14159
                upper = 3.14159
                limit_match = re.search(r'<limit\s+lower=["\']([^"\']+)["\']\s+upper=["\']([^"\']+)["\']', body)
                if limit_match:
                    try:
                        lower = float(limit_match.group(1))
                        upper = float(limit_match.group(2))
                    except ValueError:
                        pass

                joints.append(
                    JointSpec(
                        name=j_name,
                        joint_type=j_type,
                        parent_link=parent_link,
                        child_link=child_link,
                        lower_limit_rad=lower,
                        upper_limit_rad=upper,
                    )
                )

            dof = len([j for j in joints if j.joint_type in ["revolute", "prismatic", "continuous"]])

            return RobotModelSpec(
                robot_name=robot_name,
                degrees_of_freedom=dof,
                links=links,
                joints=joints,
            )
        except Exception:
            return None

    def validate_motion_command(
        self,
        linear_velocity_mps: float,
        angular_velocity_radps: float,
        is_hardware_action: bool = False,
        supervisor_auth: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Validates any motion command against hard physical boundaries and verifies
        whether physical execution authorization is present.
        """
        # Physical action gate
        if is_hardware_action and not supervisor_auth:
            return {
                "allowed": False,
                "reason": "PHYSICAL_ACTION_UNAUTHORIZED: Explicit supervisor token required before transmitting commands to physical hardware.",
                "estop_triggered": False,
            }

        is_valid, reason = self.safety_governor.validate_velocity_command(
            linear_velocity_mps, angular_velocity_radps
        )
        return {
            "allowed": is_valid,
            "reason": reason,
            "estop_triggered": self.safety_governor.state == EStopState.TRIGGERED_ESTOP,
        }

    def generate_simulation_scenario(self, scenario_name: str, target_engine: str = "gazebo") -> Dict[str, Any]:
        """Generates standard simulation world and launch configurations."""
        return {
            "scenario_name": scenario_name,
            "engine": target_engine,
            "physics_step_ms": 1.0,
            "gravity": [0.0, 0.0, -9.81],
            "world_bounds": {"x": [-20, 20], "y": [-20, 20], "z": [0, 10]},
            "spawn_pose": {"x": 0.0, "y": 0.0, "z": 0.1, "yaw": 0.0},
            "sensors_configured": ["lidar_3d", "depth_camera", "imu"],
            "safety_boundaries_enforced": True,
        }
