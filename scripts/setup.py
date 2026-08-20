"""摸鱼报表机 V4.3 — 部署初始化脚本（多 Agent 架构版）

V4.3 新增三个域专属子 Agent（Accounting/Tax/Reporting），
知识库和模板继承 V4.2 的完整资产。
"""

import os
import sys
import shutil
from datetime import datetime

# Windows 控制台默认 GBK 编码，emoji 打印会 UnicodeEncodeError；强制 UTF-8
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass


def main(project_root: str = "."):
    print()
    print("╔══════════════════════════════════════════════╗")
    print("║    摸鱼报表机 V4.3 — 部署初始化                 ║")
    print("║  Slacker Report Machine V4.3 — Setup           ║")
    print("║  ★ 多 Agent 协作架构                            ║")
    print("╚══════════════════════════════════════════════╝")
    print()

    project_root = os.path.abspath(project_root)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    plugin_root = os.path.dirname(script_dir)
    assets_root = os.path.join(plugin_root, "assets")

    target_knowledge = os.path.join(project_root, ".workbuddy", "knowledge")
    target_templates = os.path.join(project_root, ".workbuddy", "templates")

    total_copied = 0
    total_skipped = 0

    # --- 部署模板文件 ---
    src_templates = os.path.join(assets_root, "templates")
    print(f"📂 项目根目录: {project_root}")
    print(f"📂 模板目标位置: {target_templates}")
    print()
    print("📋 模板文件:")
    os.makedirs(target_templates, exist_ok=True)
    if os.path.isdir(src_templates):
        for item in sorted(os.listdir(src_templates)):
            src = os.path.join(src_templates, item)
            dst = os.path.join(target_templates, item)
            if os.path.isdir(src):
                if os.path.exists(dst):
                    total_skipped += 1
                else:
                    shutil.copytree(src, dst)
                    total_copied += 1
            else:
                if os.path.exists(dst):
                    total_skipped += 1
                else:
                    shutil.copy2(src, dst)
                    total_copied += 1
        print(f"   ✅ 已释放: {total_copied} 个文件/目录")
    print()

    # --- 部署知识库文件 ---
    src_knowledge = os.path.join(assets_root, "knowledge")
    k_copied, k_skipped = 0, 0
    print(f"📂 知识库目标位置: {target_knowledge}")
    print()
    print("📋 知识库文件:")
    os.makedirs(target_knowledge, exist_ok=True)
    if os.path.isdir(src_knowledge):
        for item in sorted(os.listdir(src_knowledge)):
            src = os.path.join(src_knowledge, item)
            dst = os.path.join(target_knowledge, item)
            if os.path.isdir(src):
                if os.path.exists(dst):
                    k_skipped += 1
                else:
                    shutil.copytree(src, dst)
                    k_copied += 1
                    print(f"      → {item}/")
            else:
                if os.path.exists(dst):
                    k_skipped += 1
                else:
                    shutil.copy2(src, dst)
                    k_copied += 1
                    print(f"      → {item}")

    total_copied += k_copied
    total_skipped += k_skipped

    print(f"\n🎉 V4.3 初始化完成！{total_copied} 个文件已就绪，{total_skipped} 个已跳过。")
    print(f"   ★ 多 Agent 架构：主调度 + 3 位 Specialist 已就位")
    print(f"   ★ 知识域隔离：记账/报税/报表各自独立加载")


if __name__ == "__main__":
    import sys
    project_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    main(project_dir)
