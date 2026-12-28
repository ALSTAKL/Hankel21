// Recompile with Typst 0.15.2, from the directory containing coverage.tsv.
// typst compile --input lang=en paper.typ Hankel21_EN.pdf
// typst compile --input lang=zh paper.typ Hankel21_CN.pdf
#let en = sys.inputs.at("lang", default: "zh") == "en"
#let tr(x,y) = if en { x } else { y }
#let ink=rgb("#152938")
#let accent=rgb("#08685F")
#let tint=rgb("#E8F2EF")
#let muted=rgb("#506371")
#let linecol=rgb("#B2C5C5")
#let bodyface=if en {("Libertinus Serif",)} else {("Libertinus Serif",sys.inputs.at("serif",default:"SimSun"))}
#let headface=if en {(sys.inputs.at("sans",default:"Arial"),)} else {("Arial",sys.inputs.at("sans",default:"Microsoft YaHei"))}
#let mono="DejaVu Sans Mono"
#let title=tr("The two largest absolute determinants of ternary Hankel matrices of order 21","21 阶三元 Hankel 矩阵的行列式极值与全部等号情形")
#set document(title:title, keywords:("Hankel","determinant","Gram matrix","exact enumeration"))
#set page(paper:"a4",margin:(left:23mm,right:23mm,top:23mm,bottom:22mm),
  header:context [
    #set text(font:headface,size:8.7pt,fill:muted)
    #text(fill:accent,weight:"bold")[#tr("EXTREMAL MATRIX THEORY","矩阵极值问题")]
    #h(1fr)#tr("Ternary Hankel determinants","三元 Hankel 行列式")#h(10pt)·#h(10pt)#tr("Order 21","21 阶")
    #v(-2pt)#line(length:100%,stroke:.5pt+linecol)
  ],
  footer:context [
    #line(length:100%,stroke:.45pt+linecol)
    #v(-2pt)
    #set text(font:headface,size:8.5pt,fill:muted)
    #tr("Research draft","研究稿")#h(10pt)·#h(10pt)2026-12-29
    #h(1fr)#counter(page).display("1")#h(2pt)/#h(2pt)#counter(page).final().first()
  ])
#set text(font:bodyface,size:tr(12.2pt,12pt),fill:ink,lang:tr("en","zh"))
#set par(leading:tr(.75em,.98em),justify:true,spacing:tr(.98em,1.12em))
#show math.equation: set text(font:"New Computer Modern Math",size:12pt)
#show math.equation.where(block:true): set block(above:12pt,below:12pt)
#show raw: set text(font:mono,size:8.7pt)
#show link: set text(fill:accent)
#let sec(i,t)=block(above:16pt,below:11pt,sticky:true)[
  #set text(font:headface,size:15.3pt,weight:"bold")
  #text(fill:accent)[#i]#h(7pt)#t]
#let sub(t)=block(above:15pt,below:9pt,sticky:true)[#text(font:headface,size:11.7pt,fill:accent,weight:"bold")[#t]]
#let label(t)=text(font:headface,fill:accent,weight:"bold",t)
#let cap(t)=block(above:5pt,below:9pt)[#set text(size:tr(10pt,9.8pt),fill:muted);#t]
#let proofend=box(stroke:.7pt+accent,width:6pt,height:6pt)
#let thmfoot(t)=block(width:100%,above:12pt,below:12pt,stroke:(left:1.6pt+accent),inset:(left:10pt,top:2pt,bottom:2pt))[#t]
#let smallnum(num)={
  let s=str(num)
  let l=s.len()
  let txt=""
  for i in range(l) {
    if i!=0 and calc.rem(l - i,3)==0 {txt+=","}
    txt+=s.at(i)
  }
  txt
}
#let mainval = $41 thin 248 thin 865 thin 910 thin 784$
#let subval = $39 thin 986 thin 145 thin 525 thin 760$
#let author = sys.inputs.at("author",default:tr("ChatGPT (AI derivation, code and draft)  ·  ALSTAKL (project initiator)","ChatGPT（AI 推导、程序与撰稿） · ALSTAKL（项目发起人）"))
#align(center)[
  #set par(leading:5pt,justify:false)
  #text(font:tr(bodyface,headface),size:tr(21pt,19.0pt),weight:"bold")[
    #tr([The two largest absolute determinants of\ ternary Hankel matrices of order 21],[21 阶三元 Hankel 矩阵的行列式极值\ 与全部等号情形])]
  #if author!="" {v(7pt);text(size:12pt,author)}
]
#v(5pt)
#block(inset:(left:12pt,right:12pt,top:8pt,bottom:8pt),fill:tint,width:100%)[
  #set text(size:tr(11.3pt,10.8pt))
  #label(tr("Abstract.  ","摘要　"))
  #tr([We determine the two largest distinct values of $abs(det H)$ for order-21 Hankel matrices over ${-1,0,1}$. The maximum equals the known circulant sign-matrix value. All 168 maximizers are sign matrices. The next value is exactly $95/98$ of the maximum. Each of its 144 realizations is obtained by setting a single corner of a maximizer to zero. An explicit spectral calculation gives both levels. Two exhaustive searches with integer upper bounds establish completeness.],
  [本文确定了元素取自 ${-1,0,1}$ 的 21 阶 Hankel 矩阵行列式绝对值的最大值与次大值。最大值等于已知的同阶循环符号矩阵极值，达到最大值的 168 个矩阵均不含零。次大值恰为最大值的 $95/98$。达到次大值的 144 个矩阵都可以从取到最大值的矩阵出发，将左上角或右下角的元素置零得到。谱分解给出两个取值及其构造，两套使用整数上界的穷尽搜索证明分类的完备性。])
]
#sec("1",tr("Problem and classification","问题与分类定理"))
#tr([For a word $w=(w_0,dots.c,w_40) in {-1,0,1}^41$, set $H(w)_(i j)=w_(i+j)$ for $0<=i,j<=20$. Thus each antidiagonal is constant. Reversing the columns gives a Toeplitz matrix and preserves the absolute determinant. Distinct words give distinct matrices. All multiplicities below count matrices before any symmetry reduction.],
[取 $w=(w_0,dots.c,w_40) in {-1,0,1}^41$，令 $H(w)_(i j)=w_(i+j)$，其中 $0<=i,j<=20$。这样的矩阵由 41 个数唯一确定，每条副对角线上的元素相同。将列的次序反转即得 Toeplitz 矩阵，行列式的绝对值保持不变。下文按矩阵本身计数，对称变换所得的不同矩阵分别计入。])

