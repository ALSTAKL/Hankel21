# 三元 Hankel 矩阵的行列式极值与构造分类

**ChatGPT**（AI 推导、编程与撰稿） · **ALSTAKL**（项目发起人）

## P4 · 1–26 阶极值矩阵的构造分类

[研究报告](p4/Hankel_P4.pdf) · [逐阶统计](p4/summary.tsv) · [各类代表](p4/classes.tsv) · [交互实验室](p4/Hankel_P4.html) · [完整复核包](p4/Hankel_P4_Code.zip)

按行列式绝对值取最大，1–26 阶合计 7,226 个矩阵。允许独立重排行列及整行整列变号时，按阶合计 30 类。只有 3、11、15、20 阶各有两类。只允许对任意 Hankel 输入都保持结构的行列操作时，共 928 类。

- 7,010 个直接按周期或负周期生成，28 个能通过带符号行列置换化为周期或负周期型，其余 188 个无法这样化简。
- 25 阶最大绝对值为 146,322,302,697,472,000，两套全空间搜索得到相同的 2,000 个矩阵。25 阶次大值仍待确定。
- 1–24 阶和 26 阶次大档共有 2,463 个矩阵。27 阶仅列构造下界，未证明全局最优。
- [OEIS A215723](https://oeis.org/A215723) 已收录相关循环矩阵数值。本项目研究三元 Hankel 全空间，计算结果尚未经过外部独立审核，不主张优先权。

下载 HTML 后用浏览器打开。要复核，请解压完整复核包，进入解压出的 p4 目录运行 `python check.py`。仓库展示部分源码，原始日志和逐矩阵证书均在压缩包内。

## 21 阶原始研究

[中文研究稿](Hankel21_CN.pdf) · [English manuscript](Hankel21_EN.pdf) · [全部取等矩阵](extrema.tsv)

A computer-assisted mathematical proof for the Hankel21 problem, including the manuscript, source code, and reproducible verification.

## 22–24 阶扩展研究

[结果与证明说明](orders-22-24/README.md) · [1,688 个取等矩阵](orders-22-24/levels.tsv) · [复核代码](orders-22-24/verify.py)

## 21 阶结果

按零起始下标令 H[i,j] = w[i+j]，其中 w 是由 −1、0、1 组成的长度 41 的序列。
下表每个计数都保留全部对称情形。所有 312 个序列均收录于 extrema.tsv。

|行列式绝对值|带正号的矩阵|带负号的矩阵|特征|
|---|---|---|---|
|41,248,865,910,784|84|84|均不含零|
|39,986,145,525,760|72|72|恰有一个零，位于左上角或右下角|

两档之间无其他取值。第二档恰为第一档的 95/98，也是要求至少含一个零时的最大绝对值。该结论仅针对 21 阶和字母表 {−1,0,1}。证明依赖可重算的有限枚举。研究稿尚未通过同行评审或证明助手核验，未作优先权声明。

## 复核

在解压后的目录中打开终端。使用 Python 3.10 或更高版本。复核程序只用 Python 标准库。Windows 上可用 python，部分系统需改用 python3。

1. 快速检查现存日志、计数、阈值和所有取等矩阵。此步骤不重做搜索。

       python verify.py

2. 完整复核需要 C++17 编译器。Windows 可使用带 C++ 桌面开发组件的 Visual Studio 或相应开发者命令行，其他系统可使用 GCC 或 Clang。运行以下命令会在临时目录编译、重新执行两套全搜索，并逐行比对日志。

       python reproduce.py

   可用 --threads 4 调整线程数。默认最多用 8 个线程。若处理器支持 AVX2，可加 --avx2。默认使用标量版本。只复算一套时可加 --engine sweep 或 --engine gram，另一套将只检查已有日志。完整复算的最后两行应包含 PASS 和 “Full search rerun in this invocation: sweep, gram”。

3. 已经编译好程序时，可以直接把可执行文件路径传给 verify.py。

       python verify.py --sweep ./sweep --gram ./gram --threads 8

   Windows 文件名一般是 sweep.exe 和 gram.exe。编译或校验失败时脚本会返回非零退出状态。正常复核不修改保存的日志。--write-tsv 是维护选项，只用于重建两张数据表。

## 文件说明

|文件|用途|
|---|---|
|paper.typ|中英文稿共用的可编辑 Typst 源文件。读取同目录的 coverage.tsv|
|sweep.cpp|搜索 A，以整数行变换估计体积，合并变号与反转对称性。默认标量，USE_AVX2 为可选向量化实现|
|gram.cpp|搜索 B，从相反的一侧开始，以带对角修正的整数 Schur 补递推，不合并对称性|
|reproduce.py|编译两套程序并调用复核脚本。可执行文件只写入临时目录|
|verify.py|按精确整数校验阈值、覆盖恒等式、候选行列式、参数族及符号|
|sweep.log、gram.log|两套程序的原始逐层计数，随后列出未被上界排除的完整序列|
|coverage.tsv|按深度统计搜索节点与被排除的完整序列数。搜索 A 的起始对称约化单独处理|
|extrema.tsv|所有 312 个取等序列、相应带符号行列式、式 (1) 的四个参数和置零下标。−1 表示未置零|
|replay.log|一次重新编译后对两套程序进行完整重跑与逐行比对的输出|

extrema.tsv 的 word 列用减号、数字 0 和加号编码。请用文本编辑器读取，或以“文本”类型导入表格软件。数据本身不含公式。下式可从表的第一行恢复矩阵，适用于 Python。

    import csv
    with open("extrema.tsv", encoding="ascii") as f:
        row = next(csv.DictReader(f, delimiter="\t"))
    w = ["-0+".index(c) - 1 for c in row["word"]]
    H = [w[j:j + 21] for j in range(21)]
    print(row["determinant"])
    print(*H, sep="\n")

## 核验重点

先看论文第 2、3 节的两个构造，再看第 4、5 节的零元素预算和体积估计。第 7 节的程序不合并任何对称情形，可以单独用于复核上界。第 8 节的覆盖恒等式能检查逐层账目，单独看这个恒等式无法保证每次排除都正确。复核全称命题还需要检查上界推导、程序与分支覆盖，并重跑枚举。

搜索 A 的 109 个末端候选中有 39 个达到门槛。对它们做 8 种对称变换并去重后，与搜索 B 的 312 个末端候选逐项相等。所有候选由 Bareiss 消元计算带符号行列式。全部 312 个入选矩阵再以牛顿恒等式和幂迹复算。程序没有调用浮点线性代数库。

原始环境为 Windows x64、MSVC 19.52、Python 3.15.1。两套程序采用不同递推，共用同一个零数界与剩余行范数估计。两者均由本次研究工作编写，不等同于外部独立审稿。

## 编辑论文

可使用 Typst 0.15.2 重排两版论文，数学复算无需安装 Typst。

    typst compile --input lang=zh paper.typ Hankel21_CN.pdf
    typst compile --input lang=en paper.typ Hankel21_EN.pdf

中文默认使用宋体和微软雅黑。可通过 --input serif="Noto Serif CJK SC" --input sans="Noto Sans CJK SC" 指定已安装的替代字体。英文标题和正文使用 Libertinus Serif，英文无衬线字体默认为 Arial，也可通过 sans 参数改用已安装字体。可用 author 参数设置贡献说明。论文第 7 页包含文献链接、软件说明及 AI 辅助声明。

---

# Reproduction notes in English

All indices start at zero. Each 41-symbol word determines one Hankel matrix H[i,j] = w[i+j]. The two largest absolute determinants are 41,248,865,910,784 and 39,986,145,525,760. They are attained by 168 and 144 matrices. The second level is the maximum for matrices containing a zero.

Run from the extracted directory with Python 3.10+ and a C++17 compiler. No Python packages are required.

    python verify.py
    python reproduce.py --threads 8

The first command checks the supplied logs only. The second compiles both engines in a temporary directory, reruns both exhaustive searches and compares each output line before checking the determinants and families. The final line should report both sweep and gram. An AVX2-capable x86 computer can use --avx2. For separate replays use --engine sweep or --engine gram. For manual builds on GCC or Clang use the following commands.

    c++ -O3 -std=c++17 -pthread sweep.cpp -o sweep
    c++ -O3 -std=c++17 -pthread gram.cpp -o gram
    python verify.py --sweep ./sweep --gram ./gram --threads 8

The deterministic logs contain a header, depth counts, a node total, and sorted candidate words. In coverage.tsv, seen means visited prefixes, cut counts failures of that depth's bound, and skipped counts rejections before visiting a child. Search A uses normalized centers. Search B uses no symmetry quotient. Its final column counts complete words excluded at each depth. The aggregate count is a consistency check. A full proof audit must also check the pruning inequalities, the traversal, and the actual computation.

In extrema.tsv, word uses the symbols -, 0, + for the three values. Load the column as text. The parameter columns epsilon, delta, a, b are as in (1). A zero_index of −1 means no alteration. In all other cases it is the changed position in the word, either 0 or 40. Exact signed determinants are checked by both fraction-free elimination and the Newton trace recursion. The supplied Typst document can be typeset with the two commands above. The manuscript is an AI-assisted research draft, with no claim of priority, external peer review or formal verification.
