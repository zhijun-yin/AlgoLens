# AlgoLens × CounterLab · 从反例到性能

**[打开双实验演示](index.html)**，或在 Windows 上双击 [lab.cmd](lab.cmd) 选择自己的 C++ 源文件。桌面入口需要 Windows Python 3.12 以上、Tkinter、WSL Ubuntu 24.04 及下文的 Linux 工具链。新版桌面入口每次在 `out` 下新建独立目录，完成后自动打开 HTML 结果。只运行自己信任的程序和生成器。

![预检和性能对照](docs/lab.png)

## 两分钟演示

1. 在桌面窗口选择「载入错误示例」，再选「开始实验」。[late.cpp](examples/late.cpp) 写成了 `q.front() < i - k`，第 6 组 `[0, 1], k = 1` 输出 `0 0`，本应为 `0 1`。批量错误独立重跑成功复现，随后停止计时。[离线反例回放](demo/failure/index.html) 可以逐步切换内置算法，下载输入、期望输出和实测输出。
2. 重新选择「滑动窗口」，用 [window.cpp](examples/window.cpp) 与 [scan.cpp](examples/scan.cpp) 对照。两者各核对 21,324 组，再取 4 种分布、6 个规模、每组 3 次，共 144 次计时和输出校验。[实测报告](demo/window/index.html) 可切换比较次数和核心耗时。
3. 拖动首页的规模滑块。升序输入 n = 8,192、k = 2,048 时，逐窗扫描做 (n−k+1)(k−1) = 12,578,815 次值比较，单调队列做 8,191 次。这里的比值描述比较次数，耗时比需看单独的计时曲线。每个下标入队一次、最多出队一次，队列时间 O(n)，辅助空间 O(k)。逐窗扫描时间 O((n−k+1)k)，辅助空间 O(1)，均不含输入和返回结果。

![实测不符时的复现材料与模拟过程](docs/failure.png)

## 换成另一道题

下列命令在 WSL 的项目目录中执行。第一条用于演示失败，预期退出码为 1。其他命令预期正常完成。省略源码时使用该题的示例程序。

```bash
python3 benchmark.py examples/late.cpp --task window --out out/failure
python3 benchmark.py examples/window.cpp examples/scan.cpp --task window --sizes 256 512 1024 2048 4096 8192 --repeat 3 --out out/window
python3 benchmark.py --task power --out out/power
python3 benchmark.py --task inversions --out out/inversions
python3 benchmark.py --task topo --out out/topo
```

