# 摸鱼报表机 V4.3 — Slacker Report Machine

> 一个运行在 WorkBuddy 平台上的**多 Agent 财会税务协作系统**：1 个调度 Agent + 3 个领域专家（记账 / 报税 / 报表）并行处理，知识域隔离加载，跨域结构化勾稽校验。

![Version](https://img.shields.io/badge/version-4.3.0-blue)
![ExpertType](https://img.shields.io/badge/expert%20type-team-orange)
![Agents](https://img.shields.io/badge/agents-1%20dispatch%20%2B%203%20specialists-green)
![License](https://img.shields.io/badge/license-MIT-yellow)

---

## 目录

- [这是什么](#这是什么)
- [V4.3 架构](#v43-架构)
- [功能板块](#功能板块)
- [三位专家](#三位专家)
- [目录结构](#目录结构)
- [安装与部署](#安装与部署)
- [使用方法](#使用方法)
- [回归测试](#回归测试)
- [V4.3 vs V4.2](#v43-vs-v42)
- [知识库说明](#知识库说明)
- [技术亮点](#技术亮点)
- [免责声明](#免责声明)
- [License](#license)

---

## 这是什么

摸鱼报表机是一个面向**财会税务场景**的多 Agent 专家包，可以在一个对话里完成从记账凭证生成、增值税/企业所得税申报、合同审查到财报分析诊断的完整闭环。

V4.3 核心升级：从单体 Agent 进化为 **1 Dispatch + 3 Specialist** 的多 Agent 协作架构，每个专家只加载自己领域的知识文件，避免上下文污染，并通过 `##DATA::` 结构化标记实现跨域勾稽校验。

> ⚠️ 本项目是 **WorkBuddy（CodeBuddy）平台专家包**，不是独立可运行的程序。它通过平台的市场机制安装，作为 Agent 团队在对话中提供服务。代码部分仅包含部署初始化脚本与回归测试。

---

## V4.3 架构

```
用户请求 → Dispatch Agent（调度者）
                │
        ┌───────┼───────┐
        ▼       ▼       ▼
   Accounting   Tax   Reporting
   Specialist Specialist Specialist
   (记账+月结)  (报税)   (合同+财报)
        │       │       │
        └───┬───┴───┬───┘
            ▼       ▼
        Merge & Cross-Verify（合并 + 跨域勾稽）
```

工作流程：

1. **门禁分流**（GATEWAY）：用户输入/文件名命中财务关键字（发票、销项、凭证、报税…）→ 强制进入 Dispatch，禁止直接调用 Python 工具
2. **拆解派发**：Dispatch 按能力域匹配，将任务拆成子任务并行派发给三位专家
3. **域隔离执行**：每位专家只注入本域知识文件（10 / 8 / 6 个），各算各的，互不污染
4. **结构化输出**：每位专家输出带 `##DATA::字段=数值` 标记的结果
5. **合并勾稽**：Dispatch 汇总后做跨域一致性校验（如 收入×13% ≈ 销项税额、采购×13% ≈ 进项税额、利润+调整 ≈ 应纳税所得额、合同额×0.1% ≈ 印花税），不一致时标注 conflict 交用户决策

---

## 功能板块

| 板块 | 说明 | 负责人 |
|------|------|--------|
| A. 自动记账 | 业务描述/原始单据 → 借贷记账凭证（Excel 输出，借贷平衡校验） | Accounting |
| B. 报税 | 增值税申报（含发票进销项检查）、企业所得税汇算清缴、其他税种、社保费 | Tax |
| C. 合同审查 | 合同条款风险识别（三级风险）、印花税计算、税务分析 | Reporting |
| D. 财报分析 | 偿债/盈利/营运/发展/现金流指标计算、行业对标、异常诊断 | Reporting |
| E. 月结年结 | 月末/年末结账：计提、结转、26 项检查清单 | Accounting |

---

## 三位专家

| Agent | 文件 | 覆盖板块 | 知识域 | 注入文件数 |
|-------|------|---------|--------|:---:|
| **Dispatch**（Jokebear） | `agents/slacker-report-machine-v4-3.md` | 任务匹配 → 拆分 → 派发 → 合并校验 | — | — |
| **Accounting**（吉伊） | `agents/v43-accounting-specialist.md` | A. 自动记账 + E. 月结年结 | 会计准则 + 月结流程 | 10 |
| **Tax**（乌萨奇） | `agents/v43-tax-specialist.md` | B. 报税 + 发票检查 | 税法（7 类税种） | 8 |
| **Reporting**（小八） | `agents/v43-reporting-specialist.md` | C. 合同审查 + D. 财报分析 | 合同审查 + 财报分析 | 6 |

---

## 目录结构

```
slacker-report-machine-v4-3/
├── .codebuddy-plugin/
│   └── plugin.json          # 专家包元数据（名称/版本/Agent清单/团队配置/分类/标签）
├── agents/                  # 4 个 Agent 的提示词文件（核心资产）
│   ├── slacker-report-machine-v4-3.md   # Dispatch 调度 Agent
│   ├── v43-accounting-specialist.md     # 记账月结专家
│   ├── v43-tax-specialist.md            # 报税专家
│   └── v43-reporting-specialist.md      # 报表分析专家
├── assets/
│   ├── knowledge/           # 知识库（24 个 markdown，按域分目录）
│   │   ├── 会计准则/ 税法/ 合同审查/ 财报分析/ 月结流程/ 工作规范/
│   │   └── index.md         # 知识库总索引 + 快速路由表
│   └── templates/           # 输出模板（增值税申报 HTML、合同审查 HTML、申报表 xlsx）
├── avatars/                 # 专家头像
├── scripts/
│   ├── setup.py             # 部署初始化：释放知识库/模板到项目 .workbuddy/
│   └── regression_tests.py  # 11 项回归测试（无需第三方依赖，openpyxl 可选）
├── settings.json            # 运行时设置（agent / version / knowledgeVersion）
├── .version                 # 版本号
└── README.md
```

---

## 安装与部署

本项目是 WorkBuddy 专家包，安装方式二选一：

**方式一：市场安装（推荐）**
1. 将本项目放到 WorkBuddy 插件市场目录（如 `plugins/marketplaces/<你的市场>/plugins/slacker-report-machine-v4-3/`）
2. 在 WorkBuddy 的市场中刷新并激活「摸鱼报表机 V4.3」
3. 激活时自动执行 `scripts/setup.py`，把知识库和模板释放到项目 `.workbuddy/` 目录

**方式二：手动验证部署脚本**

```bash
# 在任意项目目录运行（默认当前目录）
python scripts/setup.py [项目根目录]

# 部署后项目目录下会出现：
#   .workbuddy/knowledge/   # 24 个知识文件
#   .workbuddy/templates/   # 3 个模板文件
```

> 部署脚本仅复制缺失文件（skip 已存在），可重复执行，幂等安全。

---

## 使用方法

激活后在对话中直接描述你的任务，例如：

- 「记录这 10 张发票，并为三家公司申报增值税」
- 「审查这份合同并计算印花税」
- 「生成这个月的财报分析」
- 「做月末结账」

Dispatch Agent 会自动完成：任务识别 → 拆解 → 并行派发 → 合并勾稽 → 输出报告（Excel / HTML）。

---

## 回归测试

```bash
# 基础测试（11 项，无需第三方依赖）
python scripts/regression_tests.py

# 详细输出（失败时打印堆栈）
python scripts/regression_tests.py --verbose
```

覆盖内容：

**V4.2 遗留（血泪教训回归）**
1. 发票进销项主体确认（购货方/销货方方向判断）
2. 进项税额全部专票直接求和，不区分状态/正负
3. 价税合计验算（容差 ±0.02）
4. 税率合理性（落在标准税率上）
5. 全量扫描不遗漏（含附加税费行 39–41）
6. 附加税费行存在性

**V4.3 新增（多 Agent 架构验证）**
7. 跨域勾稽容差（收入×13% vs 销项税额）
8. 知识域隔离（三位专家知识文件无交叉污染）
9. `##DATA::` 标记提取解析
10. 知识注入文件完整性（清单文件均实际存在）
11. `##DATA::` 标记格式一致性（8 个字段全局唯一、纯中文）

> 测试 1/5/6 对应真实开发中踩过的坑（进销项反转、分批扫描漏行），已固化为不可跳过的回归项。

---

## V4.3 vs V4.2

| 项目 | V4.2（单体） | V4.3（多 Agent） |
|------|------------|----------------|
| 架构 | 单 Agent 串行 | Dispatch + 3 Specialist 并行 |
| 知识加载 | 全量（24 文件全部进上下文） | 按域（每 Specialist 6-10 文件） |
| 上下文利用率 | ~30%（大量无关知识） | ~90%（精准匹配） |
| 维护性 | 改一处影响全局 | 域隔离，互不干扰 |
| 跨域校验 | Prompt 约定 | 结构化勾稽（`##DATA::` 标记 + 容差校验） |

---

## 知识库说明

知识库当前版本标识为 `simulation`（仿真实习版），规则来自仿真实习业务手册，含增值税申报周期、企业所得税率、出口退税率等与真实税法的差异清单（详见 `assets/knowledge/index.md`）。

如需切换到真实税法规则（`real` 模式），按 `index.md` 中的「版本差异清单」替换对应规则文件即可——本设计刻意将规则与 Agent 逻辑解耦，方便切换。

---

## 技术亮点

- **多 Agent 并行 + 知识域隔离**：三位专家各加载 6-10 个知识文件，上下文利用率从 30% 提升到 90%
- **结构化跨域勾稽**：`##DATA::` 标记让不同专家的数值可机器校验，收入↔销项、采购↔进项、利润↔所得额、合同↔印花税 四组勾稽关系自动核对
- **门禁式任务分流**：财务关键字命中即强制走 Dispatch，杜绝直接调 Python 处理财务数据的风险
- **血泪教训固化**：开发中踩过的坑（进销项反转、分批扫描漏行）全部固化为回归测试，不可跳过
- **规则与逻辑解耦**：知识库带版本标识（simulation/real），切换规则集不需要改 Agent

---

## 免责声明

本项目为**比赛/学习用途**的演示项目。涉及的财税计算规则来自仿真实习场景，**不构成任何真实的会计、税务或法律建议**。真实业务请以现行法律法规、税务机关口径及专业意见为准。

---

## License

[MIT](LICENSE)
