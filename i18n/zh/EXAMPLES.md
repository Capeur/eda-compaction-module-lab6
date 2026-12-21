# 示例 —— 一维压实（X 轴过程）

轨道 A（实现）。标准实例是 `examples/tiny_compact.json`（芯片 24×10，min_gap 1，单元
A(0,2)-(4,5) B(8,2)-(12,5) C(16,1)-(20,6) + 导线 W(4,7)-(16,7) 在 M1 上）。答案钥匙是
`examples/compact_1d_check.py`；**下面的每个数字都由该检查器打印**
（`python3 examples/compact_1d_check.py --show`，`--json`）。从本模块文件夹运行它；它只需要 Python 标准库
（`--vs-node` 还需要 `node`）。该过程**完全确定** —— 没有任何地方有 PRNG ——
所以 Python 和 JavaScript 在每个实例和探针上逐位一致（`--vs-node` 运行 `examples/compact_node.mjs`，
它是书面规则的忠实 JS 移植，并深度比较两个输出）。

范围（Lab 06 边界，仅 X 轴）：对 **X 轴整体**的 一维压实过程 —— 构建图 → 最长路径位置 → **重写实际的 X 坐标** →
前/后跨度 → `improved` 标志 → 间隙恰好到 min_gap → Y 轴不动 → 合法性保持。图构建（Lab 04）和最长路径松弛（Lab 05）
是先决条件，各用一句话引用，不在这里重新讲解。

## 目标

对一个布局运行一次 X 轴压实过程并报告有什么变化：标准实例上的宽度从 **20 → 14** 下降，间隙 A–B 和 B–C
从 **4 → 恰好 min_gap 1** 缩小，每个 Y 坐标都保持不动，导线 W 在 X 轴上滑动但保持豁免合法性，而且结果仍然合法。

## 定义（规则原样写出 —— R1…R13 在检查器的 docstring 中）

- **R1 bbox/span 覆盖所有对象**（单元和导线）：`width`/`height` = bbox 跨度；零高度的导线在 `object_area` 中算作
  高度 1；`whitespace` = chip_area − object_area。标准值：width **20**，height **6**，bbox.y1 **7**，
  object_area **56**，whitespace **184**。
- **R2 图节点**：每个对象在 x 上有 `L_<id>`/`R_<id>`；导线**仅**在 x 上被保留在图中。
- **R3 大小边**：每个对象一条 `(hi, lo, size)`，size 整型转换并钳制 ≥ 1。
- **R4 间隙边**：仅在投影在正交轴上**严格重叠**的对之间；对象按 lo 排序（稳定）；在**第一个**投影重叠的右对象处
  发出边（相接触的对 —— `left.hi <= right.lo` —— 也会获得它），然后 **break**（仅第一次重叠，R13）。
- **R5 芯片锚点**：`SRC_X` + 从每个 lo 节点发出的 0 权重边，**仅**当布局有芯片时。
- **R6 整型转换**：区间、大小、权重都被 `int()` 截断；实例约定：整数坐标。
- **R7 最长路径**：松弛，epsilon 1e-12，上限 `len(edges)+len(nodes)+1`，结尾 `SRC_*` 被强制为 0，
  不可达节点保持 0；边顺序不改变结果。
- **R8 坐标重写（被拥有的、对奇偶性关键的规则）**：`int(round(pos))` —— Python 的 round() 是 **half-even**
  （0.5→0, 2.5→2, 4.5→4, −0.5→0, −2.5→−2），**不是** JS `Math.round` 的 half-up。只有选定的轴被重写；
  输入布局从不被修改。
- **R9 前/后跨度 + improved**：在所有对象的 bbox 上计算跨度；`improved` = **严格** `after < before` ——
  相等给出 False，*增长*布局的过程也给出 False。
- **R10 过程后的间隙**：受约束的对落在**恰好** min_gap；相等是合法的（R12）。
  `gap_between(layout, a, b, axis)` = `max(0, max(b.lo − a.hi, a.lo − b.hi))`。
