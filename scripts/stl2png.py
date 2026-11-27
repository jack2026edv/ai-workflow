# -*- coding: utf-8 -*-
"""STL → PNG 简易渲染（numpy + PIL，做等轴测投影 + 平面着色 + 画家算法）"""
import struct
import sys
import numpy as np
from PIL import Image, ImageDraw


def read_stl(path):
    with open(path, "rb") as f:
        data = f.read()
    # ASCII STL：逐行取 vertex
    if data[:5] == b"solid" and b"facet" in data[:4000]:
        verts = []
        for line in data.decode("utf-8", "ignore").splitlines():
            s = line.strip()
            if s.startswith("vertex"):
                verts.append([float(x) for x in s.split()[1:4]])
        arr = np.array(verts, dtype=np.float32)
        return arr.reshape(-1, 3, 3)
    n = struct.unpack("<I", data[80:84])[0]
    tris = np.zeros((n, 3, 3), dtype=np.float32)
    off = 84
    for i in range(n):
        rec = struct.unpack("<12fH", data[off:off + 50])
        tris[i] = np.array(rec[3:12]).reshape(3, 3)
        off += 50
    return tris


def render(tris, out, size=(1400, 900), azim=38, elev=26, bg=(245, 245, 245)):
    a, e = np.radians(azim), np.radians(elev)
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]])
    R = Rx @ Rz
    v = tris.reshape(-1, 3) @ R.T
    tri = v.reshape(-1, 3, 3)

    W, H = size
    mn, mx = v.min(axis=0), v.max(axis=0)
    span = (mx - mn)[:2]
    scale = 0.86 * min(W / max(span[0], 1e-6), H / max(span[1], 1e-6))
    cx, cy = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2
    p = tri[:, :, :2].copy()
    p[:, :, 0] = (p[:, :, 0] - cx) * scale + W / 2
    p[:, :, 1] = -(p[:, :, 1] - cy) * scale + H / 2

    # 法线 + 光照
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ln = np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    n = n / ln
    L = np.array([0.4, -0.5, 0.76])
    L = L / np.linalg.norm(L)
    lam = np.clip(n @ L, 0, 1)
    shade = 0.32 + 0.68 * lam

    # 画家算法：按相机深度排序
    depth = tri[:, :, 2].mean(axis=1)
    order = np.argsort(depth)

    img = Image.new("RGB", size, bg)
    d = ImageDraw.Draw(img)
    for i in order:
        s = shade[i]
        col = (int(70 * s + 40), int(85 * s + 45), int(105 * s + 55))
        pts = [(float(p[i, 0, 0]), float(p[i, 0, 1])),
               (float(p[i, 1, 0]), float(p[i, 1, 1])),
               (float(p[i, 2, 0]), float(p[i, 2, 1]))]
        d.polygon(pts, fill=col)
    img.save(out)
    print("rendered:", out, size, "triangles:", len(tris))


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    render(read_stl(src), dst)
