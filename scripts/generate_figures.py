#!/usr/bin/env python3
"""Generate clean, consistent vector SVG figures for the Computer Vision textbook."""

from __future__ import annotations

import math
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent.parent / "images"
OUT_DIR.mkdir(parents=True, exist_ok=True)

STYLE = """
  <style>
    .bg { fill: #ffffff; }
    .panel { fill: #f8fafc; stroke: #cbd5e1; stroke-width: 1.5; rx: 10; }
    .title { font-family: 'Noto Sans KR', 'Apple SD Gothic Neo', sans-serif; font-size: 15px; font-weight: 700; fill: #0f172a; }
    .subtitle { font-family: 'Noto Sans KR', 'Apple SD Gothic Neo', sans-serif; font-size: 13px; font-weight: 700; fill: #1e293b; }
    .label { font-family: 'Noto Sans KR', 'Apple SD Gothic Neo', sans-serif; font-size: 12px; fill: #334155; }
    .small { font-family: 'Noto Sans KR', 'Apple SD Gothic Neo', sans-serif; font-size: 11px; fill: #475569; }
    .math { font-family: 'Times New Roman', Georgia, serif; font-style: italic; font-size: 13px; fill: #0f172a; }
    .code { font-family: 'SFMono-Regular', Menlo, monospace; font-size: 11px; fill: #1e293b; }
    .axis { stroke: #64748b; stroke-width: 1.5; }
    .grid { stroke: #e2e8f0; stroke-width: 1; }
    .blue { stroke: #2563eb; fill: none; stroke-width: 2.2; }
    .teal { stroke: #0d9488; fill: none; stroke-width: 2.2; }
    .amber { stroke: #d97706; fill: none; stroke-width: 2.2; }
    .red { stroke: #dc2626; fill: none; stroke-width: 2.2; }
    .dashed { stroke-dasharray: 5,4; }
  </style>
  <defs>
    <marker id="arr-slate" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#475569"/>
    </marker>
    <marker id="arr-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#2563eb"/>
    </marker>
    <marker id="arr-teal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0d9488"/>
    </marker>
    <marker id="arr-amber" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#d97706"/>
    </marker>
    <marker id="arr-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#dc2626"/>
    </marker>
  </defs>
"""


def wrap_svg(width: int, height: int, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}">\n'
        f"{STYLE}\n"
        f'<rect class="bg" x="0" y="0" width="{width}" height="{height}"/>\n'
        f"{body}\n</svg>\n"
    )


def fig02_hough() -> str:
    # Compute 3 sine curves rho = x cos(theta) + y sin(theta) intersecting at theta*=45 deg, rho*=50
    # Points on x*cos45 + y*sin45 = 50 -> x + y = 70.71
    pts = [(10, 60.71, "#2563eb", "P1"), (35, 35.71, "#0d9488", "P2"), (60, 10.71, "#d97706", "P3")]
    paths = []
    ox, oy = 435, 195  # origin of right plot (theta=0..180 -> x=435..735, rho=-80..80 -> y=275..115)
    for x, y, color, name in pts:
        d_parts = []
        for deg in range(0, 181, 4):
            rad = math.radians(deg)
            rho = x * math.cos(rad) + y * math.sin(rad)
            px = ox + deg * (300.0 / 180.0)
            py = oy - rho * (75.0 / 80.0)
            cmd = "M" if deg == 0 else "L"
            d_parts.append(f"{cmd} {px:.1f} {py:.1f}")
        paths.append(f'<path d="{" ".join(d_parts)}" fill="none" stroke="{color}" stroke-width="2.2"/>')
    # Intersection at theta=45 deg, rho=50
    ix = ox + 45 * (300.0 / 180.0)
    iy = oy - 50 * (75.0 / 80.0)

    body = f"""
  <rect class="panel" x="15" y="15" width="355" height="290"/>
  <text class="subtitle" x="35" y="42">1. 영상 공간 (Image Space: x, y)</text>
  <line class="axis" x1="60" y1="265" x2="335" y2="265" marker-end="url(#arr-slate)"/>
  <line class="axis" x1="60" y1="265" x2="60" y2="65" marker-end="url(#arr-slate)"/>
  <text class="math" x="342" y="270">x</text>
  <text class="math" x="55" y="56">y</text>

  <!-- Line x + y = const -->
  <line x1="95" y1="85" x2="295" y2="245" stroke="#1e293b" stroke-width="2.5"/>
  <!-- Normal from origin -->
  <line x1="60" y1="265" x2="178" y2="152" stroke="#dc2626" stroke-width="2" stroke-dasharray="5,3" marker-end="url(#arr-red)"/>
  <path d="M 96 265 A 36 36 0 0 0 86 240" fill="none" stroke="#dc2626" stroke-width="1.6"/>
  <text class="math" x="100" y="254" fill="#dc2626">θ</text>
  <text class="math" x="108" y="198" fill="#dc2626">ρ</text>
  <!-- Right angle mark -->
  <polyline points="170,159 178,167 186,159" fill="none" stroke="#dc2626" stroke-width="1.3"/>

  <!-- 3 collinear points -->
  <circle cx="130" cy="113" r="5.5" fill="#2563eb"/>
  <text class="label" x="138" y="108" fill="#2563eb">P1</text>
  <circle cx="195" cy="165" r="5.5" fill="#0d9488"/>
  <text class="label" x="204" y="160" fill="#0d9488">P2</text>
  <circle cx="260" cy="217" r="5.5" fill="#d97706"/>
  <text class="label" x="268" y="212" fill="#d97706">P3</text>
  <text class="small" x="35" y="292">직선 방정식: ρ = x cos θ + y sin θ</text>

  <!-- Arrow between panels -->
  <line x1="376" y1="160" x2="404" y2="160" stroke="#2563eb" stroke-width="2.5" marker-end="url(#arr-blue)"/>

  <!-- Right Panel: Hough Space -->
  <rect class="panel" x="410" y="15" width="375" height="290"/>
  <text class="subtitle" x="430" y="42">2. 극좌표 허프 공간 (Hough Space: θ, ρ)</text>
  <line class="axis" x1="435" y1="195" x2="755" y2="195" marker-end="url(#arr-slate)"/>
  <line class="axis" x1="435" y1="275" x2="435" y2="80" marker-end="url(#arr-slate)"/>
  <text class="math" x="762" y="199">θ</text>
  <text class="math" x="429" y="72">ρ</text>
  <text class="small" x="432" y="212">0°</text>
  <text class="small" x="577" y="212">90°</text>
  <text class="small" x="720" y="212">180°</text>

  {''.join(paths)}

  <!-- Intersection peak -->
  <circle cx="{ix:.1f}" cy="{iy:.1f}" r="6" fill="#dc2626" stroke="#ffffff" stroke-width="2"/>
  <line x1="{ix:.1f}" y1="{iy:.1f}" x2="{ix:.1f}" y2="195" stroke="#dc2626" stroke-width="1.2" stroke-dasharray="3,3"/>
  <text class="small" x="{ix+10:.1f}" y="{iy-8:.1f}" fill="#dc2626" font-weight="700">투표 교점 (θ*, ρ*)</text>
  <text class="small" x="430" y="292">주의: 경계에서 (ρ, 0°) ≡ (-ρ, 180°) 대척점 등가 처리 필수</text>
"""
    return wrap_svg(800, 320, body)