四种题型遵循 [CounterLab](https://github.com/zhijun-yin/CounterLab) 的批量协议，首行 T，随后每组一行，每组输出一行整数。预检一次传入整个小规模测试域。计时每次只传一组，T = 1。批量有错时再次单独运行该行。未复现时保留整批输入，避免把跨组错误误判为单个用例错误。回放只模拟可以产生相同输出的内置规则或用户选定的规则，无法观测任意外部程序的实际内部变量。

| 题型 | 每组输入 | 输出 | 预检数量 | 扩大规模时的答案算法 |
| --- | --- | --- | ---: | --- |
| window | n k 和 n 个整数 | 窗口最小值序列 | 21,324 | 双端队列 |
| power | 英文字母串 | 完整重复次数 | 2,046 | 双倍串中首次非零匹配 |
| inversions | n 和 n 个整数 | 严格逆序对数 | 3,279 | 坐标压缩与树状数组 |
| topo | n m 和 m 对边端点，编号从 1 开始 | 字典序最小拓扑序 | 572 | 入度表与小根堆 |

小规模输入、独立朴素解的输出、可视化代码和样式来自同一用户的 CounterLab，版本 [e94926e](https://github.com/zhijun-yin/CounterLab/tree/e94926e)。[同步脚本](scripts/sync-counterlab.cjs) 逐例交叉核对后写出随项目提供的 `src/counterlab.json.gz`。运行时不需要 Node 或相邻项目。若要重新生成，在当前仓库执行 `node scripts/sync-counterlab.cjs ../CounterLab`。更换实测结果后可运行 `python scripts/showcase.py` 重建离线首页。

其他题型可自定义标准输入与输出，见下文。自定义脚本可提供 `CHECK_SIZES` 指定预检规模，默认 [2,3,5,8]。没有标准答案的组不计入已核对数量。一组预检失败就取消整次性能比较。穷举只覆盖声明的测试域，大规模参考解也可能与目标程序共享思路，不能把通过测试等同于形式证明。

## 排序和自定义程序

输入 1 或 2 份本地 C++ 程序和可选题目生成器，比较运行时间、内存、比较次数与交换次数，找出当前测试分布里最慢的一组大输入。报告用真实测量值拟合经验增长模型。

**离线查看** [排序实验](demo/index.html) 或 [普通 C++ 求和实验](demo/sum/index.html)。选择输入分布和指标，切换纵轴刻度，点击数据点查看中位数及耗时范围。报告可以下载测量数据和最大规模下最慢的标准输入。保留同目录的 `slowest_*.txt`。

![排序实测](docs/preview.png)

## 运行与换题

实测 Windows + WSL Ubuntu 24.04、G++ 13.3、Python 3.12、GNU time（`/usr/bin/time`）。无需 Python 第三方包。**双击 [run.cmd](run.cmd)** 即可重跑演示并打开 `out/index.html`。内置报告保存在 demo，不受重跑影响。以下命令在项目目录的 Linux 或 WSL 终端执行。在 Windows PowerShell 中可以给每行加前缀 `wsl.exe -d Ubuntu-24.04 -- `。

```bash
python3 benchmark.py
python3 benchmark.py examples/quick.cpp examples/heap.cpp --sizes 256 512 1024 2048 4096 --repeat 5 --out out/pair
python3 benchmark.py examples/sum.cpp --cases examples/sum_cases.py --sizes 500 2000 8000 32000 --repeat 3 --out out/sum
python3 -m unittest -v
```

- 直接测排序程序时，程序从标准输入读一个 n 和 n 个整数，输出升序结果。驱动逐个空白分隔字段与 Python `sorted` 比较。
- 换题时参照 [sum_cases.py](examples/sum_cases.py) 定义 `SHAPES` 和 `make_case(n, shape, seed)`，返回标准输入字符串和预期输出字符串。预期输出为 `None` 时跳过核对并在报告中反映。程序不需要任何指定算法。两份程序必须接受同一批标准输入，使用不同文件名。
- 对普通程序测量从创建进程到读完输出的总墙钟时间，包含启动、GNU time 和 I/O。需排除启动开销时，可以仿照 [quick.cpp](examples/quick.cpp) 使用 [runner.hpp](src/runner.hpp)，在 `solve` 内调用 `Stats.less` 和 `Stats.exchange`。这时记录核心段耗时和显式操作计数。循环中的计数也会增加耗时，原地自交换不计数。两种计时口径不同，报告不计算混合口径的时间比。
- 只运行自己信任的源文件和生成器。程序以当前用户权限在临时目录运行，无隔离沙箱，默认单次测量时限 3 秒，`--timeout` 可调整。错误输出、非零退出、超时会中止测量并保存失败输入 `failure.txt`。输入、输出均使用内存，避免用本工具运行无限输出或不受信任的代码。每次运行会覆盖同一输出目录内的同名报告，需保留历史时指定新的 `--out`。

## 实测结果

本地快排取末元素作轴，堆排序用大根堆。五种分布、七个规模、每组重复五次，共 **350 次运行全部核对通过**。在同一输入上重复测量，报告使用中位数。种子为 20261212，各规模使用种子加 n。[完整原始数据](demo/results.json) 附每次核心耗时与各指标的组中位数。

| n = 8192 | 快排比较次数 | 堆排序比较次数 | 快排中位耗时 | 堆排序中位耗时 |
| --- | ---: | ---: | ---: | ---: |
| 随机排列 | 126,217 | 187,690 | 882.461 µs | 1,162.751 µs |
| 升序 | 33,550,336 | 194,316 | 43,482.143 µs | 768.325 µs |
| 降序 | 33,550,336 | 180,760 | 44,456.167 µs | 848.066 µs |

升序时末元素总是最大，划分后的长侧每轮只减少 1 个元素。比较次数为 (n−1)+(n−2)+…+1 = n(n−1)/2。测试把这个公式与升序、降序的每个实测点逐一核对。短侧递归控制栈深度 O(log n)，时间最坏仍为 Θ(n²)。堆排序建堆 O(n)，每次取顶和下沉 O(log n)，总时间 O(n log n)，辅助空间 O(1)。图里内存显示进程峰值 RSS，包含运行库和输入数据。

## 拟合与边界

[src/fit.py](src/fit.py) 在原始数值上拟合 y = a f(n) + b，a、b 非负。候选 f 为 log n、n、n log n、n²、n³。若无约束最优截距为负就在 b=0 的边界重新算斜率。取残差最小的模型，展示 R²。R² 小于 0.95 或前两名相差不到 0.005 时提示不确定。相对波动不到均值 10% 时显示近似平坦。图的对数刻度只用于显示。

拟合计算对每个指标耗时 O(模型数 × 规模数)。真正开销主要是编译和重复运行候选程序。有限样本会受噪声和常数项影响，不能证明渐近阶数。最慢输入仅从已测分布和种子中挑选。后续可加入多种子分位数和自适应生成。普通求和示例已完成 24 次输出核对，短进程的时间容易被启动开销主导。

WSL 下 14 项测试通过，包括四个大规模参考解逐一对照全部 27,221 个小输入、跨组状态、异常格式、失败复现、合成曲线、计数公式、计时口径、异常退出和超时。R² 小于 0.95 时显示「信号不足」。内置 C++ 示例为本项目实现，进程 RSS 来自 GNU time，图表用原生 SVG 绘制。排序和求和演示沿用 v0.1.0 的测量数据，未追溯添加当时没有执行的预检。

### 浏览器验收与协作记录

在 Windows 端可以执行 `python scripts/check-paths.py` 验证项目外中文和空格路径。脚本在仓库同级临时文件夹创建测试用的求和源码和生成器，经 WSL 编译并预检，报告保存在 out。另已实测从项目外直接选择原版 CounterLab 的 window.cpp，预检 21,324 组均通过。

日常使用不依赖浏览器自动化。可选验收脚本需要 Chrome、Node.js 22 和 Playwright。安装 `npm install --no-save --package-lock=false playwright@1.62.1` 后执行 `node scripts/check-ui.cjs`。加 `--capture` 会更新 README 的实际截图。

项目由用户提出数据结构课程大作业需求并选择实施方向。OpenAI Codex 参与方案设计、代码、验证、截图和本说明编写。学生的独立检查、修改与反思还需按实际完成情况记录。当前为本地可运行版本。
