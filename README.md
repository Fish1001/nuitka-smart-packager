# Nuitka 智能打包

Nuitka 智能打包是一个 Windows 图形化打包助手，用来把 Python 脚本打包成独立的 `.exe` 程序。它把环境准备、依赖分析、Nuitka 参数生成、离线资源复用和进度日志集中到一个 PyQt5 界面里，适合不想手写复杂命令的桌面工具作者。

![运行界面](运行界面.png)

## 适合谁

- 需要把 `.py` 或 `.pyw` 脚本交付成 Windows 可执行文件的用户。
- 项目依赖较多，希望自动扫描 `import`、`requirements.txt` 或 `pyproject.toml` 的用户。
- 需要离线或弱网打包环境，希望复用本地 Python、Nuitka、MinGW、UPX 和 wheel 缓存的用户。
- 需要可视化日志、进度提示、错误诊断和常用优化开关的用户。

## 核心能力

- 自动检测系统 Python；未找到可用 Python 时，可从 `plugins` 目录里的本地安装包部署。
- 自动准备本地 Nuitka、MinGW、CCache、UPX 等构建工具，并优先复用本地资源。
- 通过 AST 扫描主脚本依赖，可选递归扫描项目文件，并解析 `requirements.txt` 与 `pyproject.toml`。
- 内置常见模块到 pip 包名的映射，例如 `PIL -> Pillow`、`cv2 -> opencv-python`、`win32api -> pywin32`。
- 优先从 `plugins/offline_pkgs` 安装本地 wheel，缺失时测速并尝试阿里源、中科大源等镜像。
- 自动生成 Nuitka `--standalone --onefile` 构建命令，支持隐藏控制台、LTO、UPX、Anti-Bloat、手动包含/排除模块、附加文件和程序图标。
- 深度探测模式会短暂试运行脚本，收集运行期加载的第三方模块，并尝试补齐隐藏依赖。
- 对 PyQt5 Widgets 项目提供可选 Qt 瘦身检查，减少无用 Qt 组件进入打包结果。
- 支持编译缓存复用、磁盘空间预检查、编译进度估算和常见错误的人话提示。

## 下载方式

推荐从 GitHub Release 下载完整压缩包。Release 包内包含：

- `Nuitka智能打包.pyw`
- `plugins/` 离线资源目录
- `LOGO.png`
- `运行界面.png`
- `README.md`
- `requirements.txt`

主分支保留源码、说明和展示图；较大的离线二进制资源通过 Release 分发，避免仓库文件列表过重。

## 从源码运行

环境要求：

- Windows 10/11
- Python 3.10 或更新版本

安装依赖：

```powershell
python -m pip install -r requirements.txt
```

运行：

```powershell
python "Nuitka智能打包.pyw"
```

如果要使用离线打包能力，请把 Release 包里的 `plugins` 目录放在 `Nuitka智能打包.pyw` 同级目录。

## 基本使用

1. 选择或拖入要打包的 Python 脚本。
2. 按需选择图标和外部资源文件。
3. 根据项目情况勾选 UPX、隐控制台、LTO、Anti-Bloat、递归扫描、保留环境等选项。
4. 如有特殊依赖，在“导入模块”里填写模块名或 `模块=安装包名` 映射。
5. 点击“执行”，等待日志显示依赖安装、深度探测和 Nuitka 编译进度。
6. 打包成功后，到日志提示的位置获取生成的 `.exe`。

## 离线资源版本

当前本地包内资源版本：

- Python 3.10.11
- Nuitka 2.8.10
- MinGW GCC 13.2.0
- UPX 5.0.2

## 注意事项

- 生成 `.exe` 可能需要较长时间，LTO、UPX 和大型依赖会明显增加编译耗时。
- UPX 压缩可能降低体积，但也可能增加杀毒软件误报概率。
- Qt 瘦身仅适用于纯 PyQt5 Widgets 程序；如果项目使用 QtNetwork、QtSvg、QtMultimedia、QML 等能力，请不要启用。
- 深度探测会短暂运行目标脚本，请不要在探测窗口出现时操作目标程序。
- 本仓库暂未声明开源许可证，使用和分发前请先确认授权范围。
