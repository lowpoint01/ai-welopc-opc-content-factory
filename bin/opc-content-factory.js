#!/usr/bin/env node

import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import path from "node:path";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const packageRoot = path.resolve(__dirname, "..");
const skillRoot = path.join(packageRoot, "skill");

const HELP = `OPC 内容工厂

用法：
  opc-content-factory init "文章标题" --root ./articles
  opc-content-factory extract "https://mp.weixin.qq.com/s/..." --out ./articles/demo/source
  opc-content-factory push-draft --title "标题" --digest "摘要" --html-file ./wechat_draft.html --cover-image ./cover.png --out ./draft/wechat_draft_payload.json
  opc-content-factory skill-path

推荐平台安装：
  npx @ai-welopc/cli add opc-content-factory

独立运行：
  npx @ai-welopc/opc-content-factory init "女装带货 OPC 文章" --root ./articles
`;

function runPython(scriptName, args) {
  const scriptPath = path.join(skillRoot, "scripts", scriptName);
  const candidates = process.platform === "win32" ? ["python", "py"] : ["python3", "python"];
  let lastError = "";

  for (const executable of candidates) {
    const result = spawnSync(executable, [scriptPath, ...args], {
      stdio: "inherit",
      shell: false,
    });
    if (result.error) {
      lastError = result.error.message;
      continue;
    }
    process.exit(result.status ?? 0);
  }

  console.error(`未找到可用 Python 运行时，无法执行 ${scriptName}。${lastError}`);
  process.exit(1);
}

const argv = process.argv.slice(2);
const command = argv[0];

if (!command || command === "--help" || command === "-h" || command === "help") {
  console.log(HELP);
  process.exit(0);
}

if (command === "skill-path") {
  console.log(skillRoot);
  process.exit(0);
}

if (command === "init") {
  runPython("create_article_workspace.py", argv.slice(1));
}

if (command === "extract") {
  runPython("extract_mp_article.py", argv.slice(1));
}

if (command === "push-draft") {
  runPython("push_wechat_draft.py", argv.slice(1));
}

console.error(`未知命令：${command}`);
console.error(HELP);
process.exit(1);
