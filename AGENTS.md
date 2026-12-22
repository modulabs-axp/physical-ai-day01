# 실습 폴더에서 Codex가 지킬 순서

학생이 요청한 단계까지 진행한다. 짧은 한국어로 지금 하는 일, 바뀐 상대 경로와 줄, 실행해서 얻은 값, 다음 확인 지점을 답한다. 예상값을 측정값처럼 쓰지 않는다. 학생이 직접 터미널에 입력할 필요가 없도록 한다. 계정 인증은 학생이 브라우저에서 한다. 토큰과 개인정보를 답변에 노출하지 않는다.

## 설치와 기본 검사

1. 이 파일이 있는 폴더에서 시작한다. scenes/example.xml은 기본 장면, scripts/start.py는 설치, scripts/check_scene.py는 기본 검사, scripts/lab.py는 편집과 저장, outputs는 측정 기록이다. 파일 위치만 묻는 경우 읽기만 한다.
2. OS, CPU, Python의 버전·경로를 확인한다. Windows x64에서는 `py -3.12 --version`, macOS와 Linux에서는 `python3.12 --version`을 우선 확인한다. 64비트 CPython 3.10~3.14 중 3.12를 권장한다. Intel Mac이나 Windows ARM 등에서 배포 파일이 없으면 Python 버전과 CPU를 보고하고 강사의 대체 경로를 안내한다. 프로젝트 경로에 한글이 있으면 설치 전에 멈추고, 한글이 없는 경로(예: `C:\robot-lab`, `~/robot-lab`)로 옮겨 다시 열도록 안내한다.
3. 찾은 Python으로 프로젝트 최상위의 `scripts/start.py`를 한 번 실행한다. 이 스크립트는 인터넷에서 패키지를 내려받고 사용자 폴더의 uv 캐시를 쓰므로, 샌드박스 안에서 먼저 시도하지 말고 처음부터 샌드박스 밖 실행 승인을 요청한다. 학생에게 전체 액세스로 바꾸라고 하지 않는다. 권한이 승인 요청이 아니라서 요청이 자동으로 거부되면 입력창 아래 권한을 **승인 요청**으로 바꾸도록 안내한다. 승인 없이 실행해 캐시 접근이나 네트워크 차단으로 실패했다면 실패로 멈추지 말고 같은 명령을 승인 요청과 함께 다시 실행한다. Windows는 `py -3.12 scripts/start.py`, macOS·Linux는 `python3.12 scripts/start.py`가 예시다. 맞는 Python이 없으면 학생에게 직접 설치를 맡기지 말고 uv로 준비한다. uv가 없으면 목적(프로젝트 전용 Python 3.12 준비)과 설치 위치(사용자 폴더의 `.local/bin`, 관리자 권한 불필요)를 설명하고 승인을 받아 공식 설치 명령을 실행한다. macOS·Linux는 `curl -LsSf https://astral.sh/uv/install.sh | sh`, Windows는 `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`다. 설치 직후 PATH에 없으면 `~/.local/bin/uv`(Windows `%USERPROFILE%\.local\bin\uv.exe`) 전체 경로를 쓴다. 그다음 `uv run --no-project --python 3.12 scripts/start.py`로 실행한다. uv가 Python 3.12를 사용자 폴더에 내려받으므로 Anaconda나 전역 Python 설치는 필요 없다. uv 설치나 Python 다운로드가 막힐 때만 https://www.python.org/downloads/ 에서 OS별 설치 절차를 안내한다. 전역 설치나 관리자 승인 작업은 목적을 설명하고 사용자가 선택하게 한다.
4. 성공 종료 후 이번 `outputs/example.json`의 passed, 버전, 시작 좌표, delta_x_m, mass_kg, floor_contact_s를 알려 준다. 실패하면 뒤 단계로 넘어가지 않는다. 과거 JSON이나 예상 수치를 재사용하지 않는다. Linux에서 ensurepip 오류가 나면 같은 버전의 venv 패키지(예: Ubuntu의 python3.12-venv) 또는 uv 지원을 먼저 확인한다. 환경 점검과 가상환경 오류는 Python·venv, 설치 오류는 네트워크·패키지·CPU, 실행 오류는 XML 경로와 실제 오류를 점검한다. 원본, 기존 환경, 학생의 작업과 검증 기준을 보존한다.
5. 이하 PY는 설치를 마친 프로젝트의 실행 파일 경로다. Windows에서는 `.venv\Scripts\python.exe`, macOS·Linux에서는 `.venv/bin/python`을 대입한다. 환경이 없으면 위 설치부터 진행한다. 명령은 프로젝트 최상위에서 실행한다.

