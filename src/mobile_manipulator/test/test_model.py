import math
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

import pytest


@pytest.fixture(scope="module")
def robot():
    path = Path(__file__).parents[1] / "urdf" / "robot.urdf.xacro"
    return ET.fromstring(subprocess.check_output(["xacro", path]))


def xyz(element):
    return [float(v) for v in element.get("xyz").split()]


def test_arm_mount(robot):
    mount = robot.find("joint[@name='arm_mount']")
    assert mount.get("type") == "fixed"
    assert mount.find("parent").get("link") == "deck"
    assert mount.find("child").get("link") == "arm_base"

    plate = robot.find("link[@name='deck']/collision")
    base = robot.find("link[@name='arm_base']/collision")
    height = float(plate.find("geometry/box").get("size").split()[2])
    length = float(base.find("geometry/cylinder").get("length"))
    top = xyz(plate.find("origin"))[2] + height / 2
    bottom = xyz(mount.find("origin"))[2] + xyz(base.find("origin"))[2] - length / 2
    assert bottom == pytest.approx(top)


def test_inertia(robot):
    for link in robot.findall("link"):
        if link.get("name") == "base_footprint":
            continue  # Только система координат
        assert link.find("collision") is not None
        assert float(link.find("inertial/mass").get("value")) > 0
        inertia = link.find("inertial/inertia")
        assert all(float(inertia.get(k)) == 0 for k in ("ixy", "ixz", "iyz"))
        a, b, c = sorted(float(inertia.get(k)) for k in ("ixx", "iyy", "izz"))
        assert a > 0 and a + b > c


def test_controllers(robot):
    wheels = {j.get("name") for j in robot.findall("joint[@type='continuous']")}
    arm = {j.get("name") for j in robot.findall("joint[@type='revolute']")}
    drives = robot.findall("gazebo/plugin[@name='ArduPilotPlugin']/control")
    axes = robot.findall("gazebo/plugin[@name='gz::sim::systems::JointPositionController']")
    assert len(drives) == len(axes) == 6
    assert {d.findtext("jointName") for d in drives} == wheels
    assert {a.findtext("joint_name") for a in axes} == arm
    for drive in drives:
        left = "_left_" in drive.findtext("jointName")
        assert drive.get("channel") == ("0" if left else "2")
    for axis in axes:
        assert axis.findtext("topic") == "/arm/" + axis.findtext("joint_name")


def test_tool_clearance(robot):
    # Худший случай: предплечье и кисть направлены вертикально вниз.
    joints = [robot.find(f"joint[@name='j{i}']") for i in range(1, 7)]
    offsets = [xyz(j.find("origin")) for j in joints]
    shoulder_z = offsets[0][2] + offsets[1][2]
    pitch = float(joints[1].find("origin").get("rpy").split()[1])
    elevation = float(joints[1].find("limit").get("lower")) - pitch
    elbow_z = shoulder_z + offsets[2][0] * math.sin(elevation)
    tool = robot.find("link[@name='tool']/collision")
    half_size = [float(v) / 2 for v in tool.find("geometry/box").get("size").split()]
    reach = sum(math.hypot(*v) for v in offsets[3:])
    reach += math.hypot(*xyz(tool.find("origin"))) + math.hypot(*half_size)
    assert elbow_z - reach > 0.04
