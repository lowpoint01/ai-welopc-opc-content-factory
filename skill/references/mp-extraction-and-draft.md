# 公众号提取与草稿箱接口

## 公众号链接提取逻辑

收到 `mp.weixin.qq.com/s/...` 或 `mp.weixin.qq.com/s?...` 链接时，先自动提取，不要默认要求用户补截图。

```powershell
python "./skill\scripts\extract_mp_article.py" `
  "https://mp.weixin.qq.com/s/..." `
  --out ".\article\source"
```

脚本输出：

```text
source/raw.html        原始页面
source/article.html    #js_content 正文 HTML
source/article.txt     正文纯文本
source/images.json     正文图片 URL 列表
source/metadata.json   标题、摘要、作者、封面、字数、图片数
```

解析字段：

- `#js_content`：正文主体。
- `msg_title`：文章标题。
- `msg_desc`：分享摘要。
- `msg_cdn_url`：封面图。
- `nickname`：账号名。
- `ct`：发布时间戳。
- `img[data-src]` / `img[src]`：正文图片。

如果脚本失败，不要直接说提取不了。必须保留：

- HTTP 状态码。
- 错误 JSON。
- `source/raw.html` 或 `source/extract_error.json`。
- 下一步建议：浏览器态提取、Cookie、截图 OCR 或用户补图。

## 草稿箱一键导入逻辑

“一键导入”实际分两步：先 dry-run 生成请求预览，再在用户填好密钥并确认后执行。脚本只创建草稿，不发布、不群发。

需要环境变量或 env 文件：

```text
WECHAT_APPID=
WECHAT_SECRET=
WECHAT_AUTHOR=
```

推荐把 `assets/scene-package/wechat_draft.env.example` 复制为文章目录下的 `draft/wechat_draft.env`，用户只填值。不要把 `WECHAT_SECRET` 写进文章、日志或最终回复。

dry-run：

```powershell
python "./skill\scripts\push_wechat_draft.py" `
  --title "文章标题" `
  --digest "分享摘要" `
  --html-file ".\article\wechat_draft.html" `
  --cover-image ".\article\images\cover.png" `
  --env-file ".\article\draft\wechat_draft.env" `
  --out ".\article\draft\wechat_draft_payload.json"
```

真实创建草稿：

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

接口步骤：

1. 用 `WECHAT_APPID` 和 `WECHAT_SECRET` 获取 `access_token`。
2. 上传正文里的本地图片到图文图片接口，替换为返回的图片 URL。
3. 上传封面图为永久 `thumb` 素材，得到 `thumb_media_id`。
4. 调用草稿箱新增接口创建草稿，返回草稿 `media_id`。

常见错误：

- `40013`：appid 无效。
- `40001`：secret 或 token 无效。
- `40164` / `40165`：IP 白名单问题。
- `40007`：封面 `thumb_media_id` 无效。
- `48001`：账号没有接口权限。
