#!/usr/bin/env python3
"""
Self-contained NumPy Verification Drills for CMU 16-385 Computer Vision (PA 0 - PA 6 + Bonus Ch 12).

Usage:
  python3 examples/verify_all_drills.py           # Run all drills (PA 0 - PA 6 + Ch 12)
  python3 examples/verify_all_drills.py --pa 2    # Run only PA 2 drill
  python3 examples/verify_all_drills.py --pa ch12 # Run only Bonus Ch 12 drill
"""

from __future__ import annotations

import argparse
import sys
import numpy as np


# ---------------------------------------------------------------------------
# PA 0: NumPy Vectorization & SVD Orthogonality
# ---------------------------------------------------------------------------
def drill_pa0() -> str:
    rng = np.random.default_rng(16385)
    X = rng.standard_normal((25, 4))
    Y = rng.standard_normal((18, 4))

    # Vectorized squared Euclidean distance matrix
    x_sq = np.sum(X ** 2, axis=1, keepdims=True)
    y_sq = np.sum(Y ** 2, axis=1, keepdims=True).T
    D_vec = np.maximum(x_sq + y_sq - 2.0 * (X @ Y.T), 0.0)

    # Naive loop reference
    D_ref = np.zeros((X.shape[0], Y.shape[0]))
    for i in range(X.shape[0]):
        for j in range(Y.shape[0]):
            D_ref[i, j] = np.sum((X[i] - Y[j]) ** 2)

    vec_err = float(np.max(np.abs(D_vec - D_ref)))
    assert vec_err < 1e-12, f"Vectorized distance error too high: {vec_err}"

    # SVD orthogonality and reconstruction
    A = rng.standard_normal((12, 7))
    U, s, Vt = np.linalg.svd(A, full_matrices=False)
    orth_u = float(np.max(np.abs(U.T @ U - np.eye(7))))
    orth_v = float(np.max(np.abs(Vt @ Vt.T - np.eye(7))))
    recon_err = float(np.max(np.abs(U @ np.diag(s) @ Vt - A)))
    assert orth_u < 1e-12 and orth_v < 1e-12 and recon_err < 1e-12
    return f"vec_err={vec_err:.2e}, svd_orth={max(orth_u, orth_v):.2e}, recon_err={recon_err:.2e}"


# ---------------------------------------------------------------------------
# PA 1: 2D Convolution vs Sobel Gradient & Hough Line (rho, theta) Recovery
# ---------------------------------------------------------------------------
def conv2d_same(img: np.ndarray, kernel: np.ndarray) -> np.ndarray:
    kh, kw = kernel.shape
    ph, pw = kh // 2, kw // 2
    padded = np.pad(img, ((ph, ph), (pw, pw)), mode="edge")
    kf = kernel[::-1, ::-1]
    H, W = img.shape
    out = np.zeros((H, W), dtype=np.float64)
    for dy in range(kh):
        for dx in range(kw):
            out += kf[dy, dx] * padded[dy : dy + H, dx : dx + W]
    return out