def fig04_homography() -> str:
    body = """
  <!-- Left: Planar Homography -->
  <rect class="panel" x="15" y="15" width="360" height="295"/>
  <text class="subtitle" x="33" y="42">1. 평면 호모그래피 사영 변환 (x' ~ H x)</text>

  <!-- Tilted poster quad -->
  <polygon points="48,105 155,82 175,215 62,238" fill="#dbeafe" stroke="#2563eb" stroke-width="2"/>
  <line x1="101" y1="93" x2="118" y2="226" stroke="#93c5fd" stroke-width="1.2"/>
  <line x1="55" y1="171" x2="165" y2="148" stroke="#93c5fd" stroke-width="1.2"/>
  <circle cx="48" cy="105" r="4" fill="#dc2626"/>
  <circle cx="155" cy="82" r="4" fill="#dc2626"/>
  <circle cx="175" cy="215" r="4" fill="#dc2626"/>
  <circle cx="62" cy="238" r="4" fill="#dc2626"/>
  <text class="small" x="58" y="262">기울어진 원본 (4쌍 대응점)</text>

  <!-- Arrow H -->
  <line x1="185" y1="158" x2="228" y2="158" stroke="#2563eb" stroke-width="2.2" marker-end="url(#arr-blue)"/>
  <text class="math" x="198" y="148" fill="#2563eb" font-weight="700">H</text>

  <!-- Rectified poster -->
  <rect x="242" y="96" width="108" height="126" fill="#ccfbf1" stroke="#0d9488" stroke-width="2"/>
  <line x1="296" y1="96" x2="296" y2="222" stroke="#5eead4" stroke-width="1.2"/>
  <line x1="242" y1="159" x2="350" y2="159" stroke="#5eead4" stroke-width="1.2"/>
  <circle cx="242" cy="96" r="4" fill="#dc2626"/>
  <circle cx="350" cy="96" r="4" fill="#dc2626"/>
  <circle cx="350" cy="222" r="4" fill="#dc2626"/>
  <circle cx="242" cy="222" r="4" fill="#dc2626"/>
  <text class="small" x="245" y="262">정면 보정 (Rectified)</text>
  <text class="small" x="33" y="294">8 자유도(DOF): 최소 4쌍의 비공선 대응점으로 결정</text>

  <!-- Right: Forward vs Inverse Warping -->
  <rect class="panel" x="395" y="15" width="390" height="295"/>
  <text class="subtitle" x="415" y="42">2. 순방향 워핑 vs 역방향 워핑 (표준)</text>

  <!-- Forward box -->
  <rect x="415" y="58" width="350" height="102" fill="#fff1f2" stroke="#fecdd3" stroke-width="1.3" rx="6"/>
  <text class="label" x="428" y="79" fill="#be123c" font-weight="700">순방향 (Forward: x' = H x) — 구멍(Hole) 발생</text>
  <!-- Src grid -->
  <rect x="435" y="92" width="54" height="54" fill="#ffffff" stroke="#94a3b8"/>
  <circle cx="449" cy="106" r="3" fill="#2563eb"/><circle cx="475" cy="106" r="3" fill="#2563eb"/>
  <circle cx="449" cy="132" r="3" fill="#2563eb"/><circle cx="475" cy="132" r="3" fill="#2563eb"/>
  <line x1="502" y1="119" x2="555" y2="119" stroke="#dc2626" stroke-width="2" marker-end="url(#arr-red)"/>
  <text class="small" x="518" y="111" fill="#dc2626">H</text>
  <!-- Dst grid with holes -->
  <rect x="570" y="92" width="72" height="54" fill="#ffffff" stroke="#94a3b8"/>
  <rect x="570" y="92" width="18" height="18" fill="#bfdbfe" stroke="#94a3b8"/>
  <rect x="588" y="92" width="18" height="18" fill="#1e293b" stroke="#94a3b8"/>
  <rect x="606" y="92" width="18" height="18" fill="#bfdbfe" stroke="#94a3b8"/>
  <rect x="624" y="110" width="18" height="18" fill="#1e293b" stroke="#94a3b8"/>
  <rect x="588" y="128" width="18" height="18" fill="#bfdbfe" stroke="#94a3b8"/>
  <text class="small" x="652" y="114" fill="#be123c">빈 검은 픽셀</text>
  <text class="small" x="652" y="131" fill="#be123c">(Hole) 발생!</text>

  <!-- Inverse box -->
  <rect x="415" y="172" width="350" height="122" fill="#f0fdf4" stroke="#bbf7d0" stroke-width="1.3" rx="6"/>
  <text class="label" x="428" y="193" fill="#15803d" font-weight="700">역방향 (Inverse: x = H⁻¹ x') — 빈칸 없이 매끈함</text>
  <!-- Src with bilinear 4 neighbors -->
  <rect x="435" y="206" width="66" height="66" fill="#ffffff" stroke="#94a3b8"/>
  <line x1="468" y1="206" x2="468" y2="272" stroke="#cbd5e1"/><line x1="435" y1="239" x2="501" y2="239" stroke="#cbd5e1"/>
  <circle cx="452" cy="223" r="3.5" fill="#0d9488"/><circle cx="484" cy="223" r="3.5" fill="#0d9488"/>
  <circle cx="452" cy="255" r="3.5" fill="#0d9488"/><circle cx="484" cy="255" r="3.5" fill="#0d9488"/>
  <circle cx="472" cy="233" r="4.5" fill="#d97706"/>
  <text class="small" x="428" y="286" fill="#0f766e">이중선형 보간 (4이웃)</text>

  <line x1="566" y1="239" x2="512" y2="239" stroke="#0d9488" stroke-width="2.2" marker-end="url(#arr-teal)"/>
  <text class="small" x="526" y="230" fill="#0f766e" font-weight="700">H⁻¹</text>

  <!-- Dst dense grid -->
  <rect x="576" y="206" width="66" height="66" fill="#ccfbf1" stroke="#0d9488" stroke-width="1.5"/>
  <circle cx="609" cy="239" r="4" fill="#0f766e"/>
  <text class="small" x="652" y="234" fill="#15803d">모든 정수 픽셀</text>
  <text class="small" x="652" y="251" fill="#15803d">(x', y') 채움</text>
"""
    return wrap_svg(800, 325, body)


