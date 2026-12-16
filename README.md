# 컴퓨터 비전 입문: CMU 16-385 기반 한국어 독학 교과서

Carnegie Mellon University(CMU)의 대표 학부 컴퓨터 비전 강좌 **16-385: Computer Vision (Fall 2026, Instructor: Matthew O'Toole)** 공개 커리큘럼 구성을 참고하여, 한국어 입문자가 기초 영상 처리부터 3D 기하 복원, 딥러닝 인식, 비디오 추적, 물리 기반 형상 복원까지 한 흐름으로 독학할 수 있도록 집필한 순수 AsciiDoc 교과서입니다.

> **비제휴 및 저작권 고지 (Non-Affiliation Notice)**
>
> 본 저장소와 교재는 CMU 및 16-385 담당 교수진·조교진과 어떠한 공식 제휴나 승인 관계가 없는 **비공식 한국어 독학 입문서**입니다. 공개된 강의 일정 및 주제 구성(https://16385.courses.cs.cmu.edu/fall2026/)을 학습 목차의 나침반으로 삼았으며, 본문의 모든 설명, 수식 유도, ASCII 도식, 합성 데이터 기반 NumPy/PyTorch 코드, 실습 예제는 원본 슬라이드나 과제를 복제하지 않고 독자적으로 작성되었습니다.

---

## 통합 시나리오: 캠퍼스 비전 랩 (Campus Vision Lab)

이 책의 모든 장과 실습은 **캠퍼스 비전 랩(Campus Vision Lab)**이라는 하나의 일관된 시나리오로 이어집니다. 대학 캠퍼스 건물 벽면의 포스터, 광장의 조각상, 실내 복도 영상을 직접 다루며 다음 파이프라인을 단계적으로 완성합니다.

1. **Part 1 (영상 처리와 특징 추출)**: 벽면 포스터의 노이즈를 제거하고, 에지·직선·코너·특징 서술자를 추출합니다.
2. **Part 2 (2D/3D 기하 비전과 입체 복원)**: 포스터 위에 AR 영상을 정합하고, 두 시점 카메라와 스테레오로 조각상의 3D 점군을 복원합니다.
3. **Part 3 (인식, 신경망, 그리고 딥러닝 비전)**: Bag of Words부터 MLP, CNN, 탐지·세그멘테이션까지 캠퍼스 장면을 분류하고 인식합니다.
4. **Part 4 (비디오 해석과 물리 기반 비전)**: 복도 영상에서 움직이는 대상을 추적하고, 조명 변화로부터 조각상 표면의 3D 법선과 형상을 복원합니다.

---

## 책 구성 (4부 12장 + 6개 실습 + 2개 부록)

| 파일 | 구분 | 대응 강의 / 과제 | 핵심 주제 |
| :--- | :--- | :--- | :--- |
| `index.adoc` | 마스터 | — | 전체 책 메타데이터 및 `include::` 순서 |
| `00-preface.adoc` | 앞부분 | — | 머리말, 울트라 러닝 가이드, 비제휴 고지 |
| `00b-setup-and-python-warmup.adoc` | 워밍업 | PA 0 | Python/NumPy/OpenCV/PyTorch 환경, 배열·벡터화·SVD |
| `01-introduction-and-image-filtering.adoc` | 1장 | L01–L02 | 비전 개요, 점 처리, LSI, 합성곱 vs 상관, 가우시안, 소벨 |
| `02-pyramids-frequency-and-hough.adoc` | 2장 | L03–L04 | 피라미드, 에일리어싱, 2D FFT, Canny, 직선·원 허프 변환 |
| `03-corners-and-feature-descriptors.adoc` | 3장 | L05–L06 | Harris 코너, 다중 스케일, MOPS, GIST, Textons, HOG, SIFT |
| `L1-pa1-filtering-and-hough.adoc` | 실습 1 | PA 1 | Image Filtering and Hough Transform |
| `04-2d-transforms-and-homographies.adoc` | 4장 | L07–L08 | 사영 기하, 동차 좌표, 호모그래피, DLT, RANSAC, 평면 AR |
| `L2-pa2-homographies-and-ar.adoc` | 실습 2 | PA 2 | Augmented Reality with Planar Homographies |
| `05-camera-models-and-two-view-geometry.adoc` | 5장 | L09–L11 | 핀홀 카메라, `P=K[R\|t]`, 삼각측량, 에피폴라 기하, `E`/`F`, 8점 알고리즘 |
| `06-stereo-and-3d-reconstruction.adoc` | 6장 | L12 | 시차, 에피폴라 정류, SSD/NCC 블록 매칭, SGM, 3D 점군 |
| `L3-pa3-3d-reconstruction.adoc` | 실습 3 | PA 3 | 3D Reconstruction |
| `07-image-classification-and-bow.adoc` | 7장 | L13–L14 | Bag of Words, 필터 뱅크, K-means, SPM, k-NN, Naive Bayes, SVM |
| `L4-pa4-scene-recognition-bow.adoc` | 실습 4 | PA 4 | Scene Recognition with Bag of Words |
| `08-neural-networks-and-backprop.adoc` | 8장 | L15 | 퍼셉트론, MLP, 역전파, Softmax/Cross-Entropy, SGD, 수치 검증 |
| `09-cnns-detection-and-segmentation.adoc` | 9장 | L16–L17 | CNN, 수용 영역, 학습 기법, 세그멘테이션, 객체 탐지 |
| `L5-pa5-neural-networks.adoc` | 실습 5 | PA 5 | Neural Networks for Recognition |
| `10-optical-flow-and-video-tracking.adoc` | 10장 | L18–L20 | 옵티컬 플로우, LK, Horn-Schunck, 역합성 정렬, KLT, Mean-Shift |
| `L6-pa6-video-tracking.adoc` | 실습 6 | PA 6 | Video Tracking |
| `11-radiometry-and-reflectance.adoc` | 11장 | L21–L22 | 입체각, 복사조도/복사휘도, 람베르트/정반사, BRDF |
| `12-photometric-stereo-and-shape.adoc` | 12장 | L23 | 포토메트릭 스테레오, 프랑코-첼라파 적분, GBR 모호성, SfS |
| `A0-lecture-mapping-and-conventions.adoc` | 부록 A | L01–L23 | 23회 강의 및 PA0–PA6 대응표, NumPy/PyTorch 규약 치트시트 |
| `A1-ultralearning-playbook.adoc` | 부록 B | — | 6주/12주 울트라 러닝 로드맵, 90분 학습 사이클, 디버깅 체크리스트 |

---

## 빌드 및 실행 방법

### HTML 빌드 (Asciidoctor)

```bash
asciidoctor -a toc=left -o build/index.html index.adoc
```

PDF는 상위 [open-publishing-workspace](https://github.com/y30n9ju1v/open-publishing-workspace)의 통합 `asciidoc-typst` 파이프라인에서 생성합니다.

### Python 실습 환경

책의 모든 코드 예제는 외부 데이터셋 없이 CPU 환경의 Python 3.10+와 `numpy`만으로 즉시 실행되도록 설계되었습니다(일부 선택 심화 예제는 `torch`, `opencv-python` 활용).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install numpy scipy matplotlib opencv-python torch
```

자세한 집필 및 서식 규약은 [CONVENTIONS.md](CONVENTIONS.md)를 참고하십시오.
