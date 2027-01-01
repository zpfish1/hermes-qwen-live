# Hermes Qwen Live

给 [Hermes Agent v1.1.2](https://github.com/NousResearch/hermes-agent/tree/v1.1.2) 桌面端增加千问实时语音。可以边听边说、在回复中插话，也可以把工作交给原来的主模型。原有听写和聊天模型配置可保留。

**v0.1.0-beta.3** · [下载最新源码 ZIP](https://github.com/zpfish1/hermes-qwen-live/archive/refs/heads/main.zip) · [版本记录](CHANGELOG.md) · [Windows 安装](#windows) · [macOS 安装](#macos) · [已安装用户](#upgrade)

Windows 与 macOS 均已实机完成语音通话。本仓库提供源码补丁和启动脚本。下载后仍需准备 Hermes 源码和运行环境，压缩包里没有安装程序、账号或密钥。想在 Orca 里分配任务，请先完成这里的首次通话，再安装 [Orca 千问侧栏](https://github.com/zpfish1/orca-qwen-live)。

<a id="upgrade"></a>
## 已安装用户怎么更新

- 用 Git 克隆的用户在本仓库根目录运行 `git status --short`。有本地修改先备份或提交，工作区干净后运行 `git pull --ff-only`。下载 ZIP 的用户把新包解压到新目录，保留原目录供回退。
- **从 beta.2 升级**　语音补丁内容没有变化。已能正常通话的 Mac 可以继续使用。Windows 用户若已装好同一补丁和 Python 3.14 环境，可直接使用更新后的启动脚本。只有源码补丁、前端或依赖实际变化时才需要重新构建相应部分。
- `hermes-src` 是单独的上游源码目录。不要在它里面拉取本仓库，也不要对已打补丁的副本再次执行 `prepare`。换电脑要在新机器上单独保存凭据。

## 安装前

备份已有的 Hermes 配置，关闭旧版桌面和托盘窗口，等任务和通话结束后再操作网关。原版和定制版可以使用同一份本机配置。示例将两个项目并排放在 `QwenLive` 下，修改路径时请保持两边一致。

| 准备项 | Windows | macOS |
|---|---|---|
| 工作目录 | `C:\QwenLive\hermes-qwen-live` | `~/QwenLive/hermes-qwen-live` |
| 运行环境 | PowerShell 7、Git for Windows、Python 3.14 x64（含 py 启动器）、uv | 终端、Git、Xcode Command Line Tools、uv、Python 3.14 |
| 桌面工具 | Node.js 26、pnpm 12.15.0 | Node.js 26、pnpm 12.15.0 |

可直接用 Git 克隆本仓库，或把 ZIP 最内层含 `setup.py` 和 `hermes.patch` 的文件夹改名为 `hermes-qwen-live`。下载和安装依赖需要联网。

<a id="windows"></a>
## Windows

### 1. 准备独立副本

在 PowerShell 7 逐段执行。准备脚本检查上游提交，在 `hermes-src` 创建独立环境。优先使用 uv 和上游锁文件，未安装 uv 时使用 pip。

~~~powershell
Set-Location C:\QwenLive\hermes-qwen-live
git --version
py -3.14 --version
py -3.14 .\setup.py prepare
.\hermes-src\venv\Scripts\python.exe -B .\offline.py
~~~

### 2. 构建并启动

在上一步的窗口中继续。若没有可用的 Node 或 pnpm，可在 `hermes-src` 目录按上游说明执行 `. .\activate.ps1` 准备工具。

~~~powershell
Set-Location C:\QwenLive\hermes-qwen-live\hermes-src
node --version
pnpm --version
pnpm install --frozen-lockfile
Set-Location .\apps\desktop
pnpm run pack
Set-Location C:\QwenLive\hermes-qwen-live
.\Start-Hermes.ps1 -Packaged
~~~

以后从项目根目录执行最后一行，或建立以该目录为起点的 PowerShell 快捷方式。打包版仍需保留 `hermes-src` 和其中的 Python 环境。直接启动原来的开始菜单图标仍会打开原版。开发时可运行 `.\Start-Hermes.ps1`，保留终端直到退出。

### Windows 排错

- **只有原来的几个语音引擎**　旧网关可能仍在工作。确认没有其他用户、运行中的任务或通话依赖该网关，再在 `hermes-src` 中执行 `.\venv\Scripts\python.exe -m hermes_cli.main --profile default gateway restart --detach`。这是本次验证的本机默认网关用法。使用其他独立网关时先核对配置。待启动完成，重新进入语音页。
- **缺 Python 模块**　确认使用 3.14 x64。若补丁已经完整应用，在项目根目录执行 `py -3.14 .\setup.py deps`。旧虚拟环境版本不匹配时使用新目录，保留原副本。
- **没有声音**　检查 Windows 默认输入和输出设备、桌面应用麦克风权限，以及是否有另一个客户端正在通话。

<a id="macos"></a>
## macOS

已有运行正常的 Mac 可跳到[语音设置](#voice)。以下步骤供新安装使用，使用独立目录，不覆盖已有的 Hermes。打开终端，在本仓库根目录执行。任一步失败就先排查，尤其不要在提交不匹配时跳过检查。

~~~sh
cd "$HOME/QwenLive/hermes-qwen-live"
git clone --depth 1 --branch v1.1.2 https://github.com/NousResearch/hermes-agent.git hermes-src
(
  set -e
  cd hermes-src
  test "$(git rev-parse HEAD)" = d8778557d325ba4ad5c7da02ec9717c7e7b72e66
  git apply --check ../hermes.patch
  git apply ../hermes.patch
  UV_PROJECT_ENVIRONMENT="$PWD/venv" uv sync --frozen --no-dev --extra all --extra audio-io --python 3.14
  ./venv/bin/python -B ../offline.py
  pnpm install --frozen-lockfile
)
~~~

**首次和以后启动**　使用同一份源码与解释器。开发窗口运行时保留终端。

~~~sh
cd "$HOME/QwenLive/hermes-qwen-live/hermes-src"
export HERMES_DESKTOP_HERMES_ROOT="$PWD"
export HERMES_DESKTOP_PYTHON="$PWD/venv/bin/python"
export HERMES_DESKTOP_SKIP_PROTOCOL_REGISTRATION=1
export HERMES_DESKTOP_CDP_PORT=off
cd apps/desktop
pnpm run dev
~~~

### macOS 排错

- **构建失败**　检查 `xcode-select -p`、Node 版本和 pnpm 版本。依赖需在 `hermes-src` 根目录安装，启动命令在 `apps/desktop` 下执行。
- **无法录音**　检查「系统设置 → 隐私与安全性 → 麦克风」中实际发起录音的应用，以及「声音」中的输入设备。若提示找不到 PortAudio，先安装对应的系统音频库。
- **引擎未出现**　确认退出了旧版桌面、当前终端指向正确副本，并检查是否仍连接着原版网关。不要把 Windows 的可执行文件或虚拟环境复制到 Mac。

<a id="voice"></a>
## 两个平台共用的语音设置

1. 在定制桌面左侧点 **智能体 → 选择要使用的本机智能体 → 语音**。这一行可能写着「语音 Edge」。向下滚动到 **Qwen Live**。
2. 如果只看到「未添加」，返回该智能体详情，点右上角 **⋯ → 在新窗口中打开智能体**，在新窗口重进语音页。无需为此重启电脑。「设为默认智能体」只决定新对话的默认归属，已有对话和语音密钥不会自动迁移。
3. 在本机输入百炼北京业务空间 ID 和同一空间的普通按量付费 API Key，点「保存千问语音密钥」。不要填完整网址或账号 UID。Token Plan 可继续供主模型使用。语音按实际服务计费。
4. 把「通话类型」选为 **Qwen Audio 4 Live**。返回聊天，打开语音对话。先让它简短问候，再在回复时说「等一下」。能听见回复、可以接着提问，才算完成实际通话验证。

**隐私**　通话会将音频、相关对话上下文和需要播报的任务结果发往百炼。不要把密钥写进命令行、提交到 Git 或贴进问题报告。请先用无敏感信息的测试会话。

## 验证与回退

本轮在 Windows 实测了独立副本、桌面打包、网关切换、指定智能体保存凭据和实时通话。两组前端测试共 59 项通过。维护者在 Mac 和 Windows 上试用后确认核心语音体验一致。详细测试范围见[调优与复测](TUNING.md)。

回退时先结束通话和任务，退出定制桌面，若使用了定制网关也要切回原来的网关，再从原有入口启动。保留自己的配置备份。上游版本或构建方式有变化时，请先看[对应版本的桌面说明](https://github.com/NousResearch/hermes-agent/blob/v1.1.2/apps/desktop/README.md)。

[MIT 许可](LICENSE) · [上游声明](NOTICE.md) · [隐私与故障报告](SECURITY.md)