#tr([Let $S={0,1,2,4,8,11,16} subset ZZ slash 21 ZZ$ and put $f(x)=1-2 dot bold(1)_S(x)$, extended with period 21. For $epsilon,delta,a in {-1,1}$ and $b in ZZ slash 21 ZZ$, define],
[在 $ZZ slash 21 ZZ$ 中取 $S={0,1,2,4,8,11,16}$。记 $f(x)=1-2 dot bold(1)_S(x)$，并将它按周期 21 延拓至整数。对 $epsilon,delta,a in {-1,1}$ 及 $b in ZZ slash 21 ZZ$，定义])
$ w_j=epsilon delta^j f(a j + b), quad 0<=j<=40. quad quad "(1)" $
#thmfoot[
  #label(tr("Theorem 1 (computer-assisted).  ","定理 1（计算机辅助证明）　"))
  #tr([The largest and second largest distinct absolute determinants are],[上述矩阵的行列式绝对值的最大值和次大值分别为])
  $ L &= 7 dot 28^3 dot 16^7 = 41 thin 248 thin 865 thin 910 thin 784, \
    T &= 95/98 L = 39 thin 986 thin 145 thin 525 thin 760. $
  #tr([The level $L$ consists precisely of the 168 words (1). The level $T$ consists precisely of the 144 words obtained from (1) by replacing $w_t$ by zero for one $t in {0,40}$ satisfying],
  [达到 $L$ 的恰为式 (1) 的 168 个序列。达到 $T$ 的恰为下述 144 个序列。在式 (1) 中选择一个端点 $t in {0,40}$，只将 $w_t$ 改为零，端点须满足])
  $ (a t + b) mod 7 in {3,5,6}. quad quad "(2)" $
  #tr([The signed determinant is $epsilon L$ or $epsilon T$, respectively.],[两类矩阵的带符号行列式依次为 $epsilon L$ 和 $epsilon T$。])
]
#tr([In particular, $T$ is the sharp bound when a zero is required. The relative loss is $3/98$. The sign-only Toeplitz maximum is also $L$. These statements concern order 21 only.],
[因此，只要要求矩阵至少含有一个零，最优值就恰好下降 $3/98$，约为 3.06%。将式 (1) 对应矩阵的列序反转还可得到同阶符号 Toeplitz 矩阵的最优值 $L$。])

#sub(tr("Relation to previous work","与已有工作的关系"))
#tr([OEIS A034918 and A034917 record the signed Hankel extrema, and A215724 treats sign Toeplitz matrices [1]. A215723 already gives $L$ for circulant sign matrices [2]. Here all maximizers turn out to be periodic up to an alternating sign. The computation in [4] reports a strict advantage for zeros at order 20. We adapt the central-row strategy of [3,4]. The related binary problem in [5] uses the alphabet ${0,1}$.],
[OEIS 的 A034918、A034917 记录 Hankel 矩阵的带符号极值，A215724 记录符号 Toeplitz 矩阵的绝对极值 [1]。A215723 已给出循环符号矩阵的对应值 $L$ [2]。本题不预设周期性。文献 [4] 报告在 20 阶时允许零能严格提高最大值。我们沿用文献 [3,4] 从中央行向两侧扩展的思路。文献 [5] 研究的二元问题取值为 ${0,1}$。])
#pagebreak()

