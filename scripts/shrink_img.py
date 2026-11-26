# -*- coding: utf-8 -*-
"""压图 —— 把图片缩到适合贴进聊天窗口的尺寸

用法：
  1. 把图片（或整个文件夹）拖到「压图.cmd」上
  2. 或者命令行：python 压图.py 图片1.png 图片2.jpg 文件夹

输出：同名文件加 _s 后缀，长边压到 1024，JPEG 质量 85，通常能小到原来的 1/4 ~ 1/10。
原图不动，放心用。
"""
import sys
from pathlib import Path

from PIL import Image

MAX_EDGE = 1024
QUALITY = 85
EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tif", ".tiff"}


def shrink(p: Path) -> Path | None:
    try:
        img = Image.open(p)
    except Exception as e:
        print(f"  跳过 {p.name}：打不开（{e}）")
        return None
    orig_mode = img.mode
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    w, h = img.size
    scale = min(1.0, MAX_EDGE / max(w, h))
    if scale < 1.0:
        img = img.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.LANCZOS)

    # 省 token 靠的是「像素尺寸」变小，不是文件体积 —— 所以这里按格式选编码：
    # 有透明通道的留 PNG，其余一律 JPEG（截图的文字在 q90 下依然清楚）。
    has_alpha = orig_mode in ("RGBA", "LA", "P") and p.suffix.lower() in (".png", ".webp", ".tif", ".tiff")
    if has_alpha:
        out = p.with_name(p.stem + "_s.png")
        img.save(out, "PNG", optimize=True)
    else:
        out = p.with_name(p.stem + "_s.jpg")
        img.save(out, "JPEG", quality=90, optimize=True)
    before, after = p.stat().st_size, out.stat().st_size
    t_old = round(w * h / 750)
    t_new = round(img.width * img.height / 750)
    print(f"  {p.name}: {w}x{h} {before/1024:.0f}KB (~{t_old} token) → "
          f"{img.width}x{img.height} {after/1024:.0f}KB (~{t_new} token)")
    return out


def main():
    targets = []
    for a in sys.argv[1:]:
        p = Path(a)
        if p.is_dir():
            targets += [x for x in p.iterdir() if x.suffix.lower() in EXTS]
        elif p.exists() and p.suffix.lower() in EXTS:
            targets.append(p)
    if not targets:
        print("没找到图片。把图片或文件夹拖到「压图.cmd」上再试。")
        input("按回车关闭…")
        return
    print(f"共 {len(targets)} 张，长边压到 {MAX_EDGE}：")
    outs = [shrink(p) for p in targets]
    print(f"\n完成 {sum(1 for o in outs if o)} 张，输出在各自原目录（文件名带 _s）。")
    input("按回车关闭…")


if __name__ == "__main__":
    main()
