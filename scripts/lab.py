"""Small, repeatable edits to the classroom scenes. Use from the project venv."""

import argparse
import json
import math
import shutil
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import mujoco as mj
import numpy as np
from check_scene import check

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "scenes/example.xml"
MINE = ROOT / "scenes/my_scene.xml"
KIT = ROOT / "mujoco-sampler"
ROOM = KIT / "my_room.xml"
ARM = ROOT / "robots/robotstudio_so101"
ARM_BASE = "base"
ITEMS = ("hammer", "driver", "dino", "truck")
# Centre x and top z in the two supplied table models, in metres.
TABLES = {"living_room": (-0.25, 0.43676), "kitchen": (0, 0.80)}


def write_checked(root, dest):
    """Validate a sibling temporary file first. Never replace a symlink."""
    if dest.is_symlink():
        raise ValueError(f"링크 파일은 변경하지 않습니다. {dest}")
    ET.indent(root, space="  ")
    with tempfile.NamedTemporaryFile(dir=dest.parent, suffix=".xml", delete=False) as f:
        temp = Path(f.name)
    try:
        ET.ElementTree(root).write(temp, encoding="utf-8")
        mj.MjModel.from_xml_path(str(temp))
        temp.replace(dest)
    finally:
        temp.unlink(missing_ok=True)


def basic(stage):
    if MINE.is_symlink():
        raise ValueError("내 장면이 링크입니다.")
    root = ET.parse(MINE if MINE.exists() else EXAMPLE).getroot()
    world = root.find("worldbody")
    rover = world.find("body[@name='rover']")
    target = world.find("body[@name='target']")
    parcel = target.find("geom[@name='parcel']")
    x, y, _ = map(float, rover.get("pos").split())
    if stage == "axes":
        # Sites are non-colliding visual aids in world coordinates.
        for elem in world.findall("site"):
            if elem.get("name", "").startswith("ruler_"):
                world.remove(elem)

        def line(name, start, end, color, size):
            ET.SubElement(
                world,
                "site",
                name="ruler_" + name,
                type="capsule",
                fromto=" ".join(f"{v:.5f}" for v in (*start, *end)),
                size=str(size),
                rgba=color,
            )

        zero = (x, y - 0.18, 0.004)
        line("x", zero, (x + 0.62, y - 0.18, 0.004), "1 .04 .02 1", 0.003)
        line("y", zero, (x, y + 0.16, 0.004), ".01 .72 .12 1", 0.003)
        line("z", zero, (x, y - 0.18, 0.27), ".02 .18 1 1", 0.003)
        for i in range(1, 7):
            v = x + i / 10
            line(
                str(i), (v, y - 0.198, 0.006), (v, y - 0.162, 0.006), "1 1 1 1", 0.0025
            )
        root.find("visual/global").attrib.update(azimuth="90", elevation="-31")
    elif stage == "position":
        pos = target.get("pos").split()
        pos[0] = f"{x + 0.30:.6g}"
        target.set("pos", " ".join(pos))
    elif stage == "mass":
        if not MINE.exists() or not check(MINE, 0.30, None):
            raise ValueError("먼저 position 단계를 완료하세요.")
        parcel.set("mass", "0.10")
    write_checked(root, MINE)
    if not check(
        MINE, 0.30 if stage != "axes" else None, 0.10 if stage == "mass" else None
    ):
        raise ValueError("기본 장면 검사 실패")


def attach_arm(root, x, z):
    """Use the bundled Menagerie SO-101. The host uses degrees, the arm uses radians."""
    # Use radians for the imported joint ranges and convert the host orientation.
    for node in root.iter():
        if node.get("euler"):
            node.set(
                "euler",
                " ".join(
                    str(math.radians(float(n))) for n in node.get("euler").split()
                ),
            )
    root.insert(0, ET.Element("compiler", angle="radian"))
    robot = ET.parse(ARM / "so101.xml").getroot()
    default = robot.find("default")
    # Keep the arm's mesh setting on the arm meshes only, not on the room objects.
    hull = default.find("mesh")
    default.remove(hull)
    for mesh in robot.findall("asset/mesh"):
        mesh.set("file", f"../robots/{ARM.name}/assets/" + mesh.get("file"))
        mesh.attrib.setdefault("maxhullvert", hull.get("maxhullvert"))
    root.find("asset").extend(robot.find("asset"))
    for tag in ("default", "contact", "actuator"):
        if robot.find(tag) is not None:
            root.append(robot.find(tag))
    base = robot.find("worldbody/body")
    # Stand beside the object and face it. At zero angles the arm is upright.
    yaw = math.atan2(-0.24, 0.21)
    base.set("pos", f"{x - 0.21:.5g} .24 {z}")
    base.set("quat", f"{math.cos(yaw / 2):.6g} 0 0 {math.sin(yaw / 2):.6g}")
    root.find("worldbody").append(base)


