# MuJoCo 장면 8개
이 폴더의 index.html을 브라우저에서 열어 파일명을 확인하세요. 이 HTML은 미리보기입니다. 실제 시뮬레이션은 MuJoCo에서 XML을 열어 실행하세요. 인터넷 없이도 동작합니다.

MuJoCo가 설치된 Python 환경이라면 이 폴더에서 다음 예시를 실행합니다.

    python -m mujoco.viewer --mjcf=kitchen_truck.xml

프로젝트의 가상환경을 써도 됩니다. check_scene.py는 로봇과 상자용이므로 이 장면에는 사용하지 않습니다. 개별 XML과 lib, gso 폴더의 상대 경로를 유지하세요. results.json은 MuJoCo 3.16.0에서 1초씩 실행한 측정값입니다. first_contact_s는 처음으로 접촉이 관측된 계산 단계의 시작 시각입니다. final_z_m은 물체의 기준점 높이입니다.

## 원본 및 변경 사항
- LIBERO · © 2023 Lifelong Robot Learning · MIT · LIBERO-LICENSE.txt
  https://github.com/Lifelong-Robot-Learning/LIBERO/tree/8f1084e3132a39270c3a13ebe37270a43ece2a01/libero/libero/assets/scenes
  libero_kitchen_tabletop_base_style.xml 및 libero_living_room_tabletop_base_style.xml에 물체를 넣고, 파일 경로와 카메라·조명, 충돌 형상 투명도를 조정했습니다.
- Google Scanned Objects · © 2020 Google LLC · OBJ와 PNG는 CC BY 4.0
  https://creativecommons.org/licenses/by/4.0/
  https://research.google/blog/scanned-objects-by-google-research-a-dataset-of-3d-scanned-common-household-items/
- MuJoCo용 변환 · © 2022 Kevin Zakka · MJCF는 MIT · GSO-MJCF-LICENSE.txt
  https://github.com/kevinzakka/mujoco_scanned_objects
  메시와 텍스처는 변환 저장소의 파일을 그대로 사용했습니다. 물체 MJCF는 단일 강체가 움직이도록 자유 관절을 넣고, 자세·밀도·충돌 형상의 표시 방식을 변경했습니다. 실습 질량은 가정한 값입니다. 미리보기는 이 장면들로 렌더링했습니다.

- 망치 https://github.com/kevinzakka/mujoco_scanned_objects/tree/6ff8d275cebfd5b47e49685e3cfbe64b20e49a3c/models/Cole_Hardware_Hammer_Black
- 십자드라이버 https://github.com/kevinzakka/mujoco_scanned_objects/tree/6ff8d275cebfd5b47e49685e3cfbe64b20e49a3c/models/Craftsman_Grip_Screwdriver_Phillips_Cushion
- 소방차 장난감 https://github.com/kevinzakka/mujoco_scanned_objects/tree/6ff8d275cebfd5b47e49685e3cfbe64b20e49a3c/models/FIRE_TRUCK
- 공룡 장난감 https://github.com/kevinzakka/mujoco_scanned_objects/tree/6ff8d275cebfd5b47e49685e3cfbe64b20e49a3c/models/Dino_3

## 로봇팔과 주방을 합친 예시 장면

수업 폴더에 있는 demo_arm.xml은 주방과 소방차 장난감을 바탕으로 SO-101 로봇팔을 탁자 위에 배치했습니다. 소방차 장난감은 탁자 위에 올려놓았습니다. 상위 폴더의 robots/robotstudio_so101/assets 파일도 필요합니다. 출처와 변경점은 robots/SOURCE.md에 있습니다. 이 파일은 원래 8개 장면 외에 추가한 완성 예시입니다.