#sec("2",tr("The period-21 construction","周期 21 的构造与谱分解"))
#tr([Write $C_(i j)= f(a(i+j)+b)$, $D=op("diag")(delta^i)$, and let $J$ denote the all-ones matrix. Then $H=epsilon D C D$. To compute $C C^top$, set $m(h)=abs(S ∩ (S+h))$. Counting differences in $S$ gives],
[令 $C_(i j)=f(a(i+j)+b)$，$D=op("diag")(delta^i)$，$J$ 为全一矩阵，则 $H=epsilon D C D$。为计算 $C C^top$，记 $m(h)=abs(S ∩ (S+h))$。对 $S$ 中的元素两两作差，可得])
$ m(0)=7, quad m(7)=m(14)=3, quad m(h)=2 "  " (h mod 7 != 0). $
#tr([Two rows displaced by $h$ have inner product $21-4 abs(S)+4m(a h)$. If $B_(i j)=bold(1)_(i equiv j thin ("mod" 7))$, this yields],
[相距 $h$ 行的内积为 $21-4 abs(S)+4m(a h)$。设 $B_(i j)=bold(1)_(i equiv j thin ("mod" 7))$，便有])
$ G=C C^top=C^2=16I+4B+J. quad quad "(3)" $
#let indices=range(21)
#let drawmatrix(kind)={
  let rows=if kind==0 {indices} else {range(7).map(r=> (r,r+7,r+14)).flatten()}
  let cells=()
  for i in rows {
    for j in rows {
      let col=if kind==0 {
        if (0,1,2,4,8,11,16).contains(calc.rem(i+j,21)){rgb("#17384D")} else {rgb("#E7EFEE")}
      } else if i==j {rgb("#17384D")} else if calc.rem(i - j,7)==0 {rgb("#23A08C")} else {rgb("#E7EFEE")}
      cells.push(rect(width:6.35pt,height:6.35pt,fill:col,stroke:none))
    }
  }
  grid(columns:(6.35pt,)*21,rows:(6.35pt,)*21,gutter:.35pt,..cells)
}
#align(center)[
  #grid(columns:(1fr,1fr),align:center,gutter:10pt,
    [#drawmatrix(0) #v(3pt)#text(size:9.1pt)[(a) $C$, #tr("in row order","按自然顺序排列")]],
    [#drawmatrix(1) #v(3pt)#text(size:9.1pt)[(b) $G$, #tr("grouped modulo 7","按模 7 同余类分组")]])
]
#cap(tr([Figure 1. For $a=1$, $b=0$, dark entries in (a) equal $-1$ and pale entries equal $1$. In (b) the diagonal is 21, teal entries are 5, and all other entries are 1. The seven blocks have size three.],
[图 1　取 $a=1$、$b=0$。左图深色为 $-1$，浅色为 $1$。右图对角元为 21，绿色为 5，其余为 1。把同余的行和列排在一起后，可以看出七个三阶块。]))
#sub(tr("Eigenvalues and determinant sign","特征值与行列式的符号"))
#tr([On the constants, $B$ and $J$ act by 3 and 21. On the six-dimensional space of vectors constant on each triple and of total sum zero, they act by 3 and 0. On the remaining 14 dimensions, each triple sums to zero, and both operators vanish. Hence],
[在常向量张成的空间上，$B$ 和 $J$ 的特征值分别为 3 和 21。对每组内为常数、总和为零的向量，两者的特征值为 3 和 0，这一空间是 6 维的。余下 14 维由每组内分量之和均为零的向量组成，$B$ 和 $J$ 在其上都为零。因此])
$ op("spec")(G) = {49^((1)), 28^((6)), 16^((14))}, quad abs(det C)=sqrt(49 dot 28^6 dot 16^14)=L. $
#tr([Here superscripts in parentheses are multiplicities. Each row of $C$ sums to 7. Its trace is 7 as $i mapsto 2 a i+b$ permutes the residues. After removing the eigenvalue 7, the eigenvalues are $plus.minus 2sqrt(7)$ and $plus.minus 4$ with total sum zero. Irrationality forces equal counts within each pair. There are $3+7=10$ negative eigenvalues, so $det H=epsilon L$.],
[括号内的上标为重数。$C$ 的各行之和为 7，又因 $i mapsto 2a i+b$ 置换了模 21 的剩余类，故其迹也为 7。去掉特征值 7 后，其余特征值为 $plus.minus 2sqrt(7)$ 和 $plus.minus 4$，总和为零。由 $sqrt(7)$ 的无理性，两对正负特征值各自重数相同。负特征值共 $3+7=10$ 个，故 $det H=epsilon L$。])
#sub(tr("No duplicate parameters","参数的唯一性"))
#tr([The ratio $w_21/w_0$ recovers $delta$. After removing $delta^j$, the first 21 terms sum to $7 epsilon$. No nonzero translation fixes $S$ by the values of $m$. If $S=t-S$, summing gives $7t equiv 0$ modulo 21, as $sum_(s in S) s=42$. Thus $3$ divides $t$, and $t in S$ forces $t=0$. But $-1 in.not S$. Hence no reflection fixes $S$ and the 168 words are distinct.],
[由 $w_21/w_0$ 可恢复 $delta$。消去 $delta^j$ 后前 21 项之和为 $7 epsilon$。由 $m$ 的取值，非零平移不能保持 $S$。若 $S=t-S$，因 $sum_(s in S) s=42$，两边求和得 $7t equiv 0$（模 21）。从而 $3$ 整除 $t$，又 $t in S$，只可能 $t=0$，但 $-1 in.not S$。故反射也不保持 $S$。式 (1) 的 168 个序列互不相同。])
#pagebreak()

