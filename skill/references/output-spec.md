# 交付规范

## 标准目录

每篇文章创建一个独立文件夹：

```text
articles/<slug>/
├── source/
│   ├── raw.html
│   ├── article.html
│   ├── article.txt
│   ├── images.json
│   └── metadata.json
├── article_preview.html
├── wechat_draft.html
├── article.md                  # 可选，只作辅助源文件
├── images/
├── media/
├── prompts/
│   └── article_image_prompts.md
├── draft/
│   ├── wechat_draft.env        # 用户自行填入，不提交密钥
│   ├── wechat_draft.env.example
│   ├── wechat_draft_payload.json
│   └── wechat_draft_result.json
└── review-screenshot.png       # 可选浏览器截图
```

## HTML 主交付

HTML 始终是主交付，不以用户是否明确说明为条件。每次输出至少准备：

- `article_preview.html`：本地审稿版，用来让用户直接看图文、音频、视频、折叠提示词和脚本。
- `wechat_draft.html`：公众号草稿箱版，用来进入接口导入链路。

`article_preview.html` 可以使用本地相对路径、页面级 CSS、`<audio>` / `<video>` 控件和 `<details>` 折叠区。正文排版按移动端阅读优化，图文要能直接检查效果。

`wechat_draft.html` 要按公众号编辑器友好的结构输出：

- 使用简单 HTML 标签和行内样式。
- 不依赖外部 JS、外部 CSS、字体 CDN 或运行时脚本。
- 图片使用 `<img>`，本地 `src` 在调用草稿箱脚本时由图文图片上传接口替换为返回 URL。
- 视频、音频样例可在本地审稿页展示；草稿箱正文里优先放封面图、说明、外链或占位说明，避免把本地媒体控件当成最终发布形态。
- 长提示词可做折叠区或“提示词模板”章节，但不要把密钥、Cookie、token 写进正文。

## 公众号草稿箱接口

导入公众号草稿箱前先跑 dry-run：

```powershell
python "./skill\scripts\push_wechat_draft.py" `
  --title "文章标题" `
  --digest "分享摘要" `
  --html-file ".\article\wechat_draft.html" `
  --cover-image ".\article\images\cover.png" `
  --env-file ".\article\draft\wechat_draft.env" `
  --out ".\article\draft\wechat_draft_payload.json"
```

用户填好 `WECHAT_APPID`、`WECHAT_SECRET` 后，且明确要创建草稿时，再执行：

```powershell
python "./skill\scripts\push_wechat_draft.py" `
  --title "文章标题" `
  --digest "分享摘要" `
  --html-file ".\article\wechat_draft.html" `
  --cover-image ".\article\images\cover.png" `
  --env-file ".\article\draft\wechat_draft.env" `
  --out ".\article\draft\wechat_draft_result.json" `
  --execute
```

接口边界只到“草稿箱”：不自动群发、不发布、不定时发布。

## QA 清单

最终回复前检查：

- `article_preview.html` 和 `wechat_draft.html` 都存在。
- 所有本地 `src` / `href` 路径都存在。
- `wechat_draft.html` 没有外链脚本、外链 CSS、泄露密钥或平台 Cookie。
- 需要导入草稿箱时，先运行 dry-run 并检查 `draft/wechat_draft_payload.json`。
- 生成图片已复制到文章目录，不只留在默认生图输出目录。
- 包含视频或音频时，用 `ffprobe` 检查媒体文件。
- 搜索用户要求避免的品牌残留、平台名、水印文字。
- 可用 Browser / Playwright 时，通过本地服务打开页面并截图检查。
- 最终回复提供审稿 URL 和关键文件路径。

## 标题模式

标题要有冲突感和明确收益：

- `别再赌一键成片：一张商品图，怎么拆成一条女装带货 AI 流水线`
- `女装带货视频为什么越做越慢？问题不在模型，在你的流程`
- `从商品图到试穿视频：一个人怎么搭一套可复用 OPC 内容工厂`

避免空泛标题：

- `AI 赋能女装带货`
- `女装视频生成全流程`
- `如何使用 AI 做电商内容`
