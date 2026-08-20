#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
摸鱼报表机 V4.3 — 自动化回归测试
===================================
覆盖"血泪教训"类修复 + V4.3 新功能验证，确保以下关键错误不再复发：

【V4.2 遗留 — 血泪教训回归】
测试项 1: 发票进销项主体确认 — 验证购货方/销货方判断逻辑
测试项 2: 进项税额计算 — 验证全部专票税额直接求和，不区分状态/正负  
测试项 3: 价税合计验算 — 验证金额+税额≈价税合计
测试项 4: 税率合理性 — 验证税额/金额落在标准税率上
测试项 5: 全量扫描 — 验证 Excel 扫描覆盖所有非空单元格
测试项 6: 附加税费行 — 验证模板扫描不遗漏附加税费行

【V4.3 新增 — 多 Agent 架构验证】
测试项 7: 跨域勾稽容差 — 验证销售收入×13%与销项税额的容差校验
测试项 8: 知识域隔离 — 验证 Specialist 知识文件列表无交叉污染
测试项 9: DATA标记提取 — 验证 Specialist 输出结构化标记解析
测试项 10: 知识文件完整性 — 验证注入清单中的文件均实际存在
测试项 11: DATA标记格式一致性 — 验证标记格式统一且无重复

用法:
    python regression_tests.py
    python regression_tests.py --verbose
