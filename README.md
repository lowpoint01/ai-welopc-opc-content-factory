<h1 align="center"><img src="docs/readme/banner.svg" width="100%" alt="Content Factory"/></h1>

<p align="center"><b>简体中文</b>　 /　 <a href="README_EN.md">English</a></p>

**从一份选题笔记出发，把素材、配图提示、HTML 审稿页和公众号草稿放在同一个工作区。**

[`@ai-welopc/opc-content-factory@0.1.0`](https://www.npmjs.com/package/@ai-welopc/opc-content-factory) · Node.js 18+ · Python 3 · [MIT](LICENSE) · [WelOPC](https://github.com/lowpoint01/welopc.com)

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



---

从源码复现演示 · [bin/opc-content-factory.js](bin/opc-content-factory.js)

```bash
node bin/opc-content-factory.js init field-notes --root ./articles
```