def fig05_epipolar() -> str:
    body = """
  <rect class="panel" x="15" y="15" width="770" height="330"/>
  <text class="title" x="35" y="42">두 시점 에피폴라 기하 (Epipolar Geometry: x₂ᵀ F x₁ = 0)</text>

  <!-- Epipolar Plane triangle (C1, C2, X) -->
  <polygon points="140,285 660,285 415,78" fill="#eff6ff" stroke="#93c5fd" stroke-width="1.5" opacity="0.85"/>
  <text class="label" x="360" y="152" fill="#1d4ed8" font-weight="700">에피폴라 평면 (Epipolar Plane)</text>

  <!-- Left Image Plane I1 -->
  <polygon points="195,140 280,160 280,295 195,275" fill="#ffffff" stroke="#2563eb" stroke-width="2" opacity="0.92"/>
  <text class="label" x="200" y="132" fill="#2563eb" font-weight="700">이미지 평면 I₁</text>

  <!-- Right Image Plane I2 -->
  <polygon points="520,160 605,140 605,275 520,295" fill="#ffffff" stroke="#0d9488" stroke-width="2" opacity="0.92"/>
  <text class="label" x="525" y="132" fill="#0d9488" font-weight="700">이미지 평면 I₂</text>

  <!-- Baseline C1 to C2 -->
  <line x1="140" y1="285" x2="660" y2="285" stroke="#475569" stroke-width="2" stroke-dasharray="6,4"/>
  <text class="label" x="355" y="306" fill="#334155">베이스라인 (Baseline B)</text>

  <!-- Rays C1->X and C2->X -->
  <line x1="140" y1="285" x2="415" y2="78" stroke="#2563eb" stroke-width="2.2"/>
  <line x1="660" y1="285" x2="415" y2="78" stroke="#0d9488" stroke-width="2.2"/>

  <!-- Epipolar lines on I1 and I2 -->
  <line x1="215" y1="260" x2="268" y2="188" stroke="#dc2626" stroke-width="2.2"/>
  <line x1="585" y1="260" x2="532" y2="188" stroke="#dc2626" stroke-width="2.5"/>
  <text class="small" x="545" y="218" fill="#dc2626" font-weight="700">에피폴라 선 l₂ = F x₁</text>
  <text class="small" x="172" y="205" fill="#dc2626">l₁ = Fᵀ x₂</text>

  <!-- Camera centers C1, C2 -->
  <circle cx="140" cy="285" r="6" fill="#1e293b"/>
  <text class="subtitle" x="108" y="308">C₁ (원점)</text>
  <circle cx="660" cy="285" r="6" fill="#1e293b"/>
  <text class="subtitle" x="636" y="308">C₂ = -Rᵀt</text>

  <!-- Epipoles e1, e2 -->
  <circle cx="240" cy="285" r="4.5" fill="#d97706"/>
  <text class="label" x="232" y="274" fill="#b45309" font-weight="700">e₁</text>
  <circle cx="560" cy="285" r="4.5" fill="#d97706"/>
  <text class="label" x="553" y="274" fill="#b45309" font-weight="700">e₂</text>

  <!-- Projected points x1, x2 -->
  <circle cx="252" cy="200" r="5" fill="#2563eb"/>
  <text class="label" x="259" y="198" fill="#2563eb" font-weight="700">x₁</text>
  <circle cx="548" cy="200" r="5" fill="#0d9488"/>
  <text class="label" x="530" y="198" fill="#0d9488" font-weight="700">x₂</text>

  <!-- 3D Point X -->
  <circle cx="415" cy="78" r="6.5" fill="#dc2626"/>
  <text class="subtitle" x="427" y="82" fill="#dc2626">3D 점 X</text>

  <!-- Bottom note -->
  <text class="small" x="35" y="334">핵심 제약: I₁의 점 x₁에 대응하는 점 x₂는 I₂ 전체(2D)가 아니라 오직 에피폴라 선 l₂ = F x₁ (1D) 위에만 존재합니다.</text>
"""
    return wrap_svg(800, 360, body)