#sec("3",tr("The cost of one zero","一个零造成的损失"))
#tr([Only the antidiagonals with indices 0 and 40 consist of a single entry. Put $t=2i$ with $i in {0,20}$ and change $w_t$ in (1) to zero. For the resulting matrix, the rank-one determinant identity gives],
[仅有下标 0 和 40 的副对角线各含一个元素。取 $i in {0,20}$，令 $t=2i$，将式 (1) 中的 $w_t$ 置零。记所得矩阵为 $H'$，由秩一扰动的行列式公式，])
$ H'=H-w_t e_i e_i^top, quad det H' = det H dot (1-w_t (H^(-1))_(i i)). quad quad "(4)" $
#tr([The three eigenspaces of (3), or direct multiplication, give],
[利用式 (3) 的三个特征子空间，或直接相乘验证，可得])
$ G^(-1)=1/16 I-1/112 B-1/1372 J, quad C^(-1)=C G^(-1). $
#tr([Set $x=a t+b$. Since $C J=7J$ and $H^(-1)=epsilon D C^(-1) D$, the term in (4) is],
[记 $x=a t+b$。因为 $C J=7J$、$H^(-1)=epsilon D C^(-1)D$，式 (4) 中决定损失的因子为])
$ w_t (H^(-1))_(i i)=f(x) (f(x)/16 - (f(x)+f(x+7)+f(x+14))/112 - 1/196). $
#tr([The residues of $S$ modulo 7 are $0,1,2,4,1,4,2$. Under (2) all three values of $f$ are 1, so the loss factor is $1/16-3/112-1/196=3/98$. Thus $det H'=epsilon T$. For each choice of $epsilon,delta,a,t$ there are nine choices of $b$, giving $2^4 dot 9=144$ matrices. The location of the zero determines $t$. The intact pair $(w_1,w_22)$ determines $delta$, after which the missing entry is recovered from its translate by 21. The count is therefore exact.],
[将 $S$ 的各元素模 7 化简，得到 $0,1,2,4,1,4,2$。若式 (2) 成立，上式中的三个函数值均为 1，故损失因子为 $1/16-3/112-1/196=3/98$，即 $det H'=epsilon T$。固定 $epsilon,delta,a,t$ 后，$b$ 有 9 种选择，共 $2^4 dot 9=144$ 个矩阵。零的位置确定了 $t$，未改动的 $w_1$ 与 $w_22$ 之比确定了 $delta$，再用与缺失项相距 21 的一项就能恢复原序列。因此计数没有重复。])
#thmfoot[
#tr([For example, choose $epsilon=delta=a=1$ and $b=0$. Here $40 equiv 5$ modulo 7, so setting the lower right entry to zero realizes $T$. The remaining question is to exclude all other words at or above $T$.],
[例如，取 $epsilon=delta=a=1$、$b=0$。由于 40 除以 7 余 5，将右下角置零便达到 $T$。接下来要排除所有绝对值不小于 $T$ 且不属于上述两类的序列。])]
#sec("4",tr("The exhaustive search tree","穷尽搜索的范围"))
#tr([Let $z$ count zero entries in the matrix, with multiplicity. Hadamard's inequality and the arithmetic–geometric mean inequality give [6]],
[记矩阵中零元素的总数为 $z$，按元素所在位置计数。由 Hadamard 不等式和算术几何平均不等式 [6]，有])
$ z=sum_(t, w_t=0) min(t+1,41-t), quad abs(det H)^2 <= product_(i=0)^20 norm(H_(i,dot))^2 <= ((441-z)/21)^21. $
#tr([Since $414^21 < 21^21 T^2$, a word reaching $T$ has $z<=26$. The central row uses positions $10,dots.c,30$, each costing at least 11 zeros if set to zero. It therefore contains at most two zeros. There are 27 allowable pairs of positions, counted by summing $bold(1)_(c_i+c_j<=26)$ over $10<=i<j<=30$ with $c_t=min(t+1,41-t)$. The number of admissible central rows is],
[因 $414^21 < 21^21 T^2$，达到 $T$ 必有 $z<=26$。中央行使用下标 $10,dots.c,30$，其中任一项取零都至少贡献 11 个零，故中央行至多有两个零。设 $c_t=min(t+1,41-t)$，在 $10<=i<j<=30$ 中恰有 27 对满足 $c_i+c_j<=26$。因此中央行共有])
$ 2^21 + 21 dot 2^20 + 27 dot 2^19 = 38 thin 273 thin 024. $
#tr([Each extension assigns the next symbol on one side of the known interval, completing exactly one row. The two sides alternate for 20 steps. The three possible new symbols give disjoint subtrees, each with $3^(21-k)$ completions at depth $k$ (the number of completed rows). This gives a unique path for every word left by the zero bound.],
[每步在已知区间的一端补一个数，恰好增加一行。左右交替扩展 20 步，每次有三个互斥选项。深度 $k$ 表示已有 $k$ 行完整确定，此时一个节点有 $3^(21-k)$ 种补全方式。所有通过零数界的序列都对应唯一一条路径。])
#pagebreak()

