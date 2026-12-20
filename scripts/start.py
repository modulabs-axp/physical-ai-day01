"""Day 1 setup. Only install into the project virtual environment."""

import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV = ROOT / ".venv"
PYTHON = ENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
REQUIREMENTS = ROOT / "requirements.txt"
CHECK = ROOT / "scripts" / "check_scene.py"
EXAMPLE = ROOT / "scenes" / "example.xml"


def run(*command):
    subprocess.run([str(arg) for arg in command], cwd=ROOT, check=True)


def preflight():
    print(
        platform.system(), platform.machine(), platform.python_version(), sys.executable
    )
    print("프로젝트", ROOT)
    if not (3, 10) <= sys.version_info[:2] <= (3, 14) or sys.maxsize <= 2**32:
        raise RuntimeError("수업 권장 버전인 64비트 Python 3.12로 다시 실행하세요.")
    for path in [CHECK, EXAMPLE, REQUIREMENTS]:
        if not path.is_file():
            raise FileNotFoundError(path)
    if ENV.is_symlink() or ENV.resolve() != ENV:
        raise RuntimeError(".venv가 다른 위치를 가리킵니다. 새 폴더에서 실행하세요.")


def verify_env():
    if not PYTHON.is_file() or not (ENV / "pyvenv.cfg").is_file():
        raise RuntimeError(
            "프로젝트 가상환경이 불완전합니다. 새 폴더에 프로젝트를 다시 받아 실행하세요."
        )
    run(
        PYTHON,
        "-I",
        "-c",
        """
import sys, pathlib
if sys.prefix == sys.base_prefix or pathlib.Path(sys.prefix).resolve() != pathlib.Path(sys.argv[1]):
    sys.exit("Wrong Python environment")
print("Python:", sys.executable)
""",
        ENV,
    )


def make_env():
    if not ENV.exists():
        run(sys.executable, "-I", "-m", "venv", "--without-pip", ENV)
    verify_env()


def install():
    verify_env()
    version = REQUIREMENTS.read_text(encoding="utf-8").strip().split("==")[1]
    test = [
        "-I",
        "-c",
        "import mujoco,sys; sys.exit(mujoco.__version__ != sys.argv[1])",
        version,
    ]
    if subprocess.run(
        [str(PYTHON), *test], check=False, stderr=subprocess.DEVNULL
    ).returncode:
        args = ["--only-binary", ":all:", "-r", REQUIREMENTS]
        uv = shutil.which("uv")
        if uv:
            run(uv, "pip", "install", "--python", PYTHON, *args)
        elif not subprocess.run(
            [str(PYTHON), "-I", "-m", "ensurepip", "--version"],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        ).returncode:
            run(PYTHON, "-I", "-m", "ensurepip", "--upgrade")
            run(PYTHON, "-I", "-m", "pip", "--isolated", "install", *args)
        else:
            raise RuntimeError(
                "Python의 ensurepip와 uv를 찾을 수 없습니다. "
                "Linux는 사용 중인 Python과 같은 버전의 venv 패키지를 확인하세요. "
                "또는 uv 설치 후 이 절차를 다시 실행하세요."
            )
    run(PYTHON, *test)
    print("MuJoCo", version)


def simulate():
    run(PYTHON, "-I", CHECK, EXAMPLE, "--dx", "0.50", "--mass", "0.20")


if __name__ == "__main__":
    steps = [
        ("환경 점검", preflight),
        ("가상환경", make_env),
        ("MuJoCo 설치 및 확인", install),
        ("예제 시뮬레이션", simulate),
    ]
    for number, (title, step) in enumerate(steps, start=1):
        print(f"[{number}/4] {title}", flush=True)
        try:
            step()
        except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
            print(f"중단 · {number}단계 {title} · {error}", file=sys.stderr)
            print("원인을 해결한 뒤 같은 명령으로 다시 실행하세요.", file=sys.stderr)
            sys.exit(1)
    print("준비 완료 · outputs/example.json에서 실제 측정값을 확인하세요.")