def fig06_stereo() -> str:
    body = """
  <!-- Left: Triangulation & Disparity -->
  <rect class="panel" x="15" y="15" width="380" height="305"/>
  <text class="subtitle" x="33" y="42">1. 정류된 평행 광축 스테레오 (d = x_L - x_R = fB / Z)</text>

  <!-- 3D point P -->
  <circle cx="170" cy="78" r="6" fill="#dc2626"/>
  <text class="label" x="182" y="82" fill="#dc2626" font-weight="700">P(X, Y, Z)</text>

  <!-- Depth Z bracket -->
  <line x1="65" y1="78" x2="65" y2="265" stroke="#475569" stroke-width="1.5" marker-start="url(#arr-slate)" marker-end="url(#arr-slate)"/>
  <text class="math" x="48" y="176" font-weight="700">Z</text>

  <!-- Image plane line (focal length f above centers) -->
  <line x1="90" y1="210" x2="180" y2="210" stroke="#2563eb" stroke-width="2.5"/>
  <line x1="230" y1="210" x2="320" y2="210" stroke="#0d9488" stroke-width="2.5"/>
  <line x1="340" y1="210" x2="340" y2="265" stroke="#64748b" stroke-width="1.4" marker-start="url(#arr-slate)" marker-end="url(#arr-slate)"/>
  <text class="math" x="348" y="242">f</text>

  <!-- Optical axes -->
  <line x1="135" y1="265" x2="135" y2="100" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="4,3"/>
  <line x1="275" y1="265" x2="275" y2="100" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="4,3"/>

  <!-- Rays -->
  <line x1="170" y1="78" x2="135" y2="265" stroke="#2563eb" stroke-width="2"/>
  <line x1="170" y1="78" x2="275" y2="265" stroke="#0d9488" stroke-width="2"/>

  <!-- Projection dots x_L, x_R -->
  <circle cx="145" cy="210" r="4" fill="#2563eb"/>
  <text class="small" x="148" y="202" fill="#2563eb" font-weight="700">x_L</text>
  <circle cx="244" cy="210" r="4" fill="#0d9488"/>
  <text class="small" x="220" y="202" fill="#0d9488" font-weight="700">x_R</text>

  <!-- Camera centers and Baseline B -->
  <circle cx="135" cy="265" r="5" fill="#1e293b"/>
  <circle cx="275" cy="265" r="5" fill="#1e293b"/>
  <line x1="135" y1="265" x2="275" y2="265" stroke="#d97706" stroke-width="2.2"/>
  <text class="label" x="172" y="284" fill="#b45309" font-weight="700">베이스라인 B</text>
  <text class="small" x="115" y="284">C_L</text>
  <text class="small" x="282" y="284">C_R</text>
  <text class="small" x="33" y="308">가까울수록 시차 d↑, 멀수록 d↓ (깊이 오차 ∝ Z²)</text>

  <!-- Right: Rectification before/after -->
  <rect class="panel" x="415" y="15" width="370" height="305"/>
  <text class="subtitle" x="435" y="42">2. 에피폴라 정류 (2D → 1D 수평 스캔라인)</text>

  <!-- Before -->
  <text class="small" x="435" y="68" fill="#be123c" font-weight="700">정류 전: 기울어진 에피폴라 선</text>
  <rect x="435" y="76" width="135" height="82" fill="#ffffff" stroke="#94a3b8" stroke-width="1.5"/>
  <line x1="435" y1="95" x2="570" y2="128" stroke="#f87171" stroke-width="1.5" stroke-dasharray="4,3"/>
  <line x1="435" y1="125" x2="570" y2="152" stroke="#f87171" stroke-width="1.5" stroke-dasharray="4,3"/>
  <circle cx="485" cy="107" r="4" fill="#2563eb"/>

  <rect x="615" y="76" width="135" height="82" fill="#ffffff" stroke="#94a3b8" stroke-width="1.5"/>
  <line x1="615" y1="118" x2="750" y2="88" stroke="#f87171" stroke-width="1.5" stroke-dasharray="4,3"/>
  <line x1="615" y1="148" x2="750" y2="115" stroke="#f87171" stroke-width="1.5" stroke-dasharray="4,3"/>
  <circle cx="660" cy="108" r="4" fill="#0d9488"/>

  <!-- Down arrow H_L, H_R -->
  <line x1="592" y1="164" x2="592" y2="194" stroke="#2563eb" stroke-width="2.2" marker-end="url(#arr-blue)"/>
  <text class="small" x="602" y="183" fill="#2563eb" font-weight="700">정류 호모그래피 H_L, H_R</text>

  <!-- After -->
  <text class="small" x="435" y="206" fill="#15803d" font-weight="700">정류 후: 같은 행(y_L = y_R)에서 1D 탐색</text>
  <rect x="435" y="214" width="135" height="82" fill="#f0fdf4" stroke="#0d9488" stroke-width="1.5"/>
  <line x1="435" y1="242" x2="570" y2="242" stroke="#16a34a" stroke-width="1.8"/>
  <line x1="435" y1="268" x2="570" y2="268" stroke="#86efac" stroke-width="1.4"/>
  <circle cx="515" cy="242" r="4.5" fill="#2563eb"/>

  <rect x="615" y="214" width="135" height="82" fill="#f0fdf4" stroke="#0d9488" stroke-width="1.5"/>
  <line x1="615" y1="242" x2="750" y2="242" stroke="#16a34a" stroke-width="1.8"/>
  <line x1="615" y1="268" x2="750" y2="268" stroke="#86efac" stroke-width="1.4"/>
  <circle cx="670" cy="242" r="4.5" fill="#0d9488"/>
  <text class="small" x="435" y="311">오른쪽 같은 행에서 x - d 위치만 비교 (d = 0..d_max)</text>
"""
    return wrap_svg(800, 335, body)