#sec("5",tr("An upper bound for every completion","对全部补全方式同时成立的上界"))
#tr([Order the completed rows as $r_1,dots.c,r_k$ and denote their Gram matrix by $G_k$. Let $s$ count known zeros in all incomplete rows, counted with their multiplicities. When a symbol at position $t$ is set to zero, add $c_t$ to this count. Subtract the number of zeros in each newly completed row. Write $U_k>=(det G_k)/21^k$.],
[按补全顺序记已确定的行向量为 $r_1,dots.c,r_k$，它们的 Gram 矩阵为 $G_k$。记尚未补全的各行中已经确定为零的元素总数为 $s$。当第 $t$ 项确定为零时，先将 $s$ 增加 $c_t$，再扣除新补全行中的零数。设 $U_k>=(det G_k)/21^k$。])
#thmfoot[
#label(tr("Lemma 2.  ","引理 2　"))
#tr([For every completion of the current interval,],[对当前区间的每一种补全方式，均有])
$ abs(det H)^2 <= 21^21 U_k (20/21)^s. quad quad "(5)" $]
#tr([_Proof._ Each additional row multiplies the squared volume by at most its squared norm. A row with $q$ known zeros has squared norm at most $21-q<=21(20/21)^q$ by Bernoulli's inequality. Multiply these bounds. If the completed rows are dependent the determinant is zero. #proofend],
[证明　加入一行时，体积平方的增大倍数至多为该行的范数平方。某行已有 $q$ 个零，范数平方就至多为 $21-q<=21(20/21)^q$，最后一步用了伯努利不等式。将各行的上界相乘即得结论。若已有行线性相关，则所有补全的行列式都为零。#proofend])

#tr([Both engines use integers $P_k$ and $K$ with $U_k=P_k/K$, starting at $P_0=K$. They reject a node only if more than 26 zeros are forced or],
[两套程序都用整数 $P_k$ 和 $K$ 表示 $U_k=P_k/K$，并取 $P_0=K$。除去零数超过 26 的情况，程序只在下式成立时排除整个分支])
$ P_k < theta_s, quad theta_s <= (K T^2) / 21^21 dot (21/20)^s. quad quad "(6)" $
#tr([Rounding the threshold down or the bound up preserves all equality cases.],[阈值向下取整、上界向上取整，均不可能误删等号情形。])
#sec("6",tr("Search A · Integer row operations","搜索 A　整数行变换"))
#tr([Start with row 10 and extend left first. The maps $w_j mapsto epsilon delta^j w_j$ and $w_j mapsto w_(40-j)$ preserve $abs(det H)$ by conjugation by a diagonal sign matrix, a global sign and simultaneous reversal of rows and columns. Normalize the first nonzero of each parity in the center to $+1$. Keep a center if it is lexicographically no larger than its normalized reverse, using $-1<0<1$. Ties retain every extension. This leaves 4,785,920 centers.],
[从第 10 行出发，先向左扩展。变换 $w_j mapsto epsilon delta^j w_j$ 以及 $w_j mapsto w_(40-j)$ 分别对应对角符号共轭与整体变号、同时反转行列，均保持行列式绝对值。把中央行中奇、偶两类下标的第一个非零项都规范成 $+1$。按 $-1<0<1$ 的字典序，只保留不大于自身反转后再规范化的中央行。相同时保留所有后续分支。这样留下 4,785,920 个中央行。])

