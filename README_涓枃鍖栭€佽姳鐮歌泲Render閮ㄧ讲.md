# Townsquare 简体中文版 + 送花/砸蛋 + Render 部署

本工具适配 `bra1n/townsquare` 的 `develop` 分支（2.16.x）。它会在保留原项目主要功能的基础上完成：

- 中文界面、中文角色名、中文技能、中文夜间提示；
- 中文剧本名称、传奇角色、提示标记和相克规则；
- 玩家点击其他已占座玩家后显示 `🌹 送花`、`🥚 砸蛋`；
- 花或鸡蛋沿弧线飞向目标玩家；
- 同一房间的玩家与说书人同步看到动画；
- 服务端校验目标、互动类型和两秒冷却；
- 网页与 WebSocket 共同部署到一个 Render 免费域名。

官方角色翻译在安装时从以下仓库自动下载：

`ThePandemoniumInstitute/botc-translations/game/zh_Hans.json`

自定义剧本中自行编写的角色名称、技能和提示会保留 JSON 原本使用的语言。

---

## 一、你已经有 GitHub 仓库和 Codespace

### 1. 下载工具包

解压后取得两个文件：

```text
install_cn_reactions_render.py
install_render_reactions_core.py
```

把两个文件一起上传到项目根目录，也就是与 `package.json` 同一级。

正确结构：

```text
townsquare/
├── install_cn_reactions_render.py
├── install_render_reactions_core.py
├── package.json
├── package-lock.json
├── public/
├── server/
└── src/
```

### 2. 打开终端并确认位置

```bash
pwd
ls
```

必须能看到 `package.json`、`src`、`public` 和 `server`。

### 3. 运行安装器

```bash
python3 install_cn_reactions_render.py
```

安装器会自动下载中英文翻译文件，并在修改前创建两个备份目录：

```text
.cn-reactions-backup/
.reaction-backup/
```

安装成功后会显示翻译角色数量，并生成：

```text
CN_INSTALL_REPORT.json
render.yaml
.node-version
src/reactions.js
server/render-server.js
```

### 4. 安装依赖并构建

```bash
npm ci
npm run build
```

成功时会出现：

```text
DONE  Build complete.
```

### 5. 本地启动完整服务

```bash
npm start
```

正常会显示：

```text
Clocktower server listening on port 10000
```

在 Codespaces 下方打开 `PORTS`，找到 `10000`，点击 `Open in Browser`。

---

## 二、你只有 townsquare-develop.zip

### 1. 在 GitHub 创建空仓库

仓库名称示例：

```text
townsquare-cn-reactions
```

可以勾选 `Add a README file`，随后创建 Codespace。

### 2. 上传并解压源码

把 `townsquare-develop.zip` 上传到 Codespace 根目录，在终端运行：

```bash
mkdir -p /tmp/townsquare-source
unzip -q townsquare-develop.zip -d /tmp/townsquare-source
cp -a /tmp/townsquare-source/townsquare-develop/. .
rm -rf /tmp/townsquare-source townsquare-develop.zip
```

### 3. 上传工具包中的两个 Python 文件

确保它们与 `package.json` 位于同一级，然后执行：

```bash
python3 install_cn_reactions_render.py
npm ci
npm run build
npm start
```

---

## 三、多人测试

准备三个独立浏览器环境：

1. 普通窗口：说书人；
2. 无痕窗口：玩家 A；
3. 手机或另一个浏览器：玩家 B。

测试顺序：

1. 说书人创建房间；
2. A、B 打开玩家链接；
3. A、B 分别占座；
4. A 点击 B 的玩家姓名；
5. 菜单中应出现 `🌹 送花` 和 `🥚 砸蛋`；
6. 点击后，三个窗口应同步播放动画。

当前规则：

- 发送者和目标都必须已经占座；
- 无法给自己发送；
- 每两秒最多发送一次；
- 互动不写入游戏状态和存档；
- 服务重启后不会保留互动历史。

---

## 四、提交到 GitHub

停止本地服务器：

```text
Ctrl + C
```

执行：

```bash
git add .
git commit -m "add Chinese localization and player reactions"
git push origin main
```

如果你的分支是 `develop`，最后一条改为：

```bash
git push origin develop
```

---

## 五、部署到 Render

1. 登录 Render；
2. 点击 `New`；
3. 选择 `Blueprint`；
4. 连接你的 GitHub 仓库；
5. 选择包含修改代码的分支；
6. Blueprint 文件保持 `render.yaml`；
7. 创建资源并等待状态变为 `Live`。

配置文件已经设置：

```text
Build Command: npm ci && npm run build
Start Command: npm start
Health Check: /healthz
Plan: Free
```

部署成功后会得到类似地址：

```text
https://clocktower-cn-reactions.onrender.com
```

访问：

```text
https://你的域名.onrender.com/healthz
```

看到 `ok` 说明服务端正常。

---

## 六、常见错误

### 无法下载翻译文件

先确认 Codespace 能访问 GitHub。也可以手动下载：

```bash
mkdir -p translations-offline
curl -L https://raw.githubusercontent.com/ThePandemoniumInstitute/botc-translations/main/game/en.json -o translations-offline/en.json
curl -L https://raw.githubusercontent.com/ThePandemoniumInstitute/botc-translations/main/game/zh_Hans.json -o translations-offline/zh_Hans.json
python3 install_cn_reactions_render.py --offline-dir translations-offline
```

### `当前目录不是完整的 townsquare 项目根目录`

运行：

```bash
pwd
ls
```

确认当前目录中有：

```text
package.json
src
public
server
```

### `npm ERR!`

复制从第一条 `npm ERR!` 到日志末尾的完整内容进行排查。

### 页面可以打开，房间无法连接

检查：

```text
/healthz 是否返回 ok
Render 服务状态是否为 Live
浏览器是否打开最新 Render 域名
```

### Render 免费服务首次打开较慢

免费实例空闲后会休眠。首次访问需要等待服务唤醒，进入房间后 WebSocket 活动会维持服务运行。

---

## 七、更新翻译

以后官方翻译更新时，可以删除缓存并重新运行：

```bash
rm -rf .botc-translation-cache
python3 install_cn_reactions_render.py --refresh
```

安装器具有基础的重复运行保护。更新前仍建议先提交一次 Git，便于回退。
