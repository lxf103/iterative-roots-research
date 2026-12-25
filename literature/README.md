# 外部文献来源与分发边界

本研究仓库只分发**本项目自己撰写的报告、代码与核验输出**。第三方论文 PDF、全文抽取文本和页面渲染图未提交到 Git 仓库；报告中的 `literature/...` 本地链接指向私有工作档案。

## 已直接核读全文

### 1. Kozyra 2018

- Paweł Marcin Kozyra, *On Half Iterates of Functions Defined on Finite Sets*.
- *Computational Methods in Science and Technology* **24**(3), 187–209 (2018).
- DOI: <https://doi.org/10.12921/cmst.2018.0000027>
- 期刊页：<https://cmst.eu/articles/on-half-iterates-of-functions-defined-on-finite-sets>
- 本地核读报告：`../迭代根问题_有限映射文献核读02_Kozyra2018.md`
- 本轮取得 23 页期刊 PDF；版权/再分发许可未核实，因此原件与全文提取不入库。

### 2. Kozyra 2021

- Paweł Marcin Kozyra, *The Structure Of Functional Graphs For Functions From A Finite Domain To Itself For Which A Half Iterate Exists*.
- *Theory and Applications of Graphs* **8**(1), Article 8 (2021), 正文 32 页.
- DOI: <https://doi.org/10.20429/tag.2021.080108>
- 期刊页：<https://digitalcommons.georgiasouthern.edu/tag/vol8/iss1/8/>
- 本地核读报告：`../迭代根问题_有限映射文献核读03_Kozyra2021.md`
- 本地全文由 Semantic Scholar 公开 PDF 缓存取得；仓库不分发 PDF、提取文本或页面图像。

### 3. Tang–Li 2021

- Xiao Tang, Lin Li, *A sufficient condition for existence of iterative roots of PM functions without the characteristic endpoints condition*.
- arXiv:2109.12747v1 [math.CA], 27 Sep 2021, 19 pages.
- DOI: <https://doi.org/10.48550/arXiv.2109.12747>
- arXiv: <https://arxiv.org/abs/2109.12747>
- 本地核读报告：`../迭代根问题_连续与分段单调文献核读01_TangLi2021.md`
- 按 v1 预印本记录；正式期刊版本未核实。

## 仅核到元数据、摘要或二手转述

| 文献 | 可核实信息 | 本项目证据状态 |
|---|---|---|
| W. Zhang, *PM functions, their characteristic intervals and iterative roots* | Ann. Polon. Math. 65 (1997), 119–128；DOI `10.4064/ap-65-2-119-128` | 下载返回 403；Theorem A 仅据 Tang–Li 转述 |
| Lin Li, Weinian Zhang, *The question on characteristic endpoints for iterative roots of PM functions* | J. Math. Anal. Appl. 458 (2018), 265–280；DOI `10.1016/j.jmaa.2017.09.009` | 元数据/摘要；未取得正文 |
| Lin Li, J. Chen, *Iterative roots of piecewise monotonic functions with finite nonmonotonicity height* | J. Math. Anal. Appl. DOI `10.1016/j.jmaa.2013.09.051` | 下载返回 403；未取得正文 |

## 引用原则

- 外部论文的定义、定理和算法，其优先权与著作权属于原作者。
- 本项目报告中的“已核读”仅表示直接取得了当时可访问的全文并核对有关陈述；不表示原作者认可本项目。
- 计算脚本为独立实现，没有复制外部论文的 Maple 代码。
- 预印本或存在排版疑问的公式已在对应报告中注明，使用前应核对正式版本。
