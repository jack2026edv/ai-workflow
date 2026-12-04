# 同一个齿轮，两种写法

> 用 OpenSCAD 和 Forma 各做一次"两个咬合的齿轮"，对比代码长度、表达方式和输出的信息量。
> 实测环境：Windows，无独显（WASM 软件渲染），Forma 0.4.5。

---

## OpenSCAD：25 行，一个齿轮

```openscad
teeth   = 18;
module_m = 3;
thick   = 6;
bore    = 4;

pitch_r = module_m * teeth / 2;
tip_r   = pitch_r + module_m;
root_r  = pitch_r - 1.25 * module_m;

module gear() {
    union() {
        cylinder(h = thick, r = root_r, $fn = 64);
        for (i = [0 : teeth - 1])
            rotate([0, 0, i * 360 / teeth])
                translate([0, 0, thick / 2])
                    cube([module_m * 1.6, module_m * 2.2, thick], center = true);
    }
}

difference() {
    gear();
    translate([0, 0, -1]) cylinder(h = thick + 2, r = bore, $fn = 48);
}
```

- 没倒角、没材质、没第二个齿轮
- 齿形是自己拼的近似（不是真渐开线）
- 渲染要开 GUI 按 F6

---

## Forma：9 行，两个齿轮

```
units("mm")

g1 = gear(18, m=3, h=6, bore=4)
  | bevel(vertical, 0.35)
  | mat("steel", color=(0.62,0.66,0.72), metallic=0.85, roughness=0.30)

g2 = gear(12, m=3, h=6, bore=4)
  | bevel(vertical, 0.35)
  | rot(0,0,15)
  | move(45,0,0)
  | mat("brass", color=(0.85,0.68,0.35), metallic=0.90, roughness=0.22)
```

- `gear()` 是内置原语（模数、齿数、厚度、孔径都是参数）
- 倒角一行，**选的是语义边**（`vertical`），不用算索引
- 两个齿轮、材质、咬合位置，全在 9 行里
- 一次命令：`39 ms`，输出 GLB + 四视图 PNG

![两个齿轮](gears-forma.png)

---

## 真正的差别：语义 vs 坐标

OpenSCAD 的操作对象是**坐标和索引**：

```openscad
rotate([0, 0, i * 360 / teeth])
translate([0, 0, thick / 2])
```

Forma 的操作对象是**语义**：

```
| bevel(vertical, 0.35)
| cut(cyl(0.5, 1), at=[(-1.4,-0.5,0), ...])
```

`vertical`、`top_rim`、`outer_rim`、`sharp` 这些是**面/边的类别名**。

对 AI 来说这是决定性的：**模型不用记住几何编号，只要说"倒竖边"**。这也是 Forma 声称 token 消耗能降 3.5 倍的原因——不是模型更聪明，是输入更短。

---

## 输出信息量也不同

跑完 Forma 会打印这些：

```
- g1: V=640 F=960 WT=ok NM=0 B=0 g=1 vol=12942.154 bbox=[-30,-29.64,-3]..[30,29.64,3]
  tags: bevel(960) bottom(320) hole(32) side(288) top(320)
query: section(g1, z=3.000): loops=2 area=2157.0257 perim=369.1545
```

| 字段 | 意思 |
| --- | --- |
| `WT=ok` | **watertight（封闭实体）**，能 3D 打印 |
| `vol` | 体积（mm³） |
| `tags` | 面被自动分类：倒角 / 顶 / 底 / 孔 / 侧 |
| `section` | 截面环数、面积、周长 |

**OpenSCAD 不会告诉你这些。** 它只负责生成几何，能不能打印要你自己判断。

---

## 但要清醒：它还是 alpha

| | OpenSCAD | Forma |
| --- | --- | --- |
| 版本 | 2021.01（稳定） | **0.4.5（alpha）** |
| 图形界面 | ✅ 有 | ❌ 只有 CLI |
| 教程 / 社区 | 海量 | 几乎没有 |
| 适用 | 手工参数化建模 | **给 agent 调用的建模后端** |

**结论**：现在学 OpenSCAD 更实用；Forma 是"知道它存在、趋势在这边"。

---

## 怎么复现

```bash
# 从 npm 拉包（本机 npm 被执行策略拦了，所以直接下 tarball）
# 然后：
node tools/forma/package/bin/forma.mjs eval --scene --strict \
  --out gears.glb --render gears.png --size 700 gears.pipe
```

**结果**：`OK [39.28ms] parts=2` → `gears.glb` 71 KB + `gears.png` 51 KB。

零 GPU、纯 WASM、不需要装 Rust。