#tr([Take $Q=256$, $K=2^32$. For row $k$, begin with $u=Q r_k$. For $j=1,dots.c,k-1$ successively replace $u$ by $u-c r_j$, choosing $c$ nearest to $⟨u,r_j⟩/21$. Then use],
[取 $Q=256$、$K=2^32$。对第 $k$ 个向量，令 $u=Q r_k$。依次对 $j=1,dots.c,k-1$ 作 $u ← u-c r_j$，其中 $c$ 是离 $⟨u,r_j⟩/21$ 最近的整数。随后取])
$ P_k=ceil((P_(k-1) norm(u)^2)/(21 Q^2)), quad theta_s=floor((K T^2)/(21^21)(21/20)^s). $
#tr([The distance from $r_k$ to the span of the earlier rows is at most $norm(u)/Q$ since $u/Q-r_k$ lies in that span. Hence $det G_k <= (det G_(k-1)) dot (norm(u)^2/Q^2)$. Also $21c^2-2c ⟨u,r_j⟩<=0$ since $c=0$ is an alternative, so the norm never increases. Hence $norm(u)^2<=21Q^2$, $abs(c)<=Q$ and $P_k<=K$. Each coordinate of $u$ has magnitude at most $256 sqrt(21)<1174$. The 16-bit vector operations, 32-bit dot products and 64-bit numerator are all in range. The code may test (6) immediately after assigning a zero, before processing the new row.],
[向量 $r_k$ 到先前各行张成空间的距离至多为 $norm(u)/Q$，因为 $u/Q-r_k$ 就在该空间中。故 $det G_k <= (det G_(k-1)) dot (norm(u)^2/Q^2)$。由于 $c=0$ 也是候选，有 $21c^2-2c ⟨u,r_j⟩<=0$，故范数不增。于是 $norm(u)^2<=21Q^2$、$abs(c)<=Q$、$P_k<=K$，每个分量的绝对值至多为 $256 sqrt(21)<1174$。向量分量、内积和取整前分子分别可用 16、32 和 64 位整数安全表示。程序还可在确定新零后、计入新行前立即用式 (6) 排除分支。])
#pagebreak()

#sec("7",tr("Search B · An integer Schur bound","搜索 B　用整数构造 Schur 补的上界"))
#tr([This second proof uses no symmetry reduction. It starts with all 38,273,024 central rows, completes row 11 before row 9, and continues in the order $10,11,9,12,8,dots.c,20,0$. It encodes the support and the positive positions of a row by two bit masks. A dot product is the size of the common support minus twice the number of opposite signs there.],
[第二套搜索不合并任何对称情形，依次考察 38,273,024 个中央行。这次先补第 11 行，再补第 9 行，完整顺序为 $10,11,9,12,8,dots.c,20,0$。用两组比特分别记录一行中非零项和正项的位置。两行的内积等于共同非零位置的个数减去其中异号位置个数的两倍。])
#sub(tr("A one-sided rounding rule","只向上放宽的取整规则"))
#tr([Fix a prefix of $k$ rows. Starting at $A=F G_k$ with $F=2^20$, split off its first pivot $d$. In place of the exact Schur complement use the following integer matrix, where $op("trunc")$ rounds each entry toward zero.],
[固定一个含 $k$ 行的前缀。取 $F=2^20$，从 $A=F G_k$ 开始。分离出第一个主元 $d$，将标准消元产生的 Schur 补换成以下整数矩阵。这里 $op("trunc")$ 对每个元素向零截断。])
$ A=mat(d,v^top;v,M), quad R=M-(v v^top)/d, quad R^+=M-op("trunc")((v v^top)/d)+20I. quad "(7)" $
#thmfoot[
#label(tr("Lemma 3.  ","引理 3　"))
#tr([For every nonempty trailing block, $R^+ - R$ is positive definite. If the successive pivots of (7) are $d_1,dots.c,d_k$, then],
[若余块非空，则 $R^+ - R$ 正定。设反复使用式 (7) 得到的主元为 $d_1,dots.c,d_k$，则])
$ det G_k <= F^(-k) product_(j=1)^k d_j. quad quad "(8)" $]
#tr([_Proof._ The error is symmetric. Its diagonal is at least 20 because the truncated diagonal quotients are nonnegative and rounded down. Each off-diagonal error has absolute value less than 1. There are at most 19 of these per row. Strict diagonal dominance gives the assertion. The first pivot is positive because the center has at most two zeros. Each exact Schur complement is positive semidefinite, so the inflated block is positive definite and each later pivot is positive.],
[证明　误差矩阵是对称的。对角线上被截断的商非负，截断后只会减小，所以误差矩阵对角元至少为 20。非对角元的绝对值均小于 1，每行至多有 19 个。由严格对角占优可知误差矩阵正定。中央行至多有两个零，故首个主元为正。每一步的精确 Schur 补均为半正定矩阵，因此放宽后的余块为正定矩阵，其余主元均为正。])