- **R11 Y 轴不动**：纯 X 轴过程从不修改 y0/y1；导线在 X 轴上滑动但保持豁免。
- **R12 is_legal**：在非导线 rect 上逐对检查；重叠时不合法（`dx==0 && dy==0`）或某个轴上
  `0 < gap < min_gap` 而另一个轴相接触时；**在恰好 min_gap 处相等通过**；对角近错过
  （`0<dx<gap` 且 `0<dy<gap`）**不**被捕获（共享盲点，Lab 03 拥有该规则）；默认间隙 = `layout["min_gap"]`。
- **R13 仅第一次重叠的 break 怪癖**：第一个投影重叠的右邻居在轴上也重叠它的左对象不发出边并跳过后续候选 ——
  在这样的输入上，两个孪生实现的过程都可能产生**不合法**的布局（探针 `quirk_b`）。在两个孪生实现中保持相同；
  Lab 04 拥有图构建；检查器实例避免这样的输入。

## API（`--impl` 寻找什么）

`data`/`layout` 是从 `examples/*.json` 文件加载的实例字典。在它们存在的地方与 `common/solvers.py` 签名相同。
您尚未编写的函数会被报告为 SKIP；永远不要修改给您的布局（`compact_1d` 和 `apply_axis_positions` 在副本上工作）。
您的 `compact_1d` 可以从 `common/solvers.py`（Lab 04/05）导入先决条件 `build_constraint_graph` /
`longest_path_compact` —— 当存在时检查器把 `common/` 放到 `sys.path`。

```python
def layout_stats(data)                        -> {"bbox", "width", "height", "chip_width",
                                                  "chip_height", "object_area", "whitespace",
                                                  "object_count"}          # R1: ALL objects
def apply_axis_positions(layout, axis, pos)    -> NEW layout dict           # R8: half-even rewrite
def compact_1d(layout, axis="x")              -> {"layout", "axis", "graph", "positions",
                                                  "constraint_count", "before_span",
                                                  "after_span", "improved"}  # the whole pass
def gap_between(layout, a_id, b_id, axis="x")  -> int                       # R10
def is_legal(layout, min_gap=None)            -> bool                      # R12
```

## 伪代码

```text
INPUT:  layout (chip, min_gap, objects), axis = "x"
before  = layout_stats(layout)                     # R1: bbox over ALL objects
graph   = build_constraint_graph(layout, "x")      # R2-R5 (Lab 04 prerequisite)
pos     = longest_path_compact(graph)              # R7 (Lab 05 prerequisite)
after   = apply_axis_positions(layout, "x", pos)   # R8: int(round()) HALF-EVEN, X only (R11)
stats   = layout_stats(after)
OUTPUT: before_span = before.width, after_span = stats.width,
        improved = after_span < before_span STRICT (R9),
        gaps of constrained pairs = exactly min_gap (R10), is_legal(after) (R12)
```

## 黄金值 1 —— 标准实例（`examples/tiny_compact.json`）

| 量 | 值 | 为什么重要 |
|---|---|---|
| R1 统计 | bbox {x0 0, y0 1, x1 20, y1 7}，width **20**，height **6**，object_area **56**，whitespace **184**，count **4** | bbox 覆盖所有对象 —— 导线设定 y1 = 7 |
| R2–R5 图 x | **9 个节点**，**10 条边** = 4 大小 + 2 间隙 + 4 锚 | 上游的 `GOLDENS.xConstraintMin = 8` 已过时；真实计数是 10 |
| 排序边 | `[R_A,L_A,4] [R_B,L_B,4] [R_C,L_C,4] [R_W,L_W,12]` · `[L_B,R_A,1] [L_C,R_B,1]` · `[L_A,SRC_X,0] [L_B,SRC_X,0] [L_C,SRC_X,0] [L_W,SRC_X,0]` | 导线 W 获得大小边（12）和锚点；W 不投影到任何单元 → W 没有间隙边 |
| R7 最长路径 x | `L_A=0 R_A=4 L_B=5 R_B=9 L_C=10 R_C=14 L_W=0 R_W=12 SRC_X=0` | 图节点上的标签（Lab 05） |
| R9 过程 | before_span **20** → after_span **14**，improved **true**，constraint_count **10** | 被拥有的黄金值 |
| R8 后坐标 | A(0,2)-(4,5) · B(5,2)-(9,5) · C(10,1)-(14,6) · W(0,7)-(12,7) | 几何真的移动了（Lab 05 的标签没有） |
| R10 间隙 | A–B **4 → 1**，B–C **4 → 1** | 恰好 min_gap，不是更小 |
| R11 Y 轴不动 | **true** —— 每个 y0/y1 不变；W 滑动 x 4→0，16→12 | 到 Lab 07 的移交钩子 |
| R12 合法性 | 之前 **true**，之后 **true** | 在 min_gap 处相等通过 |