def fig08_backprop() -> str:
    nodes = [
        (55, "X", "(N, D)", "#eff6ff", "#2563eb"),
        (175, "z₁ = XW₁+b₁", "(N, H)", "#f8fafc", "#475569"),
        (315, "h₁ = σ(z₁)", "(N, H)", "#f0fdf4", "#0d9488"),
        (455, "z₂ = h₁W₂+b₂", "(N, C)", "#f8fafc", "#475569"),
        (595, "p = Softmax", "(N, C)", "#fef3c7", "#d97706"),
        (715, "Loss L", "scalar", "#fff1f2", "#dc2626"),
    ]
    boxes = []
    for cx, title, shape, fill, stroke in nodes:
        w = 104 if len(title) > 7 else 74
        boxes.append(
            f'<rect x="{cx - w/2:.1f}" y="102" width="{w}" height="56" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<text class="label" x="{cx}" y="126" text-anchor="middle" font-weight="700">{title}</text>'
            f'<text class="code" x="{cx}" y="145" text-anchor="middle">{shape}</text>'
        )

    body = f"""
  <rect class="panel" x="15" y="15" width="770" height="260"/>
  <text class="title" x="35" y="42">2층 MLP 순전파(Forward)와 역전파(Backward) 계산 그래프</text>

  <!-- Forward banner -->
  <line x1="60" y1="74" x2="730" y2="74" stroke="#2563eb" stroke-width="2.2" marker-end="url(#arr-blue)"/>
  <text class="label" x="395" y="67" text-anchor="middle" fill="#2563eb" font-weight="700">순전파 (Forward Pass): 입력 → 예측 확률 → 교차 엔트로피 손실 L</text>

  {''.join(boxes)}

  <!-- Forward connectors -->
  <line x1="92" y1="130" x2="121" y2="130" stroke="#2563eb" stroke-width="2" marker-end="url(#arr-blue)"/>
  <line x1="227" y1="130" x2="261" y2="130" stroke="#2563eb" stroke-width="2" marker-end="url(#arr-blue)"/>
  <line x1="367" y1="130" x2="401" y2="130" stroke="#2563eb" stroke-width="2" marker-end="url(#arr-blue)"/>
  <line x1="507" y1="130" x2="541" y2="130" stroke="#2563eb" stroke-width="2" marker-end="url(#arr-blue)"/>
  <line x1="647" y1="130" x2="676" y2="130" stroke="#2563eb" stroke-width="2" marker-end="url(#arr-blue)"/>

  <!-- Backward arrows below -->
  <path d="M 715 162 L 715 198 L 460 198" fill="none" stroke="#dc2626" stroke-width="2.2" marker-end="url(#arr-red)"/>
  <text class="code" x="595" y="191" text-anchor="middle" fill="#dc2626" font-weight="700">dz₂ = (p - y) / N</text>

  <line x1="450" y1="198" x2="320" y2="198" stroke="#dc2626" stroke-width="2.2" marker-end="url(#arr-red)"/>
  <text class="code" x="385" y="191" text-anchor="middle" fill="#dc2626">dh₁ = dz₂ W₂ᵀ</text>

  <line x1="310" y1="198" x2="180" y2="198" stroke="#dc2626" stroke-width="2.2" marker-end="url(#arr-red)"/>
  <text class="code" x="245" y="191" text-anchor="middle" fill="#dc2626">dz₁ = dh₁ ⊙ σ'(z₁)</text>

  <!-- Parameter gradient branches -->
  <line x1="455" y1="198" x2="455" y2="232" stroke="#d97706" stroke-width="2" marker-end="url(#arr-amber)"/>
  <text class="code" x="455" y="250" text-anchor="middle" fill="#b45309" font-weight="700">dW₂ = h₁ᵀ dz₂, db₂ = Σ dz₂</text>

  <line x1="175" y1="198" x2="175" y2="232" stroke="#d97706" stroke-width="2" marker-end="url(#arr-amber)"/>
  <text class="code" x="175" y="250" text-anchor="middle" fill="#b45309" font-weight="700">dW₁ = Xᵀ dz₁, db₁ = Σ dz₁</text>
"""
    return wrap_svg(800, 290, body)