#tr([For positive semidefinite matrices, increasing in the Loewner order cannot decrease the determinant, by eigenvalue monotonicity. Thus $det A=d det R<=d det R^+$. Iteration proves (8), also for singular input. The first $j$ pivots depend only on the leading principal submatrix of size $j$, as the correction 20 is fixed. This justifies reusing them when a row is appended. #proofend],
[对半正定矩阵，按半正定序增大矩阵时，各个有序特征值均不减，故行列式也不减。于是 $det A=d det R<=d det R^+$。迭代即得式 (8)，初始矩阵奇异时同样成立。修正量恒为 20，所以前 $j$ 个主元只依赖前 $j$ 行与前 $j$ 列的交块。增加新行时可沿用已算出的主元。#proofend])
#sub(tr("Exact integer comparison and range","整数比较与数值范围"))
#tr([With $K=2^34$, the second program takes],[第二套程序令 $K=2^34$，并按下式计算])
$ P_k=ceil((P_(k-1) d_k)/(21F)), quad theta_0=floor((K T^2)/(21^21))=5 thin 001 thin 470 thin 848, quad theta_(s+1)=floor((21 theta_s)/20). $
#tr([Induction verifies (6). At each step a diagonal increases by at most 20. Positive semidefiniteness therefore bounds all entries in absolute value by $21F+400$. Products in (7) are smaller than $2^49$. Substituting $21F+20(k-1)$ for $d_k$ in the recurrence bounds $P_k$ by $17 thin 183 thin 146 thin 285<2K$ at every step. Even $2K(21F+400)+21F$ is below $2^63$. Neither search uses floating-point comparisons.],
[归纳可知阈值满足式 (6)。每步的对角元至多增加 20。由半正定性，所有元素的绝对值均不超过 $21F+400$，故式 (7) 中的乘积小于 $2^49$。将 $d_k$ 换成 $21F+20(k-1)$ 作 21 次整数递推，得到 $P_k<=17 thin 183 thin 146 thin 285<2K$。即使取 $2K(21F+400)+21F$ 也小于 $2^63$。两套程序均无需浮点比较。])
#pagebreak()