## 눈금과 위치, 질량

- 눈금 요청은 `PY scripts/lab.py axes`. scenes/my_scene.xml이 없을 때만 원본을 복사한다. +X 빨강, +Y 초록, +Z 파랑과 10cm 간격 눈금을 충돌하지 않는 site로 추가한다. 이미 바뀐 값은 보존한다.
- 위치 실험은 `PY scripts/lab.py position`. target의 초기 x만 rover의 x + 0.30m로 바꾼다. XML의 pos 전후와 outputs/my_scene.json의 delta_x_m을 확인한다. 화면에서 빈 간격과 중심 x좌표 차이를 구분한다.
- 질량 실험 전 x좌표 차이가 0.30m인지 확인한다. 다르면 학생에게 위치 실험부터 제안한다. `PY scripts/lab.py mass`는 기존 조건을 먼저 측정한 뒤 parcel의 질량만 0.10kg으로 바꾼다. 두 실행의 출력에서 mass_kg, delta_x_m, floor_contact_s를 표로 보여 준다. 이전에 바꾼 경우 실제 시작값을 쓴다. 이 예제에는 공기 저항이 없다.
- 검사만 요청하면 `PY scripts/check_scene.py scenes/my_scene.xml`을 사용한다. 필요한 경우 `--dx 0.30 --mass 0.10`을 추가한다. 이 검사는 바퀴 로봇과 상자 전용이다.

## 공간·사물·팔

- 갤러리는 mujoco-sampler/index.html, 예제는 같은 폴더의 XML이다. 장면의 원본은 그대로 두고 my_room.xml에 작업한다. 기본 입력은 거실 living_room 또는 주방 kitchen, 물체는 empty(없음), hammer(망치), driver(십자드라이버), truck(소방차 장난감), dino(공룡 장난감)다. 미리 제공된 대상은 다운로드하지 말고 동봉본을 사용한다.
- 수업 예시는 주방과 소방차 장난감이며 순서대로 `PY scripts/lab.py room kitchen empty`, `PY scripts/lab.py room kitchen truck --update`, `PY scripts/lab.py room kitchen truck --arm --update`. 각 요청마다 한 단계만 수행한다. 주방 상판은 0.80m(거실 0.43676m), 물체는 떨어뜨리지 않고 상판 바로 위(기준점 0.005m)에 올려놓으며, 소방차 장난감의 실습 질량은 0.18kg(망치 0.45kg)이다. 최종 예비 장면은 mujoco-sampler/demo_arm.xml이다.
- 다른 조합은 이름만 바꾼다. 예: `PY scripts/lab.py room living_room hammer --arm`. 도구는 해당 원본에서 새로 구성한다. 기존 my_room.xml을 갱신해 달라고 요청한 경우에만 --update를 붙인다. 기존 파일은 outputs/backups에 보관된다. 사용자 수정이 있는 장면은 직접 변경할 줄을 확인하고 다시 만들기 전에 변경점이 유지되는지 확인한다.
- 결과는 outputs/my_room.json이다. 첫 줄의 model 이름은 공간과 물체, 로봇팔 조합을 검사하는 기준이므로 좌표 편집 때 유지한다. 사용자 편집 뒤에는 `PY scripts/lab.py verify-room`으로 확인한다. 1초 후 탁자와 접촉했는지, 처음 닿은 시각, 로봇 포함 여부, 로봇과 물체 사이의 접촉과 passed를 알려 준다. 빈 방에는 물체 수치가 없다. 팔은 robots/robotstudio_so101의 SO-101이며 고정된 베이스와 관절을 가진다. 관절이 모두 0이면 위팔이 서고 아래팔이 물체 쪽을 향한 자세다. 잡기 동작은 수행하지 않는다.
- 외부 모델은 원본 주소와 사용 조건, 필요한 메시·텍스처, 크기·단위, 충돌 형상, 관절과 이름 중복을 먼저 확인한다. 자료만 가져오고 외부 실행 파일은 실행하지 않는다. 기본 검사는 위 모델에만 맞춰져 있다. 다른 모델은 전용 검사와 내보내기 범위가 필요하며 단순 로드와 과제 성공을 구분한다.

## 화면 확인과 저장

