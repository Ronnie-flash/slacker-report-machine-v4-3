# 模板文件说明

本目录包含摸鱼报表机专家包的输出模板文件，部署时自动释放到项目级 `.workbuddy/templates/` 目录。

## 文件清单

| 文件 | 用途 | 对应规则 |
|------|------|----------|
| `vat_report_template_v2.html` | 纳税申报HTML报告模板（蓝白商务风） | 规则1 |
| `vat_return_template.xlsx` | 增值税纳税申报表Excel模板 | 规则2（条件触发） |
| `contract_review_template_v2.html` | 合同审查HTML报告模板（蓝白商务风） | 规则3 |

## 部署行为

专家包激活时，如果项目级 `.workbuddy/templates/` 目录不存在模板文件，自动从本目录复制：
- `.workbuddy/templates/vat_report_template_v2.html`
- `.workbuddy/templates/vat_return_template.xlsx`
- `.workbuddy/templates/contract_review_template_v2.html`

## 输出格式规则

- **规则0**：自动记账 → 固定输出Excel（.xlsx）
- **规则1**：纳税申报HTML → 必须用蓝白模板，KPI卡片2+2+1布局
- **规则2**：纳税申报 → 仅当用户在对话中上传Excel模板时才同时输出Excel，未上传则只输出HTML
- **规则3**：合同审查 → 必须输出HTML（不再用Markdown）