def build(room, item, arm, dest=ROOM):
    """Compose one of the prepared table scenes without modifying the originals."""
    x, z = TABLES[room]
    root = ET.parse(KIT / f"{room}_{item or 'hammer'}.xml").getroot()
    world = root.find("worldbody")
    if not item:
        world.remove(world.find("body[@name='hammer']"))
        assets = root.find("asset")
        for element in list(assets):
            if (
                element.get("file", "").startswith("gso/")
                or element.get("name") == "material_0"
            ):
                assets.remove(element)
    else:
        # Put the object on the table top, just above it, instead of dropping it.
        body = world.find(f"body[@name='{item}']")
        bx, by, _ = body.get("pos").split()
        body.set("pos", f"{bx} {by} {z + 0.005:.5f}")
    if arm:
        attach_arm(root, x, z)
    root.find("statistic").attrib.update(center=f"{x} 0 {z + 0.09:.5f}", extent="1.18")
    root.find("visual/global").attrib.update(azimuth="174", elevation="-23")
    root.set("model", f"{room} {item or 'empty'}" + (" SO-101" if arm else ""))
    write_checked(root, dest)


def verify_room(path, expected=None, require_arm=False):
    # build() records the chosen table, object and arm in the model name.
    # Keep this contract when checking edited and exported copies, too.
    parts = ET.parse(path).getroot().get("model", "").split()
    if (
        len(parts) not in (2, 3)
        or parts[0] not in TABLES
        or parts[1] not in ("empty", *ITEMS)
        or parts[2:] not in ([], ["SO-101"])
    ):
        raise ValueError(
            "지원하는 조합인지 확인하세요. 외부 애셋에는 별도 검사가 필요합니다."
        )
    room, item = parts[:2]
    item = None if item == "empty" else item
    arm = len(parts) == 3
    if expected is not None and ((expected or None) != item or arm != require_arm):
        raise ValueError("요청한 조합과 장면의 이름이 다릅니다.")
    m = mj.MjModel.from_xml_path(str(path))
    d = mj.MjData(m)
    names = {m.body(i).name: i for i in range(m.nbody)}
    if set(names).intersection(ITEMS) != ({item} if item else set()):
        raise ValueError("선택한 물체 또는 이름을 확인하세요.")
    if arm != (ARM_BASE in names):
        raise ValueError("선택한 로봇팔이 실제 장면과 일치하지 않습니다.")
    table = "table" if room == "kitchen" else "living_room_table_col"
    tables = {v for k, v in names.items() if k == table}
    base = names.get(ARM_BASE)
    if not tables or (
        base is not None and (m.body_parentid[base] != 0 or m.body_jntnum[base] != 0)
    ):
        raise ValueError("탁자 또는 로봇팔 고정 상태를 확인하세요.")
    first = None
    on_table = False
    hit_arm = False
    for _ in range(round(1 / m.opt.timestep)):
        mj.mj_step(m, d)
        on_table = False
        for c in d.contact:
            a, b = m.geom_bodyid[c.geom]
            if item and names[item] in (a, b):
                other = int(b if a == names[item] else a)
                if other in tables:
                    on_table = True
                    if first is None:
                        first = round(d.time - m.opt.timestep, 5)
                if base is not None and m.body_rootid[other] == base:
                    hit_arm = True
    mj.mj_forward(m, d)
    ok = not any(d.warning.number) and np.isfinite(d.qpos).all() and not hit_arm
    if item:
        ok = ok and on_table and first is not None and first > 0
    result = {
        "file": path.name,
        "object": item,
        "robot": base is not None,
        "mass_kg": round(float(m.body_mass[names[item]]), 5) if item else None,
        "first_table_contact_s": first,
        "on_table": on_table if item else None,
        "arm_object_contact": hit_arm,
        "seconds": round(float(d.time), 3),
        "passed": bool(ok),
    }
    print(json.dumps(result, ensure_ascii=False))
    if not ok:
        raise ValueError("탁자 접촉, 팔과 물체의 충돌 또는 물리 경고를 확인하세요.")
    return result