## 黄金值 2 —— 五个小实例，各翻转一个结果

| 文件 | 变化内容 | 翻转（都来自检查器） |
|---|---|---|
| `examples/already_compact.json` | 其过程**之后**的标准实例（间隙已经在 min_gap） | 跨度 **14 → 14**，improved **false**（严格 `<`，R9）；间隙保持 1 → 1；同一个 10 边图 |
| `examples/touching.json` | A(0,0)-(4,4) 和 B(4,0)-(8,4) **相接触**（间隙 0） | 相接触的对仍获得间隙边（R4）：5 条边；过程推 B 4→5，间隙 **0 → 1**，跨度**增长 8 → 9**，improved **false**；合法性翻转 **illegal → legal**（相接触是 `dx==0 && dy==0`） |
| `examples/no_wire.json` | **没有**导线 W 的标准单元 | X 轴过程仍 **20 → 14** improved true，但高度翻转 **6 → 5**，object_area **56 → 44**，whitespace **184 → 196**，图 **10 → 8 条边**（R1：bbox 包含导线） |
| `examples/min_gap3.json` | **min_gap 3** 的标准实例 | 间隙边携带权重 **3**；间隙 **4 → 3**；after_span **18**（4+3+4+3+4），不是 14 —— 压实宽度从 JSON 推导，不是常数 |
| `examples/two_rows.json` | **两个不重叠的 y 行**中的四个单元（y 0–3 和 y 5–8） | 间隙边仅在行内（A→B，C→D），**没有跨行边**（R4 严格投影重叠）；每行独立压实到 x 0..9；跨度 **16 → 9** |

用 `python3 examples/compact_1d_check.py --instance examples/touching.json --show` 运行其中任何一个。

## 探针（由检查器固定的规则）

- **R8 舍入**：`int(round(v))` 对于 `[0.5, 1.5, 2.5, 3.5, 4.5, 10.5, −0.5, −2.5]` →
  **[0, 2, 2, 4, 4, 10, 0, −2]**（half-even）。手动输入的位置 `{L_A: 0.5, R_A: 2.5, L_B: 3.5,
  R_B: 4.5}` → A x**[0, 2]**，B x**[4, 4]** —— half-up 会给出 A[1,3]，B[4,5]。
- **R13 怪癖 quirk_b**：P(0,0)-(10,4)，Q(5,0)-(8,4)，R(12,0)-(14,4) → 唯一的间隙边是
  **`[L_R, R_Q, 1]`**（总共 7 条边）；过程之后 Q(0,0)-(3,4) 位于 P(0,0)-(10,4) **内部**：
  跨度 14 → 10，improved **true**，is_legal **false** —— 两个孪生实现中都如此。已记录的共享怪癖；
  不作为实例使用。
- **R12 is_legal**（gap = 2 显式）：overlap **F**，x_eq_gap **T**（相等通过），
  x_below_gap **F**，y_below_gap **F**，diagonal_near_miss **T**（盲点：未捕获），
  diagonal_eq_gap **T**，touching_x **F**（`dx==0 && dy==0`），wire_overlap_exempt **T**。
- **R7 e4**：图 `{nodes: [SRC_X, A, Z], edges: [[A, SRC_X, 0], [SRC_X, A, 5]]}` →
  **{A: 25, SRC_X: 0, Z: 0}** —— 上限 `len(edges)+len(nodes)+1 = 6` 让 A 能升到 25，源被强制回到 0，
  不可达节点保持 0。反转的边列表给出相同的位置。