def drill_pa1() -> str:
    H, W = 64, 64
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    # Linear ramp I(x, y) = 3x + 4y -> analytical gradient (gx, gy) = (3, 4)
    ramp = 3.0 * xx + 4.0 * yy
    sobel_x = np.array([[1, 0, -1], [2, 0, -2], [1, 0, -1]], dtype=np.float64) / 8.0
    sobel_y = sobel_x.T
    gx = conv2d_same(ramp, sobel_x)
    gy = conv2d_same(ramp, sobel_y)
    # Check interior pixels (avoiding boundary clamping)
    grad_err = float(
        max(
            np.max(np.abs(gx[2:-2, 2:-2] - 3.0)),
            np.max(np.abs(gy[2:-2, 2:-2] - 4.0)),
        )
    )
    assert grad_err < 1e-12, f"Sobel gradient mismatch: {grad_err}"

    # Synthetic Hough line: x cos(theta) + y sin(theta) = rho
    true_theta_deg = 35.0
    true_theta = np.deg2rad(true_theta_deg)
    true_rho = 42.0
    edge_map = np.zeros((H, W), dtype=bool)
    for x in range(W):
        y = int(round((true_rho - x * np.cos(true_theta)) / np.sin(true_theta)))
        if 0 <= y < H:
            edge_map[y, x] = True

    thetas = np.deg2rad(np.arange(0.0, 180.0, 0.5))
    diag = int(np.ceil(np.hypot(H, W)))
    rhos = np.arange(-diag, diag + 1, 1.0)
    ys, xs = np.nonzero(edge_map)

    acc = np.zeros((len(rhos), len(thetas)), dtype=np.int32)
    rho_vals = np.outer(xs, np.cos(thetas)) + np.outer(ys, np.sin(thetas))
    rho_idx = np.rint(rho_vals - rhos[0]).astype(np.int32)
    for ti in range(len(thetas)):
        np.add.at(acc[:, ti], rho_idx[:, ti], 1)

    best_r, best_t = np.unravel_index(np.argmax(acc), acc.shape)
    est_rho = float(rhos[best_r])
    est_theta_deg = float(np.rad2deg(thetas[best_t]))
    rho_err = abs(est_rho - true_rho)
    theta_err = abs(est_theta_deg - true_theta_deg)
    assert rho_err < 1.5 and theta_err < 1.5, f"Hough error: rho={rho_err}, theta={theta_err}"
    return f"sobel_err={grad_err:.2e}, hough_rho_err={rho_err:.2f}px, theta_err={theta_err:.2f}deg"


