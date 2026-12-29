<h1 align="center"><img src="docs/readme/banner.svg" width="100%" alt="Content Factory"/></h1>

<p align="center"><a href="README.md">简体中文</a>　 /　 <b>English</b></p>

**Keep source notes, image prompts, HTML previews and WeChat draft files together for each article.**

[`@ai-welopc/opc-content-factory@0.1.0`](https://www.npmjs.com/package/@ai-welopc/opc-content-factory) · Node.js 18+ · Python 3 · [MIT](LICENSE) · [WelOPC](https://github.com/lowpoint01/welopc.com)

A WeChat article passes through sourcing, image clearance, writing, layout, review and import. Content Factory keeps the handoffs in one article directory. Editors can trace claims to source text, designers can replace individual images and publishers can inspect the draft payload before connecting an account.

> Scripts create folders, extract accessible articles and prepare drafts. The author or a separate agent interprets images, evaluates claims and approves the final copy.

[Quick start](#quick-start) · [How it works](#how-it-works) · [Walkthrough](#walkthrough) · [Troubleshooting](#troubleshooting)

![Content Factory · init](docs/readme/demo.gif)

*Animated replay of local command output, with shortened paths and selected results.*

## Quick start

Use an empty directory to avoid overwriting existing workspace files.

```bash
npx --yes --package=@ai-welopc/opc-content-factory@0.1.0 opc-content-factory init field-notes --root ./articles
```

Start in `articles/field-notes/article_notes.md`. Put authorized materials in `source/` and `images/`. The second half of the demo lists selected files created on disk.

## From sources to review

1. Follow the [workflow](skill/SKILL.md) and [output conventions](skill/references) to document sources and image permissions.
2. Use the [HTML templates](skill/assets/scene-package) and check quotations, images and links.
3. Replace the sample URL and file names below. Prepare your HTML and cover before previewing the draft payload.

```bash
npx --yes --package=@ai-welopc/opc-content-factory@0.1.0 opc-content-factory skill-path
npx --yes --package=@ai-welopc/opc-content-factory@0.1.0 opc-content-factory extract "https://mp.weixin.qq.com/s/..." --out ./articles/field-notes/source
npx --yes --package=@ai-welopc/opc-content-factory@0.1.0 opc-content-factory push-draft --title "Field notes" --digest "Summary" --html-file ./wechat_draft.html --cover-image ./cover.png --out ./draft/payload.json
```

The default is a dry run. The `--execute` flag calls WeChat to create a real draft. Keep local environment files and credentials out of Git. This flow does not broadcast articles.

Use the WelOPC CLI for the guide and manifest only. Use the standalone commands above for the full workspace.

```bash
npx @ai-welopc/cli@0.1.4 add opc-content-factory
```

## How it works

```mermaid
flowchart LR
  Source --> Extract --> Review
  Notes --> Review --> HTML --> Preview --> Draft
```

The Node.js entry point forwards arguments to [Python scripts](skill/scripts). Windows tries `python` and then `py`. Other systems try `python3` and then `python`. Use `skill-path` to locate the bundled resources.

| Stage | Input | Output or check |
| --- | --- | --- |
| [init](skill/scripts/create_article_workspace.py) | Title, `--root` and optional `--slug` | `article_notes.md`, `asset_manifest.json`, `prompts/article_image_prompts.md` |
| [extract](skill/scripts/extract_mp_article.py) | An accessible, authorized article URL and `--out` | `article.txt`, `article.html`, `images.json`, `metadata.json` |
| Edit | Notes, licensed images and templates | Prepare the review page and import HTML manually |
| [push-draft](skill/scripts/push_wechat_draft.py) | `--title`, `--digest`, `--html-file`, `--cover-image` | `dry_run`, `payload.articles`, `uploaded_images` |

## Walkthrough

### inspect a draft locally

Continue with `field-notes` from the quick start. For an article about triaging customer messages, put anonymized examples and original labels in `source/`. Keep observations, conclusions and open questions separate. Use the [image notes](skill/references/image-deconstruction.md) and [output specification](skill/references/output-spec.md) when reviewing assets.

Place a valid `cover.png` in the article folder. Save a copy of `wechat_draft_template.html` as `wechat_draft.html` and fill in the body. Use `article_preview_template.html` for browser review. Start in the directory where you ran the quick start.

```bash
cd articles/field-notes
npx --package=@ai-welopc/opc-content-factory@0.1.0 opc-content-factory push-draft --title "Field notes" --digest "Summary" --html-file ./wechat_draft.html --cover-image ./cover.png --out ./draft/payload.json
node -p "require('./draft/payload.json').dry_run"
node -p "require('./draft/payload.json').payload.articles[0].title"
```

Expect `true` followed by `Field notes`. Check the digest, inline images and cover. The preview uses `DRY_RUN_THUMB_MEDIA_ID` as a placeholder. A valid local payload does not guarantee acceptance by WeChat.

## Troubleshooting

**Only `raw.html` appeared?** Check `extract_error.json` and source availability. Use an authorized local copy when needed. Review image rights and availability separately from `images.json`.

**Missing output directory?** The parent directory of a payload file must exist. The initializer creates `draft/`. For a real draft, `--env-file` points to a private configuration matching the [example](skill/assets/scene-package/wechat_draft.env.example). Keep real settings, payloads and client materials out of Git.

---

Reproduce the demo from a checkout · [bin/opc-content-factory.js](bin/opc-content-factory.js)

```bash
node bin/opc-content-factory.js init field-notes --root ./articles
```