def record_room(expected, arm):
    report = ROOT / "outputs/my_room.json"
    report.parent.mkdir(exist_ok=True)
    try:
        result = verify_room(ROOM, expected, arm)
    except Exception as error:
        failed = {"file": ROOM.name, "passed": False, "errors": [str(error)]}
        report.write_text(
            json.dumps(failed, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        raise
    report.write_text(json.dumps(result, indent=2), encoding="utf-8")


def save(which, replace):
    """Build a portable folder, verify in isolation and keep previous exports."""
    out = ROOT / "my_env"
    dest = out / which
    source = MINE if which == "basic" else ROOM
    if not source.is_file():
        raise FileNotFoundError(source)
    if out.is_symlink() or dest.is_symlink():
        raise ValueError("링크 폴더에는 저장하지 않습니다.")
    if dest.exists() and not replace:
        raise FileExistsError(
            f"{dest} 가 있습니다. 기존 결과를 보관하고 갱신하려면 --update를 추가하세요."
        )
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        work = Path(tmp) / which
        work.mkdir()
        tree = ET.parse(source).getroot()
        for node in tree.iter():
            if "file" not in node.attrib:
                continue
            asset = (source.parent / node.get("file")).resolve()
            rel = asset.relative_to(ROOT)
            if rel.parts[0] not in ("mujoco-sampler", "robots", "scenes", "assets"):
                raise ValueError(f"수업 자료 범위 밖의 경로입니다. {rel}")
            if asset.suffix.lower() not in (
                ".png",
                ".obj",
                ".stl",
                ".msh",
                ".jpg",
                ".jpeg",
            ):
                raise ValueError(f"별도 내보내기가 필요한 형식입니다. {rel}")
            target = work / rel
            target.parent.mkdir(exist_ok=True, parents=True)
            shutil.copy2(asset, target)
            node.set("file", rel.as_posix())
        if which == "custom":
            for f in ("README.md", "LIBERO-LICENSE.txt", "GSO-MJCF-LICENSE.txt"):
                shutil.copy2(KIT / f, work / ("SOURCES.md" if f == "README.md" else f))
            if (work / "robots").exists():
                shutil.copy2(ARM / "LICENSE", work / "SO-101-LICENSE.txt")
                shutil.copy2(ROOT / "robots" / "SOURCE.md", work / "ROBOT.md")
        entry = work / source.name
        write_checked(tree, entry)
        if which == "basic":
            if not check(entry, None, None):
                raise ValueError("내보낸 장면 검사 실패")
        else:
            verify_room(entry)
        if dest.exists():
            backups = ROOT / "outputs" / "backups"
            backups.mkdir(parents=True, exist_ok=True)
            old = Path(tempfile.mkdtemp(dir=backups)) / which
            dest.rename(old)
            print("이전 결과", old)
        work.rename(dest)
    shutil.copy2(ROOT / "requirements.txt", out / "requirements.txt")
    (out / "README.md").write_text(
        "# 내가 만든 MuJoCo 장면\n\nPython 3.12 가상환경에 requirements.txt를 설치한 뒤 이 폴더에서 실행하세요.\n\n"
        + "".join(
            f"- `python -m mujoco.viewer --mjcf={name}`\n"
            for name in ("basic/my_scene.xml", "custom/my_room.xml")
            if (out / name).is_file()
        )
        + "\ncustom 폴더의 출처와 라이선스 파일을 유지하세요. 실습용으로 배치와 질량을 조정했습니다.\n",
        encoding="utf-8",
    )
    print("저장 완료", dest)


if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    commands = arg.add_subparsers(dest="task", required=True)
    for task in ("axes", "position", "mass", "verify-room"):
        commands.add_parser(task)
    scene = commands.add_parser("room")
    scene.add_argument("place", choices=TABLES)
    scene.add_argument("item", choices=("empty", *ITEMS))
    scene.add_argument("--arm", action="store_true")
    scene.add_argument("--update", action="store_true")
    export = commands.add_parser("save")
    export.add_argument("folder", choices=("basic", "custom"))
    export.add_argument("--update", action="store_true")
    args = arg.parse_args()
    if args.task == "save":
        save(args.folder, args.update)
    elif args.task in ("room", "verify-room"):
        obj = None
        if args.task == "room":
            obj = "" if args.item == "empty" else args.item
            if ROOM.exists():
                if not args.update:
                    arg.error(
                        "my_room.xml이 이미 있습니다. 이전 장면을 백업한 뒤 다시 구성하려면 --update를 추가하세요."
                    )
                folder = ROOT / "outputs" / "backups"
                folder.mkdir(exist_ok=True, parents=True)
                shutil.copy2(ROOM, Path(tempfile.mkdtemp(dir=folder)) / ROOM.name)
            build(args.place, obj, args.arm)
        record_room(obj, getattr(args, "arm", False))
    else:
        basic(args.task)