#sec("8",tr("Exhaustion and equality cases","搜索计数与等号情形的核验"))
#tr([Let $V_k$ count visited prefixes and $R_k$ those rejected at depth $k$ after computing the bound. Let $D_k$ count choices removed before that calculation. For B, $D_1=3^21-V_1$ and $D_k=3(V_(k-1)-R_(k-1))-V_k$ for $k>=2$. Table 1 gives the two complete runs.],
[记 $V_k$ 为实际进入第 $k$ 层的前缀数，$R_k$ 为该层算出上界后被排除的前缀数，$D_k$ 为进入该层前已被排除的选项数。对搜索 B 有 $D_1=3^21-V_1$，而 $k>=2$ 时有 $D_k=3(V_(k-1)-R_(k-1))-V_k$。表 1 给出两套搜索的逐层结果。])
#let data=csv("coverage.tsv",delimiter:"\t").slice(1)
#let rows=()
#for r in data {
  for i in (0,1,2,4,5,6) {
    rows.push(smallnum(int(r.at(i))))
  }
}
#align(center)[
#set text(size:tr(10pt,10pt),font:"Libertinus Serif",number-type:"lining",number-width:"tabular")
#set math.equation(numbering:none)
#table(columns:(.45fr,1fr,1fr,1.25fr,1.25fr,1.32fr),align:right+horizon,
  stroke:none,inset:(x:5pt,y:3.85pt),
  fill:(x,y)=>if y==0 {tint} else if calc.rem(y,2)==0 {rgb("#F2F5F6")},
  table.hline(stroke:.65pt+accent),
  table.header([$k$],[A · $V_k$],[A · $R_k$],[B · $V_k$],[B · $R_k$],[B · $D_k$]),
  ..rows,table.hline(stroke:.65pt+accent))
]
#cap(tr([Table 1. A visits 1,491,755,460 prefixes after normalization. B visits 13,043,356,076 without normalization. A prefix and a matrix are different counting units.],
[表 1　搜索 A 在对称规范化后共访问 1,491,755,460 个前缀，搜索 B 不作规范化，共访问 13,043,356,076 个前缀。前缀数与完整矩阵数分别统计。]))
#tr([In B each rejected prefix covers disjoint completions. The excluded words total],
[搜索 B 的分支两两不交。按每个被排除的前缀可补全的方式数加权，得到])
$ sum_(k=1)^21 (D_k+R_k)3^(21-k)=36 thin 472 thin 996 thin 377 thin 170 thin 786 thin 091=3^41-312. $
#tr([All 312 surviving words in B pass the exact determinant test. From the 109 terminal candidates in A, 39 pass the same test, and expansion by the eight symmetries gives the identical set. The check compares each word with the families (1) and (2), not just their sizes.],
[搜索 B 余下的 312 个序列全部通过精确行列式检验。搜索 A 有 109 个末端候选，其中 39 个通过检验，经八种对称变换展开后得到同一个集合。复核程序还逐项比较了该集合与式 (1)、(2) 生成的序列。])
#tr([The signed counts for $+L,-L,+T,-T$ are $84,84,72,72$. Thus the two constructed families exhaust $abs(det H)>=T$. Both levels occur and there is no value strictly between them. This proves Theorem 1. #proofend],
[带符号取值 $+L,-L,+T,-T$ 的个数分别是 $84,84,72,72$。至此，所有 $abs(det H)>=T$ 的矩阵均已归入两个构造族。两个取值都能达到，它们之间也不存在其他取值。定理 1 得证。#proofend])
#pagebreak()

#sec("9",tr("Reproducibility and scope","复核说明与结论范围"))
#tr([The C++ programs and Python checker are part of the proof. Search B suffices to establish the bound and classification without using the symmetry reductions of A. The two searches share the zero count and (5).],
[两份搜索程序及 Python 复核程序构成证明的计算部分。搜索 A 使用变号与反转对称性，搜索 B 可在不依赖这些对称性的情况下单独验证上界和分类。两者都使用零数界和式 (5)。])
#sub(tr("Checking the computation","如何复核"))
#tr([Each line of the terminal lists in #raw("sweep.log") and #raw("gram.log") is a word, using the characters #raw("-"), #raw("0") and #raw("+"). For the terminal candidates the checker computes signed determinants by fraction-free elimination [7]. For every one of the 312 final words it also recovers the determinant from the traces of powers. With $p_j=op("tr")(H^j)$ and $c_0=1$, Newton's identities give],
[文件 #raw("sweep.log") 和 #raw("gram.log") 的末端列表每行给出一个序列，字符 #raw("-")、#raw("0")、#raw("+") 分别表示负一、零、正一。复核程序先用无分数消元 [7] 求出末端候选的带符号行列式，再对最终的 312 个序列利用矩阵幂的迹逐一复算。记 $p_j=op("tr")(H^j)$、$c_0=1$，牛顿恒等式给出])
$ k c_k = -sum_(j=1)^k c_(k-j) p_j, quad det H = -c_21. $
#tr([Run #raw("python verify.py") for a check of saved outputs only. For the entire proof run #raw("python reproduce.py") in the extracted directory with Python 3.10 or later and a C++17 compiler. This rebuilds both executables and compares every line of each fresh log. The tables #raw("coverage.tsv") and #raw("extrema.tsv") record all depths and all attaining words.],
[运行 #raw("python verify.py") 可核对已有日志。完整复算需 Python 3.10 或更高版本及 C++17 编译器，在解压目录运行 #raw("python reproduce.py") 即可重新编译两套程序、执行全搜索，并逐行比对新旧输出。文件 #raw("coverage.tsv") 与 #raw("extrema.tsv") 分别记录逐层计数和全部取等序列。])
#tr([The recorded runs used 64-bit MSVC 19.52 and Python 3.15. The scalar and AVX2 versions of A gave identical logs. The argument is computer-assisted. The draft has not been independently peer reviewed or formally verified. No priority claim is made. AI was used for the derivation, software, and writing.],
[原始运行采用 64 位 MSVC 19.52 和 Python 3.15。搜索 A 的标量版与 AVX2 版日志一致。本文为计算机辅助证明研究稿，推导、程序和撰写均使用了人工智能辅助。尚未经过独立同行评审或证明助手的形式化验证，不主张优先权。])
#sub(tr("References and computational records","参考文献与计算记录"))
#let bib(i,t)=block(above:9pt,below:9pt)[
  #set text(size:tr(11pt,10.8pt))
  #set par(leading:.55em,justify:false)
  #grid(columns:(20pt,1fr),[#text(fill:accent)[#i.]],t)]
#bib(1,[OEIS Foundation. #link("https://oeis.org/A034918")[A034918], #link("https://oeis.org/A034917")[A034917] and #link("https://oeis.org/A215724")[A215724]. Ternary Hankel and sign Toeplitz determinant sequences. Accessed 29 Dec 2026.])
#bib(2,[OEIS Foundation. #link("https://oeis.org/A215723/list")[A215723, entry 21]. See also R. P. Brent and A. B. Yedidia. #link("https://cs.uwaterloo.ca/journals/JIS/VOL21/Brent/brent11.html")[Computation of maximal determinants of binary circulant matrices]. _J. Integer Seq._ 21 (2018), 18.5.6.])
#bib(3,[vidvudsc. #link("https://github.com/vidvudsc/maths/tree/d926bf74837971cf08f22f31aa5d1f9f2d443f5a/hankel-determinant-extrema")[Exact ternary Hankel determinants at orders 13 through 19] and #link("https://github.com/vidvudsc/maths/tree/d926bf74837971cf08f22f31aa5d1f9f2d443f5a/shallit-hankel-maximizers")[Shallit’s conjecture fails at order 20]. GitHub, revision #raw("d926bf7"), 30 Nov 2026.])
#bib(4,[Dirac-sea1. #link("https://github.com/Dirac-sea1/math-solutions/blob/9b06ba923d554d22c57013d9027c1dcbf3e24d42/RESULTS.md")[Ternary Hankel determinants at order 20]. GitHub, #raw("math-solutions"), revision #raw("9b06ba9"), accessed 29 Dec 2026.])
#bib(5,[R. Bianchetti and P. Danesh. #link("https://doi.org/10.59973/ipil.433")[Maximum determinants of binary Hankel matrices]. _IPI Letters_ 4(3) (2026), O25–O32.])
#bib(6,[P. Browne, R. Egan, F. Hegarty and P. Ó Catháin. #link("https://arxiv.org/abs/2104.06756")[A survey of the Hadamard maximal determinant problem]. arXiv:2104.06756 (2021), §1.])
#bib(7,[E. H. Bareiss. #link("https://doi.org/10.2307/2004533")[Sylvester’s identity and multistep integer-preserving Gaussian elimination]. _Math. Comp._ 22 (1968), 565–578.])
