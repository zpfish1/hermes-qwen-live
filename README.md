# Hermes Qwen Live

为 [Hermes Agent](https://github.com/NousResearch/hermes-agent) v1.1.2 增加百炼千问实时语音。支持独立的凭据输入框、语音打断和任务转交，保留原主模型及单次听写。个人维护的中文预览版。

**Windows 用户请先读下方安装步骤。** 这是源码补丁，尚未完成 Windows 实机验收。下载本仓库 ZIP 后解压并将含 setup.py 的目录命名为 QwenLive。若要在 Orca 调度多个智能体，请接着安装 [Orca 插件](https://github.com/zpfish1/orca-qwen-live)。

[下载预览包](https://github.com/zpfish1/hermes-qwen-live/releases/download/v0.1.0-beta.2/hermes-qwen-live.zip) · [MIT 许可](LICENSE) · [版本记录](CHANGELOG.md) · [音频调优](TUNING.md) · [隐私](SECURITY.md) · [上游声明](NOTICE.md)

## 1　准备独立工作目录

- 准备 Git for Windows、Python 3.12 x64（含 py 启动器）、PowerShell 7。需能访问 GitHub、Python 和 Node 依赖源。仓库自带的 activate.ps1 负责准备开发工具，锁定 pnpm 12.15.0，Node 需 26 或更高。缺原生编译工具时按具体报错安装 Visual Studio C++ Build Tools。
- 将原始 ZIP 完整解压到固定的短路径，例如 `C:\QwenLive`，确保该目录下直接有 setup.py。不要在压缩包里运行。先阅读脚本，关闭旧版 Hermes 窗口和托盘进程。若以前使用过 Hermes，先单独备份 Windows 的现有配置和凭据，切勿把备份放进分享包。
- 使用自己的阿里云百炼北京业务空间和普通按量付费 API Key。语音会发送麦克风音频、对话上下文及需播报的任务结果，可能另行计费。请先用无敏感资料的测试项目。不要把密钥发给别人，也不要在终端命令里输入密钥。

## 2　装入自定义设置页和语音后端

用普通用户打开 PowerShell 7，逐段执行，报错先停。第一段下载 [Hermes 官方仓库](https://github.com/NousResearch/hermes-agent) 指定版本，核对提交，应用补丁，创建独立 Python 环境。不会覆盖已安装的 Windows 程序。定制版与原版仍可能共用同一用户配置。

~~~powershell
Set-Location C:\QwenLive
git --version
py -3.12 --version
py -3.12 .\setup.py prepare
~~~

看到 Python ready 后安装桌面依赖。此步骤可能较慢。若系统限制脚本，先按本机组织策略核验脚本，不用修改全局执行策略或系统代理。

~~~powershell
Set-Location C:\QwenLive\hermes-src
. .\activate.ps1
pnpm install --frozen-lockfile
~~~

安装完成后另开一个 PowerShell 7 窗口，首次和以后都由此启动定制桌面，保留窗口直到退出应用。

~~~powershell
Set-Location C:\QwenLive
.\Start-Hermes.ps1
~~~

启动器通过开发模式加载新版界面和同一份 Python 后端。无需给 Windows 安装包签名。原来的开始菜单快捷方式仍打开旧版。若希望发布可安装的 MSIX，请先完成验收，再参考源码 apps/desktop/BUILDING.md 的 Windows 打包、后端载荷和签名流程。包内没有预编译安装程序。

## 3　填写千问语音凭据

1. 在百炼控制台选择华北 2（北京），在业务空间详情复制 Workspace ID。去密钥管理的「按量付费」区域，在同一业务空间创建普通 API Key。团队 Token Plan 继续给原主模型使用。
2. 定制 Hermes → 设置 → 语音，找到 Qwen Live。若未展开，先选通话类型 Qwen Audio 4 Live，使用可编辑密钥的本机配置。第一栏只填北京业务空间 ID，不填账号 UID、完整网址或模型名。第二栏填完整普通密钥，保留英文句点。点「保存千问语音密钥」。
3. 确认通话类型选中 Qwen Audio 4 Live。主聊天模型可保持原样。回到聊天，从声波按钮或麦克风菜单进入「语音对话」，确认引擎为 Qwen Live，开始通话。单次听写仍会串行发消息。
4. 先确认能听说，再试中途说「等一下」。接着请主模型只列出测试目录的文件名，在聊天中核对工具记录。显示就绪只代表本地识别到了凭据，真正接通才验证云端权限。

## 4　检查、排错与退出

- **缺设置页**　确认从 Start-Hermes.ps1 启动，旧桌面已完全退出。补丁基线为 `d8778557d325ba4ad5c7da02ec9717c7e7b72e66`。其他版本不要强行套用。
- **依赖下载中断**　若补丁已完整应用，可在包根目录执行 `py -3.12 .\setup.py deps` 重新装 Python 依赖。若克隆或补丁失败，另解压到新目录重试。前端安装失败只需在激活的仓库目录重试 pnpm 安装。
- **语音未就绪**　检查是否为同一默认配置档、北京空间和普通密钥。保存后重开面板。云端拒绝时核对模型开通范围、配额和网络。不要贴出密钥或带认证信息的日志。
- **无声音或断续**　检查 Windows 隐私和安全性 → 麦克风 → 允许桌面应用访问，设置默认录放设备。请看 [调优记录和复测](TUNING.md)。

关闭定制桌面和启动窗口即可换回原版，若需要恢复原设置请使用自己的备份。

## 开发者验证

在包根目录执行下列检查。只检查补丁和本机语音模块，不开麦和调用云端。

~~~powershell
git -C hermes-src apply --reverse --check ../hermes.patch
.\hermes-src\venv\Scripts\python.exe -B .\offline.py
~~~

在 macOS 已有 v1.1.2 的干净源码副本时，也可以先在该副本执行 git apply --check 后再应用本补丁，安装与上述相同的 Python 依赖，按上游 apps/desktop/README.md 启动开发版。不要在已有未备份改动的仓库里直接叠加。
