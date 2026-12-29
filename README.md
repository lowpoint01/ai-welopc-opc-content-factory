# OPC 内容工厂

公众号图文内容工厂，从文章素材到 HTML 审稿页与草稿导入文件。

[npm · @ai-welopc/opc-content-factory@0.1.0](https://www.npmjs.com/package/@ai-welopc/opc-content-factory) · [MIT](LICENSE) · [WelOPC](https://github.com/lowpoint01/welopc.com)

本仓库以 npm 公开发行版 `0.1.0` 为起点。运行环境为 Node.js 18 或更高版本。

这是 WelOPC 的 `opc-content-factory` 场景包，用于把公众号链接、文章截图、商品图、工作流 demo 或 AI 视频案例拆解成可发布的中文图文内容包。

默认输出 HTML 审稿页、公众号草稿箱导入文件、配图脚本、提示词模板、图片/媒体资源目录和草稿箱 API dry-run payload。

## 安装

平台安装口径：

```bash
npx @ai-welopc/cli add opc-content-factory
```

独立 npx 入口：

```bash
npx @ai-welopc/opc-content-factory init "女装带货 OPC 文章" --root ./articles
```

## 命令

创建标准文章工作区：

```bash
opc-content-factory init "女装带货 OPC 文章" --root ./articles
```

提取公众号文章：

```bash
opc-content-factory extract "https://mp.weixin.qq.com/s/..." --out ./articles/demo/source
```

生成公众号草稿箱 dry-run payload：

```bash
opc-content-factory push-draft --title "标题" --digest "摘要" --html-file ./wechat_draft.html --cover-image ./cover.png --out ./draft/wechat_draft_payload.json
```

查看打包后的 Skill 路径：

```bash
opc-content-factory skill-path
```

## 包含内容

- `skill/SKILL.md`：内容工厂工作流说明。
- `skill/references/`：公众号提取、图片反推、输出规范、内容方法论。
- `skill/scripts/`：工作区创建、公众号提取、草稿箱导入脚本。
- `skill/assets/scene-package/`：HTML 模板、草稿箱 env 示例、场景包清单。
- `package-manifest.json`：官网和安装器可读取的场景包元数据。

## 边界

这个包只负责内容生产、审稿和草稿箱准备；不自动发布、不群发、不输出密钥、Cookie、token 或后台敏感数据。
