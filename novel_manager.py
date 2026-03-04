"""
小说项目管理器 - Novel Manager
================================
任务调度脚本，作为整个小说创作流程的"项目经理"。

职责：
1. 读取 world_bible/ 中的核心设定，确保一致性
2. 根据 outline/ 中的大纲分配章节写作任务
3. 将产出写入 chapters/ 目录
4. 利用 scratchpad/ 作为临时上下文缓冲区

使用方式：
    python novel_manager.py --task <任务类型> --chapter <章节号>

任务类型：
    - outline    : 生成/更新大纲
    - write      : 写作指定章节
    - review     : 审查一致性（人物状态、伏笔回收）
    - summary    : 更新剧情摘要
"""

import json
import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent

# 核心目录路径
PATHS = {
    "world_bible": PROJECT_ROOT / "world_bible",
    "outline": PROJECT_ROOT / "outline",
    "chapters": PROJECT_ROOT / "chapters",
    "scratchpad": PROJECT_ROOT / "scratchpad",
}


def load_world_bible():
    """加载世界观核心设定文件"""
    bible = {}

    # 加载人物志
    characters_path = PATHS["world_bible"] / "characters.md"
    if characters_path.exists():
        bible["characters"] = characters_path.read_text(encoding="utf-8")

    # 加载世界观设定
    world_path = PATHS["world_bible"] / "world_setting.md"
    if world_path.exists():
        bible["world_setting"] = world_path.read_text(encoding="utf-8")

    # 加载剧情摘要
    plot_path = PATHS["world_bible"] / "plot_summary.md"
    if plot_path.exists():
        bible["plot_summary"] = plot_path.read_text(encoding="utf-8")

    # 加载结构化事实数据
    facts_path = PATHS["world_bible"] / "facts_db.json"
    if facts_path.exists():
        with open(facts_path, "r", encoding="utf-8") as f:
            bible["facts"] = json.load(f)

    return bible


def load_outline():
    """加载大纲和章节规划"""
    outline = {}

    main_path = PATHS["outline"] / "main_outline.md"
    if main_path.exists():
        outline["main"] = main_path.read_text(encoding="utf-8")

    vol1_path = PATHS["outline"] / "vol1_chapters.json"
    if vol1_path.exists():
        with open(vol1_path, "r", encoding="utf-8") as f:
            outline["vol1_chapters"] = json.load(f)

    return outline


def prepare_context(chapter_id: str) -> str:
    """
    为指定章节准备临时上下文，写入 scratchpad/temp_context.md
    包含：相关人物状态、前情提要、本章目标、需要埋设/回收的伏笔
    """
    bible = load_world_bible()
    outline = load_outline()

    context_lines = [
        f"# 临时上下文 - {chapter_id}",
        f"生成时间：自动生成",
        "",
        "## 当前世界观摘要",
        bible.get("world_setting", "（尚未设定）")[:500],
        "",
        "## 相关人物状态",
        bible.get("characters", "（尚未设定）")[:500],
        "",
        "## 前情提要",
        bible.get("plot_summary", "（尚未设定）")[:500],
        "",
        "## 本章写作目标",
        f"章节：{chapter_id}",
        "（请根据 outline 中的章节规划填充）",
    ]

    context = "\n".join(context_lines)

    # 写入临时缓冲区
    temp_path = PATHS["scratchpad"] / "temp_context.md"
    temp_path.write_text(context, encoding="utf-8")

    return context


def list_chapters() -> list:
    """列出已完成的章节文件"""
    chapter_dir = PATHS["chapters"]
    return sorted(f.name for f in chapter_dir.glob("*.txt"))


def get_project_status() -> dict:
    """获取项目整体状态"""
    return {
        "已完成章节": list_chapters(),
        "章节总数": len(list_chapters()),
        "世界观文件": [f.name for f in PATHS["world_bible"].iterdir() if f.is_file()],
        "大纲文件": [f.name for f in PATHS["outline"].iterdir() if f.is_file()],
    }


if __name__ == "__main__":
    print("=== 小说项目管理器 ===")
    status = get_project_status()
    for key, value in status.items():
        print(f"{key}: {value}")
    print("\n提示：请先完善 world_bible/ 中的设定文件，再开始章节创作。")
