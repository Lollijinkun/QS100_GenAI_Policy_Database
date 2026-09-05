# QS100_GenAI_Policy_Database

QS2027 世界前 100 高校生成式人工智能（GenAI）学术诚信治理政策语料库与编码数据集。

本项目系统收集 QS2027 排名前 100 高校发布的生成式 AI 使用政策文本，基于**"规则显性化(A)—认知协同(B)—能力内化(C)"三维框架**进行双人独立编码，并对政策治理结构进行量化比较分析（描述统计、相关分析、PCA 稳健性检验与 K-means 政策模式聚类）。

## 仓库结构

```
├── policy_texts/          # QS2027 前 100 高校 GenAI 政策全文（txt，文件名含 QS 排名）
├── data/                  # 建模与分析用数据集
│   ├── dataset.json               # 主数据集（政策元数据 + 双人编码得分）
│   ├── dataset_final.json         # 合并 Coder-A/Coder-B 后的最终数据集
│   ├── dataset_coderA.json        # Coder-A（AI 辅助初码）数据集
│   ├── policy_fulltext.json       # 政策全文结构化存储
│   └── stats*.json                # 描述统计 / 编码统计 / 最终统计结果
├── scoring/               # 评分与信度材料
│   ├── coding_manual/             # 编码手册、盲编码评分表、双人编码工具包（xlsx）
│   ├── coderA_ai/                 # Coder-A：编码分块、分批评分、总分（AI 辅助初码）
│   ├── coderB_ai/                 # Coder-B：盲评材料与评分（含 30 所复编码文本包）
│   └── reliability/               # 信度检验：Kappa 计算、样本抽取、一致性结果
├── scripts/               # 数据处理与可视化脚本（Python）
├── figures/               # 论文与报告所用全部图表（PNG）
└── docs/                  # 补充分析说明（PCA/聚类稳健性检验笔记）
```

## 编码框架

三维 12 子维度，每子维度按 0—2（5 级）评分：

| 维度 | 子维度 |
|------|--------|
| **A 规则显性化** | A1 使用边界 · A2 披露要求 · A3 违规处罚 · A4 学科差异 |
| **B 认知协同** | B1 政策透明度 · B2 共识引导 · B3 争议处理 · B4 对话渠道 |
| **C 能力内化** | C1 教师素养 · C2 学生素养 · C3 支持体系 · C4 评估改革 |

详见 [`scoring/coding_manual/`](scoring/coding_manual/) 下的编码手册与评分标准。

## 分析流程

1. **语料采集**：`scripts/extract_full_texts.py` 抽取政策全文 → `policy_texts/`
2. **数据构建**：`scripts/build_dataset.py` / `build_sample.py` / `make_dataset.py` 构建数据集
3. **双人独立编码**：
   - Coder-A（AI 辅助初码）：`scripts/coding_script.py`，分 6 批评分（`scoring/coderA_ai/`）
   - Coder-B（盲评）：30 所高校复编码（`scoring/coderB_ai/coderB_package/`）
   - 信度检验：`scripts/compute_kappa_coderB.py` → 线性加权 Kappa = 0.592（moderate），±0.5 分内一致率 96.7%
4. **统计分析**：`scripts/compute_stats.py` / `make_stats_coderA.py` / `analysis_rq.py`
5. **可视化**：`scripts/gen_figures.py` / `gen_figure_combined.py` / `analysis_rq.py` 等 → `figures/`

## 主要发现（摘要）

- **总体格局**：百强高校政策呈现"规则先行"特征，A 维度（规则显性化）得分最高，C 维度（能力内化）相对最弱。
- **稳健性检验**：Bartlett χ²(66)=685.4（p<.001），KMO=0.853；PC1 解释 48.8% 方差且 12 个子维度同向高载荷，构成单一"治理成熟度"公因子。
- **政策模式聚类**：K-means（k=2，轮廓系数 0.49）将高校自然二分为"高成熟度簇"（n=88）与"低完备度簇"（n=14）；后者以日韩高校为主，但包含 2 所零分法式院校，提示部分低分源于文本可得性偏差，不能完全解读为治理实践滞后。

详见 [`docs/robustness_analysis_notes.md`](docs/robustness_analysis_notes.md)。

## 环境依赖

- Python 3.10+
- matplotlib、numpy（PCA 与 K-means 均为纯 numpy 原生实现，无 sklearn 依赖）

## 引用

如使用本语料库或编码数据，请引用：

> 李锦昆, 樊保明, 张峰, 袁海东青. 生成式人工智能融入高校教务管理的学风治理机制研究：基于 QS 百强高校政策文本的量化比较.

本项目受 2025 年武汉工程大学本科教学研究项目（编号：X2025071）资助。

## 许可证

[CC0 1.0 Universal](LICENSE) —— 数据与文本可自由使用、修改与分发。
