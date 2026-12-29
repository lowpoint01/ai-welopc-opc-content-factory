<h1 align="center"><img src="docs/readme/banner.svg" width="100%" alt="Content Factory"/></h1>

<p align="center"><b>简体中文</b>　 /　 <a href="README_EN.md">English</a></p>

**从一份选题笔记出发，把素材、配图提示、HTML 审稿页和公众号草稿放在同一个工作区。**

[`@ai-welopc/opc-content-factory@0.1.0`](https://www.npmjs.com/package/@ai-welopc/opc-content-factory) · Node.js 18+ · Python 3 · [MIT](LICENSE) · [WelOPC](https://github.com/lowpoint01/welopc.com)

一篇公众号文章通常要经历收集原文、核实图片出处、写稿、排版、审稿和导入。内容工厂用同一个文章目录串起这些步骤。编辑可以对照原文检查结论，设计师可以单独替换配图，运营人员可以在接触真实账号前先检查草稿数据。

> 脚本负责建立目录、提取可访问文章和准备草稿。文章判断、图片解读和最终审稿需要作者或配套 Agent 完成。

[快速开始](#快速开始) · [工作原理](#工作原理) · [实战](#实战) · [常见问题](#常见问题)

![Content Factory · init](docs/readme/demo.gif)

*根据本地命令的实际输出重排演示，路径已缩短，部分输出已省略。*

## 快速开始

在空目录中试用，避免覆盖同名工作区文件。

```bash
npx --yes --package=@ai-welopc/opc-content-factory@0.1.0 opc-content-factory init field-notes --root ./articles
```

打开 `articles/field-notes/article_notes.md` 填入选题，再把授权素材放进 `source/` 和 `images/`。动画后半段列出实际生成的部分文件。

## 从素材到审稿

1. 参考 [工作流](skill/SKILL.md) 和 [输出规范](skill/references) 整理来源与图片授权。
2. 使用 [HTML 模板](skill/assets/scene-package) 生成审稿页，逐项核对引文、配图和链接。
3. 准备好本地 HTML 和封面后，预演草稿导入。先替换示例网址和文件名。

```bash
npx --yes --package=@ai-welopc/opc-content-factory@0.1.0 opc-content-factory skill-path
npx --yes --package=@ai-welopc/opc-content-factory@0.1.0 opc-content-factory extract "https://mp.weixin.qq.com/s/..." --out ./articles/field-notes/source
npx --yes --package=@ai-welopc/opc-content-factory@0.1.0 opc-content-factory push-draft --title "Field notes" --digest "Summary" --html-file ./wechat_draft.html --cover-image ./cover.png --out ./draft/payload.json
```

默认只预演。`--execute` 会真实调用微信接口创建草稿。请保管好本地环境文件，不要提交密钥。该流程不会自动群发。

通过 WelOPC CLI 只安装指南和清单，完整工作区使用上面的独立命令。

```bash
npx @ai-welopc/cli@0.1.4 add opc-content-factory
```

## 工作原理

```mermaid
flowchart LR
  Source[文章链接] --> Extract[正文提取] --> Review[复核]
  Notes[编辑笔记] --> Review[复核] --> HTML[网页排版] --> Preview[本地预演] --> Draft[微信草稿]
```

Node.js 入口把参数交给 [Python 脚本](skill/scripts)。Windows 依次尝试 `python`、`py`，其他系统尝试 `python3`、`python`。`skill-path` 可以定位随包安装的模板。

| 阶段 | 读取 | 写入或检查 |
| --- | --- | --- |
| [init](skill/scripts/create_article_workspace.py) | 标题、`--root` 和可选 `--slug` | `article_notes.md`, `asset_manifest.json`, `prompts/article_image_prompts.md` |
| [extract](skill/scripts/extract_mp_article.py) | 可访问且获授权的文章地址和 `--out` | `article.txt`, `article.html`, `images.json`, `metadata.json` |
| 编辑 | 文章笔记、授权图片和模板 | 人工完成审稿页与导入 HTML |
| [push-draft](skill/scripts/push_wechat_draft.py) | `--title`, `--digest`, `--html-file`, `--cover-image` | `dry_run`, `payload.articles`, `uploaded_images` |

## 实战

### 在本地检查一份草稿

沿用快速开始中的 `field-notes`。例如写一篇“门店如何整理售后留言”，先把匿名样本和原始分类放入 `source/`，在笔记中分开记录原话、结论和待核实项。参考 [配图拆解](skill/references/image-deconstruction.md) 生成配图说明，再用 [输出规范](skill/references/output-spec.md) 核对文件。

先在文章目录准备可用的 `cover.png`，把 `wechat_draft_template.html` 另存为 `wechat_draft.html` 并填好正文。`article_preview_template.html` 用于浏览器审稿。下面从快速开始的父目录执行。

```bash
cd articles/field-notes
npx --package=@ai-welopc/opc-content-factory@0.1.0 opc-content-factory push-draft --title "Field notes" --digest "Summary" --html-file ./wechat_draft.html --cover-image ./cover.png --out ./draft/payload.json
node -p "require('./draft/payload.json').dry_run"
node -p "require('./draft/payload.json').payload.articles[0].title"
```

预期依次得到 `true` 和 `Field notes`。确认摘要、正文图片与封面路径。预演中的 `DRY_RUN_THUMB_MEDIA_ID` 是占位符。该结果只能证明本地组装成功，微信端是否接受仍需账号侧验证。

## 常见问题

**只有 `raw.html`，没有正文？** 检查 `extract_error.json` 和来源页面是否可访问。无法获取时，改用已授权的本地材料。`images.json` 保存图片信息，请另行核实授权与可用性。

**找不到输出目录？** `--out` 指向文件时，父目录须已存在。`init` 会建好 `draft/`。真实草稿导入可用 `--env-file` 指向私有配置，字段见 [示例](skill/assets/scene-package/wechat_draft.env.example)。不要提交真实配置、预演结果或客户素材。

---

从源码复现演示 · [bin/opc-content-factory.js](bin/opc-content-factory.js)

```bash
node bin/opc-content-factory.js init field-notes --root ./articles
```
