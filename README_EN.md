<h1 align="center"><img src="docs/readme/banner.svg" width="100%" alt="Content Factory"/></h1>

<p align="center"><a href="README.md">简体中文</a>　 /　 <b>English</b></p>

**Keep source notes, image prompts, HTML previews and WeChat draft files together for each article.**

[`@ai-welopc/opc-content-factory@0.1.0`](https://www.npmjs.com/package/@ai-welopc/opc-content-factory) · Node.js 18+ · Python 3 · [MIT](LICENSE) · [WelOPC](https://github.com/lowpoint01/welopc.com)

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



---

Reproduce the demo from a checkout · [bin/opc-content-factory.js](bin/opc-content-factory.js)

```bash
node bin/opc-content-factory.js init field-notes --root ./articles
```