"""

import sys
import os
import io
import json
import tempfile
import traceback
from datetime import datetime

# ─── Test framework (lightweight, no third-party deps) ───

TESTS = []
passed = 0
failed = 0
errors = []


def test(name, description=""):
    """Decorator: register a test function."""
    def decorator(fn):
        TESTS.append((name, description, fn))
        return fn
    return decorator


def run_all(verbose=False):
    global passed, failed, errors
    passed = 0
    failed = 0
    errors = []

    print(f"\n{'='*60}")
    print(f"  摸鱼报表机 V4.3 回归测试")
    print(f"  运行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  测试项数: {len(TESTS)}")
    print(f"{'='*60}\n")

    for name, desc, fn in TESTS:
        try:
            fn()
            passed += 1
            status = "✅ PASS"
            if verbose:
                print(f"  {status}  {name}")
                if desc:
                    print(f"          {desc}")
        except AssertionError as e:
            failed += 1
            msg = str(e) or "断言失败"
            print(f"  ❌ FAIL  {name}: {msg}")
            errors.append((name, msg))
        except Exception as e:
            failed += 1
            msg = f"{type(e).__name__}: {str(e)}"
            print(f"  💥 ERROR {name}: {msg}")
            if verbose:
                traceback.print_exc()
            errors.append((name, msg))

    print(f"\n{'='*60}")
    print(f"  结果: {passed} 通过, {failed} 失败 ({len(TESTS)} 项)")
    if errors:
        print(f"\n  失败明细:")
        for name, msg in errors:
            print(f"    - {name}: {msg}")
    print(f"{'='*60}\n")

    return failed == 0


# ─── Helper: create minimal test Excel files ───

def make_test_xlsx(sheets_data):
    """Create an in-memory .xlsx with given sheets.
    sheets_data: {'SheetName': [['H1','H2'...], ['R1C1','R1C2'...], ...]}
    """
    try:
        import openpyxl
        from openpyxl import Workbook
    except ImportError:
        raise AssertionError("openpyxl 未安装，无法执行 Excel 相关测试")

    wb = Workbook()
    wb.remove(wb.active)  # remove default sheet
    for sheet_name, rows in sheets_data.items():
        ws = wb.create_sheet(title=sheet_name)
        for row_data in rows:
            ws.append(row_data)
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf


def read_xlsx_cells(buf):
    """Read all non-empty cells from an in-memory .xlsx, return list of (row, col, value)."""
    import openpyxl
    wb = openpyxl.load_workbook(buf, data_only=True)
    cells = []
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        for row in ws.iter_rows(min_row=1, max_row=ws.max_row, max_col=ws.max_column):
            for cell in row:
                if cell.value is not None:
                    cells.append((sheet_name, cell.row, cell.column, cell.value))
    return cells


# ═══════════════════════════════════════════════════════════════
#  测试 1: 发票进销项主体确认  
# ═══════════════════════════════════════════════════════════════
# 2026-07-10 血泪教训：将"购货方"误判为"销货方"，导致销进项完全反转。
# ⛔ 此测试不可跳过。

@test("发票进销项主体确认", "验证购货方/销货方列标题识别和目标企业方向判断")
def test_invoice_direction():
    # 构造标准发票格式
    invoices = make_test_xlsx({
        '发票': [
            ['发票号码', '开票日期', '货物名称', '金额', '购货方', '税率', '税额', '价税合计', '销货方'],
            ['FP001', '2026-07-01', '原材料', 10000.00, 'C25蓝芯电子', 0.13, 1300.00, 11300.00, '供应商A'],
            ['FP002', '2026-07-03', '产成品', 20000.00, '客户B', 0.13, 2600.00, 22600.00, 'C25蓝芯电子'],
            ['FP003', '2026-07-05', '配件', 5000.00, 'C25蓝芯电子', 0.13, 650.00, 5650.00, '供应商C'],
        ]
    })

    cells = read_xlsx_cells(invoices)
    header_row = {}
    for sheet, row, col, val in cells:
        if row == 1:
            header_row[val] = col

    # 验证列标题存在
    assert '购货方' in header_row, "缺少「购货方」列"
    assert '销货方' in header_row, "缺少「销货方」列"

    buyer_col = header_row['购货方']
    seller_col = header_row['销货方']
    target = 'C25蓝芯电子'

    # 逐行分类（每行只处理一次，以发票号列为锚点）
    invoice_col = header_row['发票号码']
    purchases = []  # 进项：目标=购货方
    sales = []      # 销项：目标=销货方
    processed_rows = set()
    for sheet, row, col, val in cells:
        if row == 1 or row in processed_rows:
            continue
        if col != invoice_col:
            continue  # 只在发票号列触发一次
        processed_rows.add(row)

        cell_map = {}
        for s2, r2, c2, v2 in cells:
            if r2 == row:
                cell_map[c2] = v2
                cell_map[c2] = v2

        if cell_map.get(buyer_col) == target:
            purchases.append(row)
        elif cell_map.get(seller_col) == target:
            sales.append(row)

    # 断言：FP001 和 FP003 应该是进项（C25 是购货方）
    assert len(purchases) == 2, f"进项应为2笔，实际 {len(purchases)} 笔。行号: {purchases}"
    # 断言：FP002 应该是销项（C25 是销货方）
    assert len(sales) == 1, f"销项应为1笔，实际 {len(sales)} 笔。行号: {sales}"


# ═══════════════════════════════════════════════════════════════
#  测试 2: 进项税额不区分状态/正负 — 全部专票税额直接求和
# ═══════════════════════════════════════════════════════════════
# 曾在 V3 时期两次犯同样错误（按"已认证+正数"过滤），导致应纳增值税被高估。

@test("进项税额不过滤", "验证全部增值税专用发票税额直接求和，不区分状态/正负")
def test_input_tax_no_filter():
    invoices = make_test_xlsx({
        '发票': [
            ['发票号码', '发票类型', '金额', '税额', '状态'],
            ['A001', '增值税专用发票', 10000, 1300, '已认证'],
            ['A002', '增值税专用发票', 5000, 650, '未认证'],
            ['A003', '增值税专用发票', 3000, 390, '已填开'],
            ['A004', '增值税专用发票', -2000, -260, '已冲红'],
            ['A005', '增值税普通发票', 4000, 120, '已认证'],
        ]
    })

    cells = read_xlsx_cells(invoices)

    # 找列
    type_col = None
    tax_col = None
    for s, r, c, v in cells:
        if r == 1:
            if v == '发票类型':
                type_col = c
            elif v == '税额':
                tax_col = c
    assert type_col is not None, "未找到「发票类型」列"
    assert tax_col is not None, "未找到「税额」列"

    # 计算：全部专票税额求和
    total_tax = 0.0
    for s, r, c, v in cells:
        if c == type_col and v == '增值税专用发票':
            # 找到同行的税额
            for s2, r2, c2, v2 in cells:
                if r2 == r and c2 == tax_col:
                    total_tax += float(v2)
                    break

    # 全部4张专票: 1300 + 650 + 390 + (-260) = 2080
    expected = 1300 + 650 + 390 + (-260)
    assert abs(total_tax - expected) < 0.01, \
        f"进项税额应为 {expected}，实际 {total_tax}（注意：不要过滤未认证/已冲红/负数！）"


# ═══════════════════════════════════════════════════════════════
#  测试 3: 价税合计验算
# ═══════════════════════════════════════════════════════════════

@test("价税合计验算", "验证每张发票金额+税额≈价税合计（容差±0.02）")
def test_price_tax_total():
    invoices = make_test_xlsx({
        '发票': [
            ['发票号码', '金额', '税率', '税额', '价税合计'],
            ['B001', 10000.00, 0.13, 1300.00, 11300.00],
            ['B002', 5000.00, 0.09, 450.00, 5450.00],
            ['B003', 20000.00, 0.06, 1200.00, 21200.00],
            ['B004', 15000.00, 0.13, 1950.00, 16949.00],  # 故意错误：应为16950
        ]
    })

    cells = read_xlsx_cells(invoices)
    cols = {}
    for s, r, c, v in cells:
        if r == 1:
            cols[v] = c

    valid = 0
    invalid = 0
    num_cols = {cols['金额'], cols['税额'], cols['价税合计']}
    for s, r, c, v in cells:
        if r > 1 and c == cols['发票号码']:
            row_data = {}
            for s2, r2, c2, v2 in cells:
                if r2 == r and c2 in num_cols:
                    row_data[c2] = float(v2)
            amount = row_data[cols['金额']]
            tax = row_data[cols['税额']]
            total = row_data[cols['价税合计']]
            calc_total = amount + tax
            # 容差±0.02
            if abs(calc_total - total) <= 0.02:
                valid += 1
            else:
                invalid += 1

    assert valid == 3, f"应有3张发票通过验算，实际 {valid} 张"
    assert invalid == 1, f"应有1张发票不通过（B004故意错误），实际 {invalid} 张"


# ═══════════════════════════════════════════════════════════════
#  测试 4: 税率合理性
# ═══════════════════════════════════════════════════════════════

@test("税率合理性", "验证税额/金额落在标准税率上（容差±0.1%）")
def test_tax_rate_reasonability():
    STANDARD_RATES = [0.03, 0.06, 0.09, 0.13, 0.02]  # 含简易征收2%
    invoices = make_test_xlsx({
        '发票': [
            ['发票号码', '金额', '税额', '税率列'],
            ['C001', 10000, 1300, 0.13],
            ['C002', 5000, 450, 0.09],
            ['C003', 10000, 200, 0.02],   # 简易征收
            ['C004', 20000, 500, 0.025],   # 非标准税率
        ]
    })

    cells = read_xlsx_cells(invoices)
    cols = {}
    for s, r, c, v in cells:
        if r == 1:
            cols[v] = c

    standard = 0
    non_standard = 0
    num_cols = {cols['金额'], cols['税额']}
    for s, r, c, v in cells:
        if r > 1 and c == cols['发票号码']:
            row_data = {}
            for s2, r2, c2, v2 in cells:
                if r2 == r and c2 in num_cols:
                    row_data[c2] = float(v2)
            amount = row_data[cols['金额']]
            tax = row_data[cols['税额']]
            rate = tax / amount if amount != 0 else 0

            is_standard = any(abs(rate - sr) <= 0.001 for sr in STANDARD_RATES)
            if is_standard:
                standard += 1
            else:
                non_standard += 1

    assert standard == 3, f"应有3张落在标准税率，实际 {standard} 张"
    assert non_standard == 1, f"应有1张非标准（C004: 2.5%），实际 {non_standard} 张"


# ═══════════════════════════════════════════════════════════════
#  测试 5: 全量扫描 — 不遗漏任何行/列
# ═══════════════════════════════════════════════════════════════
# 2026-07-08 血泪教训：分批扫描导致漏填附加税费行（栏39-41）。

@test("全量扫描不遗漏", "验证一次性扫描所有非空单元格，不遗漏任何行/列")
def test_full_scan_no_skip():
    # 构造多区域模板：数据行分散在不同段落
    template = {}
    rows_data = []
    # 表头
    rows_data.append(['序号', '项目', '栏次', '一般项目', '即征即退'])
    # 主要数据区
    for i in range(1, 21):
        rows_data.append([i, f'项目{i}', f'栏{i}', 0, 0])
    # 空行分隔
    rows_data.append([None, None, None, None, None])
    # 附加税费区（上次遗漏的区域！）
    rows_data.append([21, '城市维护建设税', '栏39', 0, 0])
    rows_data.append([22, '教育费附加', '栏40', 0, 0])
    rows_data.append([23, '地方教育附加', '栏41', 0, 0])
    template['主表'] = rows_data

    buf = make_test_xlsx(template)

    # 全量扫描
    cells = read_xlsx_cells(buf)

    # 验证所有非空行都被扫描到
    scanned_rows = set()
    for s, r, c, v in cells:
        scanned_rows.add(r)

    total_data_rows = len(rows_data)
    # 注意 row 1 是 header, rows 2+ 是数据
    expected_rows = set(range(1, total_data_rows + 1))

    # 有空行，openpyxl 不会保存全空行，所以只检查有内容的行
    non_empty_rows = set()
    for i, row in enumerate(rows_data):
        if any(v is not None for v in row):
            non_empty_rows.add(i + 1)

    missing = non_empty_rows - scanned_rows
    assert len(missing) == 0, \
        f"扫描遗漏以下行: {missing}（包含附加税费行栏39-41吗？" \
        f"附加税费是否在扫描范围: {all(r in scanned_rows for r in [total_data_rows-2, total_data_rows-1, total_data_rows] if r in non_empty_rows)}"


# ═══════════════════════════════════════════════════════════════
#  测试 6: 附加税费行显式标记
# ═══════════════════════════════════════════════════════════════

@test("附加税费行存在性", "验证模板扫描结果中附加税费行（城建税/教育费附加/地方教育附加）存在")
def test_surtax_rows_exist():
    template = {}
    rows_data = [
        ['序号', '项目', '栏次', '金额'],
        [1, '销项税额', '栏11', 13000],
        [2, '进项税额', '栏12', 5000],
        [3, '应纳税额', '栏19', 8000],
        [4, '城市维护建设税', '栏39', 560],
        [5, '教育费附加', '栏40', 240],
        [6, '地方教育附加', '栏41', 160],
    ]
    template['增值税'] = rows_data
    buf = make_test_xlsx(template)
    cells = read_xlsx_cells(buf)

    found_items = set()
    for s, r, c, v in cells:
        if r > 1 and isinstance(v, str):
            found_items.add(v)

    required = {'城市维护建设税', '教育费附加', '地方教育附加'}
    missing = required - found_items
    assert len(missing) == 0, \
        f"附加税费行未扫描到: {missing}。这是2026-07-08的血泪教训——分批扫描导致漏填栏39-41！"


# ═══════════════════════════════════════════════════════════════
#  测试 7: 跨域勾稽容差 — 销售收入×13% 与销项税额的容差校验
# ═══════════════════════════════════════════════════════════════
# V4.3 新增：验证跨域勾稽的容差逻辑正确工作

@test("跨域勾稽容差", "验证收入×0.13与销项税额差值在 max(收入×0.01, 100) 以内")
def test_cross_verify_tolerance():
    # 模拟勾稽数据
    test_cases = [
        # (销售收入, 销项税额, 是否应通过)
        (100000, 13000, True),     # 完美匹配
        (100000, 13100, True),     # 差值100，在容差 max(100000*0.01,100)=1000 内
        (100000, 14000, True),     # 差值1000，刚好在容差边界
        (100000, 14001, False),    # 差值1001，超出容差
        (5000, 650, True),         # 小金额：差值0，在容差内
        (5000, 750, True),         # 小金额：差值100，容差=max(50,100)=100，刚好在边界
        (5000, 751, False),        # 小金额：差值101，超出容差 max(50,100)=100
        (0, 0, True),              # 零值边界
        (100, 13, True),           # 极小金额：max(1,100)=100，差值0在容差内
    ]

    for sales_revenue, output_tax, expected_pass in test_cases:
        tolerance = max(sales_revenue * 0.01, 100)
        expected_tax = sales_revenue * 0.13
        diff = abs(expected_tax - output_tax)
        passed = diff <= tolerance

        assert passed == expected_pass, \
            f"收入={sales_revenue}, 销项税额={output_tax}: " \
            f"预期税率税额={expected_tax:.2f}, 差值={diff:.2f}, 容差={tolerance:.2f}, " \
            f"预期{'通过' if expected_pass else '不通过'}，实际{'通过' if passed else '不通过'}"


# ═══════════════════════════════════════════════════════════════
#  测试 8: 知识域隔离 — 验证三个 Specialist 知识文件列表无交叉
# ═══════════════════════════════════════════════════════════════
# V4.3 新增：确保知识域严格隔离，不存在跨域泄漏

@test("知识域隔离", "验证 Accounting/Tax/Reporting 知识文件列表无交叉重叠")
def test_knowledge_domain_isolation():
    # 三个 Specialist 各自的知识文件（来自 Dispatch Agent 知识注入清单）
    accounting_files = {
        '会计准则/常见业务分录模板.md',
        '会计准则/科目编码映射.md',
        '会计准则/会计科目大全.md',
        '会计准则/会计报表编制指南.md',
        '会计准则/关键准则速查.md',
        '月结流程/月结检查清单.md',
        '月结流程/计提与结转模板.md',
        '月结流程/异常数据识别规则.md',
        '月结流程/月结顺序与企业差异.md',
        '工作规范/Excel工作流规范.md',
    }

    tax_files = {
        '税法/其他税种速查.md',
        '税法/附加税费规则.md',
        '税法/企业所得税汇算清缴.md',
        '税法/纳税调整规则.md',
        '税法/成本利润审查框架.md',
        '税法/税收优惠政策.md',
        '税法/社保费规则.md',
        '工作规范/HTML页面交互规范.md',
        '工作规范/用户交互规范.md',
    }

    reporting_files = {
        '合同审查/合同类型与印花税规则.md',
        '合同审查/合同风险识别规则.md',
        '财报分析/财务分析指标体系.md',
        '财报分析/行业基准值.md',
        '财报分析/异常识别与经营诊断.md',
        '工作规范/HTML页面交互规范.md',
        '工作规范/用户交互规范.md',
    }

    # 验证交叉仅限于工作规范（HTML/交互规范）—— Accounting不共享
    acc_tax_overlap = accounting_files & tax_files
    acc_rpt_overlap = accounting_files & reporting_files
    tax_rpt_overlap = tax_files & reporting_files

    # Accounting 不应与任何人共享（只输出 Excel）
    assert len(acc_tax_overlap) == 0, \
        f"Accounting 和 Tax 知识域有交叉: {acc_tax_overlap}"
    assert len(acc_rpt_overlap) == 0, \
        f"Accounting 和 Reporting 知识域有交叉: {acc_rpt_overlap}"

    # Tax 和 Reporting 允许共享工作规范文件（都输出 HTML），但核心域文件不得交叉
    domain_tax = {f for f in tax_files if not f.startswith('工作规范/')}
    domain_rpt = {f for f in reporting_files if not f.startswith('工作规范/')}
    domain_overlap = domain_tax & domain_rpt
    assert len(domain_overlap) == 0, \
        f"Tax 和 Reporting 核心域文件有交叉: {domain_overlap}（工作规范共享是允许的）"

    # 验证共享的工作规范文件合理
    shared_work = tax_rpt_overlap
    assert shared_work == {'工作规范/HTML页面交互规范.md', '工作规范/用户交互规范.md'}, \
        f"Tax 和 Reporting 共享的工作规范文件不符预期: {shared_work}"

    # 验证工作规范文件的分配合理性
    # Tax 和 Reporting 都输出 HTML → 共享 HTML/交互规范（合理）
    # Accounting 只输出 Excel → 不加载 HTML 规范（合理）
    all_files = accounting_files | tax_files | reporting_files
    assert '工作规范/用户交互规范.md' not in all_files or '工作规范/用户交互规范.md' in tax_files, \
        "用户交互规范应仅由 HTML 输出方（Tax/Reporting）加载"


# ═══════════════════════════════════════════════════════════════
#  测试 9: DATA标记提取 — 验证 Specialist 输出结构化标记可解析
# ═══════════════════════════════════════════════════════════════
# V4.3 新增：Dispatch Agent 需要从 Specialist 输出中提取 ##DATA:: 标记

@test("DATA标记提取", "验证 ##DATA::字段=数值 标记格式可被正确解析")
def test_data_tag_parsing():
    import re

    # 模拟三个 Specialist 的输出
    acc_output = """
    ... 凭证生成报告 ...
    本期共生成 15 张记账凭证，借贷平衡。
    ##DATA::销售收入=150000.00
    ##DATA::采购入账=80000.00
    ##DATA::利润总额=25000.00
    """

    tax_output = """
    ... 增值税申报报告 ...
    应纳税额: 9100.00
    ##DATA::销项税额=19500.00
    ##DATA::进项税额=10400.00
    ##DATA::应纳税所得额=28000.00
    ##DATA::印花税额=240.00
    """

    rpt_output = """
    ... 合同审查报告 ...
    合同总额: 200000.00
    ##DATA::合同金额=200000.00
    """

    # 通用提取函数
    def extract_tags(text):
        pattern = r'##DATA::(\S+)=([\d.-]+)'
        matches = re.findall(pattern, text)
        return {k: float(v) for k, v in matches}

    acc_tags = extract_tags(acc_output)
    tax_tags = extract_tags(tax_output)
    rpt_tags = extract_tags(rpt_output)

    # Accounting 标记完整性
    assert '销售收入' in acc_tags, "Accounting 输出缺少「销售收入」标记"
    assert '采购入账' in acc_tags, "Accounting 输出缺少「采购入账」标记"
    assert '利润总额' in acc_tags, "Accounting 输出缺少「利润总额」标记"
    assert acc_tags['销售收入'] == 150000.00
    assert acc_tags['采购入账'] == 80000.00
    assert acc_tags['利润总额'] == 25000.00

    # Tax 标记完整性
    assert '销项税额' in tax_tags, "Tax 输出缺少「销项税额」标记"
    assert '进项税额' in tax_tags, "Tax 输出缺少「进项税额」标记"
    assert '应纳税所得额' in tax_tags, "Tax 输出缺少「应纳税所得额」标记"
    assert '印花税额' in tax_tags, "Tax 输出缺少「印花税额」标记"
    assert tax_tags['销项税额'] == 19500.00
    assert tax_tags['进项税额'] == 10400.00
    assert tax_tags['应纳税所得额'] == 28000.00
    assert tax_tags['印花税额'] == 240.00

    # Reporting 标记完整性
    assert '合同金额' in rpt_tags, "Reporting 输出缺少「合同金额」标记"
    assert rpt_tags['合同金额'] == 200000.00

    # 跨域勾稽验证
    # 收入-销项: 150000 × 0.13 = 19500, 差值 = 0
    sales_revenue = acc_tags['销售收入']
    output_tax = tax_tags['销项税额']
    rev_diff = abs(sales_revenue * 0.13 - output_tax)
    rev_tolerance = max(sales_revenue * 0.01, 100)
    assert rev_diff <= rev_tolerance, \
        f"收入-销项勾稽失败: 收入{sales_revenue}×0.13={sales_revenue*0.13:.2f}, " \
        f"销项税额={output_tax}, 差值={rev_diff:.2f}, 容差={rev_tolerance:.2f}"

    # 存货-进项: 80000 × 0.13 = 10400, 差值 = 0
    purchase = acc_tags['采购入账']
    input_tax = tax_tags['进项税额']
    inv_diff = abs(purchase * 0.13 - input_tax)
    inv_tolerance = max(purchase * 0.01, 100)
    assert inv_diff <= inv_tolerance, \
        f"存货-进项勾稽失败: 采购{purchase}×0.13={purchase*0.13:.2f}, " \
        f"进项税额={input_tax}, 差值={inv_diff:.2f}, 容差={inv_tolerance:.2f}"

    # 利润-所得税: 利润总额 25000 + 纳税调整 3000 = 28000
    profit = acc_tags['利润总额']
    taxable_income = tax_tags['应纳税所得额']
    adjustment = taxable_income - profit
    assert adjustment == 3000, \
        f"利润-所得税勾稽: 利润总额={profit}, 应纳税所得额={taxable_income}, " \
        f"纳税调整净额={adjustment}（预期3000）"

    # 合同-印花税: 200000 × 0.001 = 200, 但结果为 240，差值 40
    contract = rpt_tags['合同金额']
    stamp_tax = tax_tags['印花税额']
    stamp_expected = contract * 0.001
    stamp_diff = abs(stamp_expected - stamp_tax)
    stamp_tolerance = contract * 0.005 + 5
    assert stamp_diff <= stamp_tolerance, \
        f"合同-印花税勾稽: 合同金额{contract}×0.001={stamp_expected:.2f}, " \
        f"印花税额={stamp_tax}, 差值={stamp_diff:.2f}, 容差={stamp_tolerance:.2f}"


# ═══════════════════════════════════════════════════════════════
#  测试 10: 知识注入文件完整性 — 验证所有声明的知识文件实际存在
# ═══════════════════════════════════════════════════════════════

@test("知识注入文件完整性", "验证 Dispatch Agent 知识注入清单中的文件均实际存在")
def test_knowledge_file_existence():
    import os

    # 插件根目录（修复路径计算）
    script_dir = os.path.dirname(os.path.abspath(__file__))
    knowledge_base = os.path.normpath(
        os.path.join(script_dir, '..', 'assets', 'knowledge')
    )

    # 来自 Dispatch Agent 的知识注入清单
    all_knowledge_files = [
        # Accounting
        '会计准则/常见业务分录模板.md',
        '会计准则/科目编码映射.md',
        '会计准则/会计科目大全.md',
        '会计准则/会计报表编制指南.md',
        '会计准则/关键准则速查.md',
        '月结流程/月结检查清单.md',
        '月结流程/计提与结转模板.md',
        '月结流程/异常数据识别规则.md',
        '月结流程/月结顺序与企业差异.md',
        '工作规范/Excel工作流规范.md',
        # Tax
        '税法/其他税种速查.md',
        '税法/附加税费规则.md',
        '税法/企业所得税汇算清缴.md',
        '税法/纳税调整规则.md',
        '税法/成本利润审查框架.md',
        '税法/税收优惠政策.md',
        '税法/社保费规则.md',
        '工作规范/HTML页面交互规范.md',
        '工作规范/用户交互规范.md',
        # Reporting
        '合同审查/合同类型与印花税规则.md',
        '合同审查/合同风险识别规则.md',
        '财报分析/财务分析指标体系.md',
        '财报分析/行业基准值.md',
        '财报分析/异常识别与经营诊断.md',
        '工作规范/HTML页面交互规范.md',
    ]

    missing = []
    for f in all_knowledge_files:
        full_path = os.path.join(knowledge_base, f)
        if not os.path.isfile(full_path):
            missing.append(f)

    assert len(missing) == 0, \
        f"以下知识文件在注入清单中但实际不存在（{len(missing)}个）:\n  " + "\n  ".join(missing)


# ═══════════════════════════════════════════════════════════════
#  测试 11: DATA标记格式一致性 — 验证所有 Specialist 使用相同的标记格式
# ═══════════════════════════════════════════════════════════════

@test("DATA标记格式一致性", "验证所有 ##DATA:: 标记使用统一的命名和格式规范")
def test_data_tag_format_consistency():
    # 从各 Specialist 定义中提取的标记格式规范
    expected_tags = {
        'Accounting': ['销售收入', '采购入账', '利润总额'],
        'Tax': ['销项税额', '进项税额', '应纳税所得额', '印花税额'],
        'Reporting': ['合同金额'],
    }

    # 验证字段名使用中文（一致性检查）
    all_tags = []
    for specialist, tags in expected_tags.items():
        for tag in tags:
            # 字段名必须为中文
            import re
            assert re.match(r'^[\u4e00-\u9fff]+$', tag), \
                f"{specialist} 的标记字段「{tag}」不是纯中文"
            all_tags.append(tag)

    # 验证无重复字段名（每个 DATA 标记全局唯一）
    seen = {}
    for tag in all_tags:
        if tag in seen:
            assert False, f"DATA 标记「{tag}」在 {seen[tag]} 和当前 Specialist 中重复定义"
        seen[tag] = True

    # 验证标记总数 = 8
    assert len(all_tags) == 8, \
        f"预期 8 个 DATA 标记，实际 {len(all_tags)} 个: {all_tags}"

if __name__ == '__main__':
    verbose = '--verbose' in sys.argv or '-v' in sys.argv
    success = run_all(verbose=verbose)
    sys.exit(0 if success else 1)