- **反转输入**：按相反文件顺序的对象给出相同的过程结果（R4 稳定排序）。

## 试一试

```bash
python3 examples/compact_1d_check.py                     # all PASS (every examples/*.json)
python3 examples/compact_1d_check.py --show              # the rules R1–R13 and every table above
python3 examples/compact_1d_check.py --instance examples/touching.json --show
python3 examples/compact_1d_check.py --impl my_compact.py   # YOUR functions (SKIP for missing ones)
python3 examples/compact_1d_check.py --impl examples/wrong/round_half_up.py        # FAILs on purpose (R8)
python3 examples/compact_1d_check.py --impl examples/wrong/cells_only_bbox.py      # FAILs on purpose (R1)
python3 examples/compact_1d_check.py --impl examples/wrong/improved_nonstrict.py   # FAILs on purpose (R9)
python3 examples/compact_1d_check.py --impl examples/wrong/gap_equality_illegal.py # FAILs on purpose (R12)
python3 examples/compact_1d_check.py --vs-node           # JS and Python agree bit-for-bit
python3 examples/compact_1d_check.py --json > lesson.json  # the replay file for the animated lessons
```

四个 `examples/wrong/*.py` 移植各自恰好破坏一条书面规则，并且必须在恰好那条规则的检查上 FAIL：
`round_half_up.py` 只在 R8 手动输入的探针上失败（得到 `{'A': [1, 3], 'B': [4, 5]}`）；
`cells_only_bbox.py` 在三个包含导线的实例上失败 R1 统计（height 5 vs 6）；
`improved_nonstrict.py` 在 `already_compact` 上失败 R9 improved 检查（True vs False）；
`gap_equality_illegal.py` 在六个实例上的 R12 `is_legal(after)` 检查加上 `x_eq_gap` 探针上失败
（在 min_gap 处相等必须通过）。

## 起始提示（问为什么）

1. 在 `examples/tiny_compact.json` 上运行过程并打印排序的边列表。为什么导线 W 获得大小边和锚点边但没有间隙边（R2/R4）？
2. 为什么 after_span 是 **14** 而不是 12（三个宽度 4 的单元紧密排列没有间隙）？哪些边强制间隙保持在 min_gap（R4/R7）？
3. 在 `examples/already_compact.json` 上过程什么也不改变（14 → 14）。为什么 `improved` 是 **false** 而不是 true（R9 严格）？
4. 在 `examples/touching.json` 上跨度**增长** 8 → 9。为什么一个“压实”过程会让布局变宽，为什么合法性翻转 illegal → legal
   （R4 相接触边，R12 `dx==0 && dy==0`）？
5. 在 `examples/no_wire.json` 上 X 结果不变（20 → 14）但高度翻转 6 → 5。为什么移除一个导线会改变测得的高度
   （R1 bbox 覆盖所有对象）？
6. 在 `examples/min_gap3.json` 上 after_span 是 **18**，不是 14。压实宽度从哪里来 —— 常数还是 JSON（R4 间隙权重，R9）？
7. 在 `examples/two_rows.json` 上跨度下降 16 → 9。为什么两行之间没有间隙边（R4 严格投影重叠），
   如果两行在 y 上重叠一个单位会发生什么？
8. 手动向您的 `apply_axis_positions` 输入位置 `{L_A: 0.5, R_A: 2.5}`。为什么 A 落在 x[0, 2] 而不是 x[1, 3]
   （R8 half-even 对 half-up）？什么时候这个差异在端到端上重要？
9. 写一句话：为什么纯 X 轴过程让 Y 保持不动，Lab 07 对此做什么？

## 预期产物

- 一个包含五个 API 函数和干净 `--impl` 运行（无 FAIL）的文件
- `examples/tiny_compact.json` 的黄金值表，加上您选择的一个翻转实例
- 第 3、4、8 和 9 个提示各一句话