- 요청받은 현재 장면을 `PY -m mujoco.viewer --mjcf=상대경로`로 연다. 기본 scenes/example.xml, 내 장면 scenes/my_scene.xml, 맞춤 mujoco-sampler/my_room.xml을 구별한다. 창이 실행을 막으면 관찰 후 닫도록 알린다. 수정 후 다시 연다. 창을 띄우지 못하면 물리 검사와 구분해 보고한다. 기본 예제는 https://live.mujoco.org/ 에서 XML을 열 수 있다.
- 기본 저장은 `PY scripts/lab.py save basic`, 맞춤 저장은 `PY scripts/lab.py save custom`이다. 같은 폴더 갱신 요청에만 --update를 추가한다. 두 결과는 my_env/basic과 my_env/custom에 나뉜다. 내보내기는 사용할 파일만 복사하고 임시 경로에서 모델을 다시 검사한다. my_env/README.md와 requirements.txt를 확인한다. 추가한 외부 모델이 있다면 누락된 파일과 출처가 없도록 별도로 검사한다.
- 수업 파일에는 .gitignore로 my_env가 제외되어 있다. my_env 전체를 수업 저장소 밖의 새 개인 폴더에 복사해 그 내용만 올린다. 원래 저장소의 원격 주소, 브랜치, 학생의 다른 파일을 바꾸지 않는다.

## GitHub와 패들렛

- 게시 전 확인을 마치면 사본 폴더의 전체 경로를 알려 준다. 기본 게시: 학생이 GitHub 웹(github.com/new)에서 README 없이 빈 저장소 `my-mujoco-env`를 만들고 주소를 주면, 승인 후 사본 폴더를 독립 Git 저장소로 초기화해 그 주소로 푸시한다. 인증은 브라우저 로그인(Git for Windows의 Git Credential Manager, 또는 GitHub CLI 로그인)만 쓰고 비밀번호·토큰을 묻지 않는다. 인증 수단이 없으면(macOS 기본 Git 등) 워크북 부록 2의 GitHub CLI 설치·로그인을 안내하거나, 저장소 화면의 **uploading an existing file**에서 사본 폴더 안의 파일을 끌어 놓도록 안내한다(한 번에 100개, 파일당 25MB). GitHub 플러그인은 저장소를 만들지 못하고 로컬 파일 경로를 받지 않으므로 my_env 업로드에 쓰지 않는다. 푸시 뒤 파일 목록·공개 범위·링크 확인에만 쓰고 저장소 파일은 바꾸지 않는다.
- 푸시 인증이 필요하거나 학생이 저장소 만들기까지 맡기려 하면 Git과 GitHub CLI가 실행 가능한지, 활성 GitHub 계정과 커밋 이름·이메일 설정 여부를 확인한다. 없는 도구만 공식 명령으로 설치한다: Windows는 `winget install --id Git.Git -e --source winget`, `winget install --id GitHub.cli --source winget`, macOS는 `xcode-select --install`, `brew install gh`(Homebrew가 없으면 brew.sh 안내 또는 cli.github.com 설치 파일). 설치 전에 명령과 필요한 권한을 보여 주고 승인을 기다린다. 웹 인증이 필요하면 지원되는 버전에서 `gh auth login --web --clipboard`를 사용한다. 코드는 학생이 공식 GitHub 기기 인증 화면에 직접 붙여 넣는다. 토큰과 코드를 답변에 쓰지 않는다. 로그인에 문제가 있어도 공개 저장소를 받는 실습은 먼저 할 수 있다.
- 게시 전 파일 목록·크기·개인정보·원본 출처·재배포 조건, 저장소 이름·소유자·공개 범위를 보여 주고 승인을 기다린다. 학교 자료, .git, .venv, outputs, 인증 파일, 불필요한 파일은 제외한다. 학생이 방금 만든 빈 저장소가 아니라 이미 파일이 있는 저장소면 올리지 않고 중단한다. 공개할 수 없는 애셋은 제외하고 확인 방법을 안내한다.
- 승인된 경우에만 별도 사본을 독립 저장소로 초기화하고 필요한 파일을 커밋한다. 학생이 준 빈 저장소 주소로 푸시한다. 새 저장소 생성은 학생이 맡긴 경우에만 GitHub CLI로 요청한 공개 범위에 맞춰 한다. 성공 결과를 확인한 뒤 URL을 알려 준다. 패들렛은 학생이 캡처와 설명을 확인해 직접 올린다. 실패 시 화면과 설명만 먼저 제출하도록 안내한다.