def fig10_flow_pyramid() -> str:
    body = """
  <!-- Left: Aperture Problem -->
  <rect class="panel" x="15" y="15" width="350" height="295"/>
  <text class="subtitle" x="33" y="42">1. 조리개 문제 (Aperture Problem)</text>

  <!-- Moving straight edge (t and t+1) -->
  <line x1="65" y1="245" x2="215" y2="75" stroke="#94a3b8" stroke-width="3"/>
  <line x1="115" y1="265" x2="265" y2="95" stroke="#2563eb" stroke-width="3"/>
  <text class="small" x="62" y="260" fill="#64748b">시각 t 에지</text>
  <text class="small" x="188" y="262" fill="#2563eb">시각 t+1 에지</text>

  <!-- Local aperture circle -->
  <circle cx="165" cy="170" r="56" fill="#fef3c7" fill-opacity="0.35" stroke="#d97706" stroke-width="2.2" stroke-dasharray="5,4"/>
  <text class="small" x="226" y="148" fill="#b45309" font-weight="700">작은 관측 창</text>

  <!-- Normal flow vs ambiguous true flows -->
  <line x1="145" y1="155" x2="180" y2="186" stroke="#dc2626" stroke-width="2.6" marker-end="url(#arr-red)"/>
  <text class="small" x="186" y="196" fill="#dc2626" font-weight="700">법선 성분만 관측</text>
  <line x1="145" y1="155" x2="205" y2="162" stroke="#0d9488" stroke-width="1.8" stroke-dasharray="4,3" marker-end="url(#arr-teal)"/>
  <line x1="145" y1="155" x2="156" y2="214" stroke="#0d9488" stroke-width="1.8" stroke-dasharray="4,3" marker-end="url(#arr-teal)"/>
  <text class="small" x="33" y="294">해결: 이웃 윈도우 결합(LK) 또는 전역 평활화(HS)</text>

  <!-- Right: 4-level Coarse-to-Fine Pyramid -->
  <rect class="panel" x="385" y="15" width="400" height="295"/>
  <text class="subtitle" x="405" y="42">2. 4단계 Coarse-to-Fine 피라미드 LK</text>

  <!-- 4 levels from top (1/8) to bottom (1x) -->
  <rect x="435" y="64" width="38" height="28" fill="#dbeafe" stroke="#2563eb" stroke-width="1.8"/>
  <text class="small" x="486" y="83">Level 3 (1/8 축소): 큰 이동을 &lt; 1px로 축소 → 초기 u, v 추정</text>

  <line x1="454" y1="94" x2="454" y2="112" stroke="#dc2626" stroke-width="2" marker-end="url(#arr-red)"/>
  <text class="small" x="464" y="108" fill="#dc2626">×2 업샘플링</text>

  <rect x="425" y="116" width="58" height="36" fill="#dbeafe" stroke="#2563eb" stroke-width="1.8"/>
  <text class="small" x="496" y="139">Level 2 (1/4): 워핑 후 잔차 Δu, Δv 보정</text>

  <line x1="454" y1="154" x2="454" y2="172" stroke="#dc2626" stroke-width="2" marker-end="url(#arr-red)"/>
  <text class="small" x="464" y="168" fill="#dc2626">×2 업샘플링</text>

  <rect x="415" y="176" width="78" height="44" fill="#ccfbf1" stroke="#0d9488" stroke-width="1.8"/>
  <text class="small" x="506" y="203">Level 1 (1/2): 워핑 후 잔차 Δu, Δv 보정</text>

  <line x1="454" y1="222" x2="454" y2="240" stroke="#dc2626" stroke-width="2" marker-end="url(#arr-red)"/>
  <text class="small" x="464" y="236" fill="#dc2626">×2 업샘플링</text>

  <rect x="405" y="244" width="98" height="50" fill="#f0fdf4" stroke="#15803d" stroke-width="2"/>
  <text class="small" x="515" y="266" fill="#15803d" font-weight="700">Level 0 (원본 해상도)</text>
  <text class="small" x="515" y="284">서브픽셀 정밀도 최종 광학 흐름 완성</text>
"""
    return wrap_svg(800, 325, body)