# ---------------------------------------------------------------------------
# PA 2: DLT Homography + RANSAC Outlier Rejection
# ---------------------------------------------------------------------------
def _normalize_2d(pts: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    mean = pts.mean(axis=0)
    centered = pts - mean
    rms = np.sqrt(np.mean(np.sum(centered ** 2, axis=1)))
    s = np.sqrt(2.0) / max(rms, 1e-12)
    T = np.array([[s, 0.0, -s * mean[0]], [0.0, s, -s * mean[1]], [0.0, 0.0, 1.0]])
    pts_h = np.hstack([pts, np.ones((len(pts), 1))])
    pts_n = (T @ pts_h.T).T[:, :2]
    return pts_n, T


def compute_homography_dlt(src: np.ndarray, dst: np.ndarray) -> np.ndarray:
    src_n, T1 = _normalize_2d(src)
    dst_n, T2 = _normalize_2d(dst)
    N = len(src)
    A = np.zeros((2 * N, 9), dtype=np.float64)
    for i in range(N):
        x, y = src_n[i]
        u, v = dst_n[i]
        A[2 * i] = [-x, -y, -1.0, 0.0, 0.0, 0.0, u * x, u * y, u]
        A[2 * i + 1] = [0.0, 0.0, 0.0, -x, -y, -1.0, v * x, v * y, v]
    _, _, Vt = np.linalg.svd(A)
    H_n = Vt[-1].reshape(3, 3)
    H = np.linalg.inv(T2) @ H_n @ T1
    return H / H[2, 2]


def drill_pa2() -> str:
    rng = np.random.default_rng(42)
    H_gt = np.array([[1.2, -0.15, 35.0], [0.1, 0.95, -18.0], [0.0008, -0.0005, 1.0]])
    src_in = rng.uniform(0.0, 300.0, size=(30, 2))
    src_h = np.hstack([src_in, np.ones((30, 1))])
    dst_h = (H_gt @ src_h.T).T
    dst_in = dst_h[:, :2] / dst_h[:, 2:3]

    # Inject 12 gross outliers
    src_out = rng.uniform(0.0, 300.0, size=(12, 2))
    dst_out = rng.uniform(0.0, 300.0, size=(12, 2))
    src_all = np.vstack([src_in, src_out])
    dst_all = np.vstack([dst_in, dst_out])

    best_inliers = np.zeros(len(src_all), dtype=bool)
    for _ in range(300):
        idx = rng.choice(len(src_all), size=4, replace=False)
        H_cand = compute_homography_dlt(src_all[idx], dst_all[idx])
        proj = (H_cand @ np.hstack([src_all, np.ones((len(src_all), 1))]).T).T
        proj = proj[:, :2] / np.where(np.abs(proj[:, 2:3]) < 1e-12, 1e-12, proj[:, 2:3])
        err = np.linalg.norm(proj - dst_all, axis=1)
        inliers = err < 1.0
        if inliers.sum() > best_inliers.sum():
            best_inliers = inliers

    H_est = compute_homography_dlt(src_all[best_inliers], dst_all[best_inliers])
    proj_in = (H_est @ src_h.T).T
    proj_in = proj_in[:, :2] / proj_in[:, 2:3]
    reproj_err = float(np.max(np.linalg.norm(proj_in - dst_in, axis=1)))
    assert best_inliers.sum() >= 30 and reproj_err < 1e-4, f"RANSAC H failed: err={reproj_err}"
    return f"inliers={int(best_inliers.sum())}/30, max_reproj_err={reproj_err:.2e}px"


# ---------------------------------------------------------------------------
# PA 3: Normalized 8-Point F + Linear Triangulation + Stereo Disparity
# ---------------------------------------------------------------------------
def eight_point_F(pts1: np.ndarray, pts2: np.ndarray) -> np.ndarray:
    p1, T1 = _normalize_2d(pts1)
    p2, T2 = _normalize_2d(pts2)
    N = len(pts1)
    A = np.zeros((N, 9), dtype=np.float64)
    for i in range(N):
        x1, y1 = p1[i]
        x2, y2 = p2[i]
        A[i] = [x2 * x1, x2 * y1, x2, y2 * x1, y2 * y1, y2, x1, y1, 1.0]
    _, _, Vt = np.linalg.svd(A)
    F_n = Vt[-1].reshape(3, 3)
    U, s, Vt_f = np.linalg.svd(F_n)
    s[2] = 0.0
    F_n = U @ np.diag(s) @ Vt_f
    F = T2.T @ F_n @ T1
    return F / np.linalg.norm(F)


def triangulate_dlt(P1: np.ndarray, P2: np.ndarray, x1: np.ndarray, x2: np.ndarray) -> np.ndarray:
    A = np.vstack([
        x1[0] * P1[2] - P1[0],
        x1[1] * P1[2] - P1[1],
        x2[0] * P2[2] - P2[0],
        x2[1] * P2[2] - P2[1],
    ])
    _, _, Vt = np.linalg.svd(A)
    X = Vt[-1]
    return X[:3] / X[3]


def drill_pa3() -> str:
    rng = np.random.default_rng(7)
    K = np.array([[500.0, 0.0, 320.0], [0.0, 500.0, 240.0], [0.0, 0.0, 1.0]])
    P1 = K @ np.hstack([np.eye(3), np.zeros((3, 1))])
    ang = np.deg2rad(15.0)
    R = np.array([[np.cos(ang), 0.0, np.sin(ang)], [0.0, 1.0, 0.0], [-np.sin(ang), 0.0, np.cos(ang)]])
    t = np.array([[-0.8], [0.15], [0.1]])
    P2 = K @ np.hstack([R, t])

    X_gt = np.column_stack([
        rng.uniform(-1.5, 1.5, size=24),
        rng.uniform(-1.0, 1.0, size=24),
        rng.uniform(4.0, 8.0, size=24),
    ])
    Xh = np.hstack([X_gt, np.ones((24, 1))])
    u1 = (P1 @ Xh.T).T
    u1 = u1[:, :2] / u1[:, 2:3]
    u2 = (P2 @ Xh.T).T
    u2 = u2[:, :2] / u2[:, 2:3]

    F = eight_point_F(u1, u2)
    u1h = np.hstack([u1, np.ones((24, 1))])
    u2h = np.hstack([u2, np.ones((24, 1))])
    epipolar_err = float(np.max(np.abs(np.sum(u2h * (F @ u1h.T).T, axis=1))))
    assert epipolar_err < 1e-6, f"Epipolar residual too large: {epipolar_err}"

    X_est = np.array([triangulate_dlt(P1, P2, u1[i], u2[i]) for i in range(24)])
    tri_err = float(np.max(np.linalg.norm(X_est - X_gt, axis=1)))
    assert tri_err < 1e-5, f"Triangulation error too large: {tri_err}"

    # Stereo disparity check on rectified pair with known shift d = 5
    true_disp = 5
    left = rng.uniform(0.0, 1.0, size=(32, 48))
    right = np.roll(left, -true_disp, axis=1)
    # Match a 7x7 patch around (y=16, x=24) in left against right
    cy, cx, r = 16, 24, 3
    patch_l = left[cy - r : cy + r + 1, cx - r : cx + r + 1]
    best_d, best_ssd = 0, np.inf
    for d in range(0, 12):
        patch_r = right[cy - r : cy + r + 1, cx - d - r : cx - d + r + 1]
        ssd = float(np.sum((patch_l - patch_r) ** 2))
        if ssd < best_ssd:
            best_ssd, best_d = ssd, d
    assert best_d == true_disp, f"Stereo disparity mismatch: est={best_d}, gt={true_disp}"
    return f"epipolar_err={epipolar_err:.2e}, tri_err={tri_err:.2e}, stereo_disp={best_d}=={true_disp}"


# ---------------------------------------------------------------------------
# PA 4: K-means Visual Dictionary + Spatial Pyramid Matching (L1-normalized)
# ---------------------------------------------------------------------------
def drill_pa4() -> str:
    rng = np.random.default_rng(101)
    K = 8
    D = 6
    centers_gt = rng.uniform(-5.0, 5.0, size=(K, D))
    # Generate well-separated synthetic filter responses across a 32x32 image
    H, W = 32, 32
    labels_gt = rng.integers(0, K, size=(H, W))
    feats = centers_gt[labels_gt.ravel()] + rng.normal(0.0, 0.15, size=(H * W, D))

    # Lloyd K-means
    init_idx = rng.choice(len(feats), size=K, replace=False)
    centroids = feats[init_idx].copy()
    for _ in range(25):
        dists = np.sum((feats[:, None, :] - centroids[None, :, :]) ** 2, axis=2)
        assign = np.argmin(dists, axis=1)
        for k in range(K):
            mask = assign == k
            if np.any(mask):
                centroids[k] = feats[mask].mean(axis=0)

    wordmap = assign.reshape(H, W)

    # Spatial Pyramid Matching (levels 0, 1, 2 -> 1 + 4 + 16 = 21 cells)
    weights = [0.25, 0.25, 0.5]
    hists = []
    for level, w_l in enumerate(weights):
        grid = 2 ** level
        ch, cw = H // grid, W // grid
        for gy in range(grid):
            for gx in range(grid):
                cell = wordmap[gy * ch : (gy + 1) * ch, gx * cw : (gx + 1) * cw]
                h = np.bincount(cell.ravel(), minlength=K).astype(np.float64)
                h /= max(h.sum(), 1.0)
                hists.append(w_l * h / (grid * grid))

    spm = np.concatenate(hists)
    spm /= spm.sum()
    l1_sum = float(np.sum(spm))
    self_sim = float(np.sum(np.minimum(spm, spm)))
    assert spm.shape == (K * 21,) and abs(l1_sum - 1.0) < 1e-12 and abs(self_sim - 1.0) < 1e-12
    return f"K={K}, spm_dim={spm.shape[0]}, l1_sum={l1_sum:.6f}, self_intersect={self_sim:.6f}"


# ---------------------------------------------------------------------------
# PA 5: 2-Layer NumPy MLP Backpropagation vs Central Finite-Difference Gradient
# ---------------------------------------------------------------------------
def drill_pa5() -> str:
    rng = np.random.default_rng(2026)
    N, D_in, H_hid, C = 8, 5, 6, 4
    X = rng.standard_normal((N, D_in))
    y = rng.integers(0, C, size=N)
    params = {
        "W1": rng.standard_normal((D_in, H_hid)) * 0.4,
        "b1": rng.standard_normal(H_hid) * 0.1,
        "W2": rng.standard_normal((H_hid, C)) * 0.4,
        "b2": rng.standard_normal(C) * 0.1,
    }

    def forward_loss(p: dict[str, np.ndarray]):
        z1 = X @ p["W1"] + p["b1"]
        h1 = 1.0 / (1.0 + np.exp(-z1))
        logits = h1 @ p["W2"] + p["b2"]
        shifted = logits - np.max(logits, axis=1, keepdims=True)
        probs = np.exp(shifted)
        probs /= np.sum(probs, axis=1, keepdims=True)
        loss = float(-np.mean(np.log(probs[np.arange(N), y] + 1e-15)))
        return loss, (h1, probs)

    loss, (h1, probs) = forward_loss(params)
    dlogits = probs.copy()
    dlogits[np.arange(N), y] -= 1.0
    dlogits /= N

    grads = {
        "W2": h1.T @ dlogits,
        "b2": np.sum(dlogits, axis=0),
    }
    dh1 = dlogits @ params["W2"].T
    dz1 = dh1 * h1 * (1.0 - h1)
    grads["W1"] = X.T @ dz1
    grads["b1"] = np.sum(dz1, axis=0)

    eps = 1e-6
    max_rel_err = 0.0
    for name, arr in params.items():
        num_grad = np.zeros_like(arr)
        it = np.nditer(arr, flags=["multi_index"])
        while not it.finished:
            idx = it.multi_index
            orig = arr[idx]
            arr[idx] = orig + eps
            lp, _ = forward_loss(params)
            arr[idx] = orig - eps
            lm, _ = forward_loss(params)
            arr[idx] = orig
            num_grad[idx] = (lp - lm) / (2.0 * eps)
            it.iternext()
        rel_err = float(
            np.linalg.norm(grads[name] - num_grad)
            / max(np.linalg.norm(grads[name]) + np.linalg.norm(num_grad), 1e-12)
        )
        max_rel_err = max(max_rel_err, rel_err)

    assert max_rel_err < 1e-5, f"Backprop gradient check failed: max_rel_err={max_rel_err}"
    return f"loss={loss:.4f}, max_rel_grad_err={max_rel_err:.2e}"


# ---------------------------------------------------------------------------
# PA 6: Lucas-Kanade & Inverse Compositional Template Tracking
# ---------------------------------------------------------------------------
def bilinear_sample(img: np.ndarray, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
    H, W = img.shape
    x0 = np.clip(np.floor(xs).astype(np.int32), 0, W - 2)
    y0 = np.clip(np.floor(ys).astype(np.int32), 0, H - 2)
    wx = xs - x0
    wy = ys - y0
    return (
        (1.0 - wy) * (1.0 - wx) * img[y0, x0]
        + (1.0 - wy) * wx * img[y0, x0 + 1]
        + wy * (1.0 - wx) * img[y0 + 1, x0]
        + wy * wx * img[y0 + 1, x0 + 1]
    )


def drill_pa6() -> str:
    H, W = 64, 64
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)

    def synth_image(dx: float, dy: float) -> np.ndarray:
        x = xx - dx
        y = yy - dy
        return (
            0.5 * np.sin(2.0 * np.pi * x / 18.0) * np.cos(2.0 * np.pi * y / 16.0)
            + 0.4 * np.exp(-((x - 30.0) ** 2 + (y - 28.0) ** 2) / 90.0)
            + 0.25 * np.cos(2.0 * np.pi * (x + y) / 22.0)
        )

    true_dx, true_dy = 2.35, -1.75
    I0 = synth_image(0.0, 0.0)
    I1 = synth_image(true_dx, true_dy)

    # Template patch region
    x1, y1, x2, y2 = 16, 16, 48, 48
    ty, tx = np.mgrid[y1:y2, x1:x2].astype(np.float64)
    T = I0[y1:y2, x1:x2]

    # 1) Forward-Additive Lucas-Kanade
    I1_y, I1_x = np.gradient(I1)
    p_fa = np.zeros(2, dtype=np.float64)
    for _ in range(30):
        wx, wy = tx + p_fa[0], ty + p_fa[1]
        Iw = bilinear_sample(I1, wx, wy)
        Ix = bilinear_sample(I1_x, wx, wy)
        Iy = bilinear_sample(I1_y, wx, wy)
        err = (T - Iw).ravel()
        J = np.column_stack([Ix.ravel(), Iy.ravel()])
        dp = np.linalg.solve(J.T @ J, J.T @ err)
        p_fa += dp
        if np.linalg.norm(dp) < 1e-6:
            break

    # 2) Inverse Compositional (Baker-Matthews)
    Ty, Tx = np.gradient(T)
    J_ic = np.column_stack([Tx.ravel(), Ty.ravel()])
    H_inv = np.linalg.inv(J_ic.T @ J_ic)
    p_ic = np.zeros(2, dtype=np.float64)
    for _ in range(30):
        wx, wy = tx + p_ic[0], ty + p_ic[1]
        Iw = bilinear_sample(I1, wx, wy)
        err = (Iw - T).ravel()
        dp = H_inv @ (J_ic.T @ err)
        p_ic -= dp
        if np.linalg.norm(dp) < 1e-6:
            break

    fa_err = float(np.linalg.norm(p_fa - np.array([true_dx, true_dy])))
    ic_err = float(np.linalg.norm(p_ic - np.array([true_dx, true_dy])))
    assert fa_err < 0.05 and ic_err < 0.05, f"LK tracking error too large: fa={fa_err}, ic={ic_err}"
    return f"fa_shift_err={fa_err:.4f}px, ic_shift_err={ic_err:.4f}px"


# ---------------------------------------------------------------------------
# Bonus Ch 12: Calibrated Photometric Stereo Normal & Albedo Recovery
# ---------------------------------------------------------------------------
def drill_ch12() -> str:
    H, W = 32, 32
    yy, xx = np.mgrid[-1.0 : 1.0 : H * 1j, -1.0 : 1.0 : W * 1j]
    r2 = xx ** 2 + yy ** 2
    mask = r2 < 0.72
    nz = np.zeros_like(xx)
    nz[mask] = np.sqrt(1.0 - r2[mask])
    N_gt = np.stack([xx, yy, nz], axis=-1)[mask]  # (M, 3), unit normals
    albedo_gt = 0.65 + 0.2 * np.sin(3.0 * xx[mask])

    # 5 known directional light sources (unit vectors)
    L = np.array([
        [0.0, 0.0, 1.0],
        [0.45, 0.25, 0.85],
        [-0.45, 0.25, 0.85],
        [0.25, -0.45, 0.85],
        [-0.25, -0.45, 0.85],
    ], dtype=np.float64)
    L /= np.linalg.norm(L, axis=1, keepdims=True)

    # Lambertian image formation: I = L @ (albedo * N)^T -> (K, M)
    B_gt = N_gt * albedo_gt[:, None]
    I = L @ B_gt.T

    # Least-squares photometric stereo: B_est^T = pinv(L) @ I
    B_est = (np.linalg.pinv(L) @ I).T
    albedo_est = np.linalg.norm(B_est, axis=1)
    N_est = B_est / albedo_est[:, None]

    cos_ang = np.clip(np.sum(N_est * N_gt, axis=1), -1.0, 1.0)
    max_ang_deg = float(np.max(np.rad2deg(np.arccos(cos_ang))))
    max_alb_err = float(np.max(np.abs(albedo_est - albedo_gt)))
    assert max_ang_deg < 1e-4 and max_alb_err < 1e-6
    return f"max_angular_err={max_ang_deg:.2e}deg, max_albedo_err={max_alb_err:.2e}"


DRILLS = [
    ("0", "PA 0: NumPy Vectorization & SVD Orthogonality", drill_pa0),
    ("1", "PA 1: 2D Convolution, Sobel & Hough Line", drill_pa1),
    ("2", "PA 2: DLT Homography + RANSAC Outlier Rejection", drill_pa2),
    ("3", "PA 3: 8-Point F, Triangulation & Stereo Disparity", drill_pa3),
    ("4", "PA 4: K-means Visual Dictionary & SPM Histogram", drill_pa4),
    ("5", "PA 5: 2-Layer NumPy MLP Backprop vs Finite Diff", drill_pa5),
    ("6", "PA 6: Lucas-Kanade & Inverse Compositional Tracking", drill_pa6),
    ("ch12", "Bonus Ch 12: Calibrated Photometric Stereo", drill_ch12),
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Run CMU 16-385 NumPy verification drills.")
    parser.add_argument(
        "--pa",
        choices=["all", "0", "1", "2", "3", "4", "5", "6", "ch12"],
        default="all",
        help="Select a specific PA drill to run (default: all).",
    )
    args = parser.parse_args()

    selected = DRILLS if args.pa == "all" else [d for d in DRILLS if d[0] == args.pa]
    passed = 0
    for key, title, fn in selected:
        metrics = fn()
        print(f"[PASS] {title} -> {metrics}")
        passed += 1

    print(f"\nAll {passed}/{len(selected)} verification drill(s) PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
