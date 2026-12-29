#!/usr/bin/env python
import argparse
import json
import re
import shutil
import sys
from pathlib import Path


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "-", value)
    value = re.sub(r"-+", "-", value).strip("-")
    return value or "opc-article"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="创建 OPC 文章工作区。")
    parser.add_argument("title", help="文章标题或工作名。")
    parser.add_argument("--root", default="articles", help="输出根目录。")
    parser.add_argument("--slug", default="", help="可选的文章目录 slug。")
    args = parser.parse_args()

    slug = slugify(args.slug or args.title)
    root = Path(args.root).resolve()
    out = root / slug
    for subdir in ["source", "images", "media", "prompts", "draft"]:
        (out / subdir).mkdir(parents=True, exist_ok=True)

    notes = out / "article_notes.md"
    if not notes.exists():
        notes.write_text(
            f"# {args.title}\n\n"
            "## 起点素材\n\n"
            "- 链接 / 截图：\n"
            "- 用户目标：\n\n"
            "## 拆解记录\n\n"
            "- 标题钩子：\n"
            "- 图片角色：\n"
            "- 可复用工作流：\n\n"
            "## 输出计划\n\n"
            "- HTML 审稿页：\n"
            "- 配图：\n"
            "- 媒体文件：\n"
            "- 公众号草稿箱：\n",
            encoding="utf-8",
        )

    prompts = out / "prompts" / "article_image_prompts.md"
    if not prompts.exists():
        prompts.write_text(
            "# 文章配图提示词\n\n"
            "## 封面图\n\n"
            "插入位置：\n\n"
            "提示词：\n\n"
            "## 流程图\n\n"
            "插入位置：\n\n"
            "提示词：\n",
            encoding="utf-8",
        )

    skill_root = Path(__file__).resolve().parents[1]
    scene_assets = skill_root / "assets" / "scene-package"
    if scene_assets.exists():
        for name in [
            "package_manifest.json",
            "wechat_draft.env.example",
            "article_preview_template.html",
            "wechat_draft_template.html",
        ]:
            src = scene_assets / name
            dst = out / "draft" / name if name.endswith(".env.example") else out / name
            if src.exists() and not dst.exists():
                shutil.copy2(src, dst)
        env_example = out / "draft" / "wechat_draft.env.example"
        env_file = out / "draft" / "wechat_draft.env"
        if env_example.exists() and not env_file.exists():
            shutil.copy2(env_example, env_file)

    manifest = out / "asset_manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "title": args.title,
                "slug": slug,
                "paths": {
                    "root": str(out),
                    "source": str(out / "source"),
                    "images": str(out / "images"),
                    "media": str(out / "media"),
                    "prompts": str(out / "prompts"),
                    "draft": str(out / "draft"),
                    "notes": str(notes),
                    "wechat_draft_env": str(out / "draft" / "wechat_draft.env"),
                },
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