def fig11_radiometry_brdf() -> str:
    body = """
  <!-- Left: BRDF Geometry -->
  <rect class="panel" x="15" y="15" width="380" height="300"/>
  <text class="subtitle" x="33" y="42">1. BRDF 기하와 복사조도(E) · 복사휘도(L)</text>

  <!-- Surface -->
  <ellipse cx="205" cy="238" rx="135" ry="26" fill="#e2e8f0" stroke="#64748b" stroke-width="1.8"/>
  <ellipse cx="205" cy="238" rx="22" ry="7" fill="#cbd5e1" stroke="#334155" stroke-width="1.4"/>
  <text class="small" x="195" y="259">미소 면적 dA</text>

  <!-- Normal n -->
  <line x1="205" y1="238" x2="205" y2="85" stroke="#1e293b" stroke-width="2.4" marker-end="url(#arr-slate)"/>
  <text class="subtitle" x="213" y="96">n (표면 법선)</text>

  <!-- Incident light l -->
  <line x1="92" y1="115" x2="200" y2="232" stroke="#d97706" stroke-width="2.5" marker-end="url(#arr-amber)"/>
  <circle cx="84" cy="107" r="10" fill="#fde047" stroke="#d97706" stroke-width="2"/>
  <text class="label" x="45" y="90" fill="#b45309" font-weight="700">입사 광원 l (Irradiance E)</text>
  <path d="M 205 182 A 56 56 0 0 0 166 196" fill="none" stroke="#d97706" stroke-width="1.6"/>
  <text class="math" x="176" y="176" fill="#b45309">θᵢ</text>

  <!-- Specular reflection r -->
  <line x1="205" y1="238" x2="312" y2="122" stroke="#2563eb" stroke-width="2.2" stroke-dasharray="5,3" marker-end="url(#arr-blue)"/>
  <text class="label" x="316" y="118" fill="#2563eb">정반사 r</text>

  <!-- Viewing vector v -->
  <line x1="205" y1="238" x2="282" y2="105" stroke="#0d9488" stroke-width="2.5" marker-end="url(#arr-teal)"/>
  <text class="label" x="266" y="92" fill="#0f766e" font-weight="700">시선 v (Radiance L)</text>
  <path d="M 205 168 A 70 70 0 0 1 240 177" fill="none" stroke="#0d9488" stroke-width="1.6"/>
  <text class="math" x="220" y="162" fill="#0f766e">θᵣ</text>

  <text class="small" x="33" y="298">BRDF f(θᵢ, φᵢ; θᵣ, φᵣ) = 반사 복사휘도 dLᵣ / 입사 복사조도 dEᵢ</text>

  <!-- Right: Lambertian vs Specular Lobes -->
  <rect class="panel" x="415" y="15" width="370" height="300"/>
  <text class="subtitle" x="435" y="42">2. 람베르트(무광) vs 퐁(유광) 반사 분포</text>

  <!-- Top: Lambertian -->
  <text class="label" x="435" y="72" fill="#0f766e" font-weight="700">람베르트 (Lambertian): 모든 방향으로 균일 반사</text>
  <line x1="465" y1="155" x2="735" y2="155" stroke="#475569" stroke-width="2"/>
  <path d="M 550 155 A 50 50 0 0 1 650 155" fill="#ccfbf1" stroke="#0d9488" stroke-width="2"/>
  <line x1="515" y1="95" x2="596" y2="152" stroke="#d97706" stroke-width="2.2" marker-end="url(#arr-amber)"/>
  <line x1="600" y1="155" x2="600" y2="105" stroke="#0d9488" stroke-width="1.5" marker-end="url(#arr-teal)"/>
  <line x1="600" y1="155" x2="635" y2="120" stroke="#0d9488" stroke-width="1.5" marker-end="url(#arr-teal)"/>
  <line x1="600" y1="155" x2="565" y2="120" stroke="#0d9488" stroke-width="1.5" marker-end="url(#arr-teal)"/>

  <!-- Bottom: Phong Specular -->
  <text class="label" x="435" y="192" fill="#2563eb" font-weight="700">퐁 / 블린-퐁 (Specular): 정반사 방향 r 주변 집중</text>
  <line x1="465" y1="282" x2="735" y2="282" stroke="#475569" stroke-width="2"/>
  <line x1="515" y1="222" x2="596" y2="279" stroke="#d97706" stroke-width="2.2" marker-end="url(#arr-amber)"/>
  <path d="M 600 282 C 620 250 678 198 692 212 C 706 226 655 268 600 282 Z" fill="#dbeafe" stroke="#2563eb" stroke-width="2"/>
  <line x1="600" y1="282" x2="686" y2="217" stroke="#2563eb" stroke-width="2.2" marker-end="url(#arr-blue)"/>
  <text class="small" x="692" y="218" fill="#2563eb" font-weight="700">r (광택 지수 p↑ → 좁아짐)</text>
"""
    return wrap_svg(800, 330, body)


