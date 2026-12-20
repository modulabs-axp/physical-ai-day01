"""Load the student's actual MJCF, measure the initial state and test the drop."""

import argparse
import json
from pathlib import Path

import mujoco as mj
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def check(path, expected_x, expected_mass):
    model = mj.MjModel.from_xml_path(str(path))
    data = mj.MjData(model)
    mj.mj_forward(model, data)
    pos = data.body("target").xpos.copy()
    rover = data.body("rover").xpos.copy()
    offset = pos - rover
    mass = float(model.body("target").mass[0])
    floor = model.geom("floor").id
    parcel = model.geom("parcel").id
    hit = None
    for _ in range(round(1 / model.opt.timestep)):
        mj.mj_step(model, data)
        if hit is None and any(
            {c.geom1, c.geom2} == {floor, parcel} for c in data.contact
        ):
            hit = round(data.time - model.opt.timestep, 5)
    mj.mj_forward(model, data)
    end_z = float(data.body("target").xpos[2])
    failures = []
    if hit is None or hit <= 0 or not end_z < pos[2]:
        failures.append("블록이 공중에서 출발해 1초 안에 바닥에 닿았는지 확인하세요.")
    if not np.isfinite(data.qpos).all() or any(w.number for w in data.warning):
        failures.append("물리 계산 중 경고가 발생했습니다.")
    if expected_x is not None and not np.isclose(offset[0], expected_x, atol=1e-6):
        failures.append(f"로봇과 블록 중심의 x 좌표 차이가 {expected_x} m와 다릅니다.")
    if expected_mass is not None and not np.isclose(mass, expected_mass, atol=1e-6):
        failures.append(f"블록 질량이 {expected_mass} kg과 다릅니다.")
    report = {
        "scene": path.name,
        "mujoco": mj.__version__,
        "rover_m": rover.tolist(),
        "target_m": pos.tolist(),
        "delta_x_m": round(float(offset[0]), 6),
        "mass_kg": mass,
        "floor_contact_s": hit,
        "final_z_m": round(end_z, 6),
        "passed": not failures,
        "errors": failures,
    }
    output = ROOT / "outputs" / (path.stem + ".json")
    output.parent.mkdir(exist_ok=True)
    output.write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False), flush=True)
    print("기록:", output)
    return not failures


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("scene", type=Path)
    parser.add_argument("--dx", type=float, help="Expected difference in x (m)")
    parser.add_argument("--mass", type=float, help="Expected target mass (kg)")
    args = parser.parse_args()
    if not check(args.scene.resolve(), args.dx, args.mass):
        raise SystemExit(1)