def fig12_photometric_gbr() -> str:
    body = """
  <!-- Left: Photometric Stereo Setup -->
  <rect class="panel" x="15" y="15" width="365" height="295"/>
  <text class="subtitle" x="33" y="42">1. 포토메트릭 스테레오 (고정 카메라 + 다중 광원)</text>

  <!-- Fixed Camera on top -->
  <rect x="172" y="60" width="56" height="26" rx="4" fill="#1e293b"/>
  <polygon points="186,86 214,86 206,98 194,98" fill="#475569"/>
  <text class="small" x="236" y="78" font-weight="700">고정 정사영 카메라</text>
  <line x1="200" y1="100" x2="200" y2="205" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="4,3"/>

  <!-- 3 Light sources -->
  <circle cx="70" cy="128" r="9" fill="#fde047" stroke="#d97706" stroke-width="2"/>
  <line x1="78" y1="134" x2="188" y2="206" stroke="#d97706" stroke-width="2" marker-end="url(#arr-amber)"/>
  <text class="small" x="45" y="114" fill="#b45309" font-weight="700">s₁</text>

  <circle cx="325" cy="128" r="9" fill="#fde047" stroke="#d97706" stroke-width="2"/>
  <line x1="317" y1="134" x2="212" y2="206" stroke="#d97706" stroke-width="2" marker-end="url(#arr-amber)"/>
  <text class="small" x="336" y="114" fill="#b45309" font-weight="700">s₂</text>

  <circle cx="290" cy="182" r="9" fill="#fde047" stroke="#d97706" stroke-width="2"/>
  <line x1="281" y1="186" x2="214" y2="212" stroke="#d97706" stroke-width="2" marker-end="url(#arr-amber)"/>
  <text class="small" x="304" y="186" fill="#b45309" font-weight="700">s₃ (비공면 ≥3개)</text>

  <!-- Curved surface + Normal -->
  <path d="M 80 265 Q 200 170 320 265" fill="#ccfbf1" stroke="#0d9488" stroke-width="2.5"/>
  <line x1="200" y1="217" x2="200" y2="152" stroke="#dc2626" stroke-width="2.5" marker-end="url(#arr-red)"/>
  <text class="label" x="208" y="162" fill="#dc2626" font-weight="700">법선 n</text>
  <text class="small" x="33" y="294">각 픽셀에서 S b = i 를 np.linalg.lstsq로 풀어 ρ, n 복원</text>

  <!-- Right: GBR Ambiguity -->
  <rect class="panel" x="400" y="15" width="385" height="295"/>
  <text class="subtitle" x="420" y="42">2. 비보정 GBR(일반화 저부조) 모호성</text>

  <!-- Original deep dome -->
  <text class="label" x="425" y="72" fill="#2563eb" font-weight="700">원본 입체 형상 z(x, y) + 광원 S</text>
  <line x1="435" y1="148" x2="610" y2="148" stroke="#94a3b8" stroke-width="1.5"/>
  <path d="M 455 148 Q 522 52 590 148" fill="#dbeafe" stroke="#2563eb" stroke-width="2.5"/>
  <text class="small" x="625" y="114">깊이 스케일 1.0</text>
  <text class="small" x="625" y="132" fill="#2563eb">관측 밝기 I = S B</text>

  <!-- Equivalence arrow -->
  <text class="label" x="592" y="176" text-anchor="middle" fill="#dc2626" font-weight="700">↕  관측 영상 I 가 완전히 동일! (S Gᵀ)(G⁻ᵀ B) = S B</text>

  <!-- Flattened & tilted bas-relief -->
  <text class="label" x="425" y="206" fill="#0f766e" font-weight="700">저부조 형상 z' = λz + μx + νy + 변환 광원 S_gbr</text>
  <line x1="435" y1="274" x2="610" y2="274" stroke="#94a3b8" stroke-width="1.5"/>
  <path d="M 455 274 Q 522 218 590 256" fill="#ccfbf1" stroke="#0d9488" stroke-width="2.5"/>
  <text class="small" x="625" y="242">깊이 절반(λ=0.5)</text>
  <text class="small" x="625" y="259">+ 평면 기울기(μ, ν)</text>
  <text class="small" x="420" y="296">조명을 모르면 적분 가능성을 강제해도 (λ, μ, ν) 3자유도가 남음</text>
"""
    return wrap_svg(800, 325, body)


def main() -> None:
    figures = {
        "fig02-hough-transform.svg": fig02_hough(),
        "fig04-homography-warping.svg": fig04_homography(),
        "fig05-epipolar-geometry.svg": fig05_epipolar(),
        "fig06-stereo-disparity-rectification.svg": fig06_stereo(),
        "fig08-backprop-graph.svg": fig08_backprop(),
        "fig10-optical-flow-pyramid.svg": fig10_flow_pyramid(),
        "fig11-radiometry-brdf.svg": fig11_radiometry_brdf(),
        "fig12-photometric-stereo-gbr.svg": fig12_photometric_gbr(),
    }
    for name, svg in figures.items():
        path = OUT_DIR / name
        path.write_text(svg, encoding="utf-8")
        print(f"Generated: {path.relative_to(OUT_DIR.parent)} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
