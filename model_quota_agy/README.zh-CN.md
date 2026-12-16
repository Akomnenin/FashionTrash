# Antigravity 模型额度监控插件集（`model_quota_agy`）

<p align="center">
  <a href="./README.md">English</a> ·
  <strong>简体中文</strong> ·
  <a href="./README.ja.md">日本語</a> ·
  <a href="./README.ko.md">한국어</a>
</p>

本目录包含两款独立、**100% 本地运行**的 Google Antigravity 模型额度监控插件，统一调用官方公开命令 `agy usage --json` 获取各模型组的 **5 小时限额**、**每周限额** 与重置时间，并支持每秒本地实时倒计时。

---

## 一、两款插件对比与选择

| 维度 | `model-quota-panel`（内置侧边栏面板） | `model-quota-orb`（桌面置顶悬浮球） |
| :--- | :--- | :--- |
| **显示位置** | Antigravity UI 内（右侧辅助栏 `+` 菜单 & 左侧导航栏） | 桌面任意位置始终置顶（可拖到左侧栏左下角常驻） |
| **视觉形态** | 概览 KPI + 分组进度条（自动同步亮/暗主题） | 4× 超采样抗锯齿双环圆球（外环 5 小时，内环每周） |
| **交互方式** | 在面板内刷新、切换低频自动刷新 | **悬浮**看精确 `%` 与重置倒计时；**单击**展开全部模型详情；**右键**菜单切换主显组/置顶/退出 |
| **运行依赖** | Node.js 18+（已预打包单文件，无需 `npm install`） | Python 3.10+（内置 `tkinter`）与 `Pillow` |
| **官方 CLI 依赖** | `agy` v1.5.22+（`agy usage --json`） | `agy` v1.5.22+（`agy usage --json`） |

---

## 二、安装与使用步骤

### 第 0 步：安装并登录官方 `agy` CLI（两款均需此前提）

- **Windows（PowerShell）**：
  ```powershell
  irm https://antigravity.google/cli/install.ps1 | iex
  ```
- **macOS / Linux**：
  ```bash
  curl -fsSL https://antigravity.google/cli/install.sh | bash
  ```

重开终端后运行 `agy` 完成账号登录，再执行下面命令确认能正常输出 JSON：
```bash
agy usage --json
```
> 注：`agy usage` 适用于账号订阅计划，纯 Gemini API Key 模式不支持该命令。

### 方案 A：安装 `model-quota-panel`（Antigravity 内置侧边栏版）

```bash
git clone https://github.com/Akomnenin/FashionTrash.git
agy plugin install ./FashionTrash/model_quota_agy/model-quota-panel
```

- **免 Git 安装**：到 [GitHub Releases](https://github.com/Akomnenin/FashionTrash/releases) 下载 `model-quota-panel-v1.0.0.zip`，将里面的 `model-quota-panel` 文件夹解压至 `~/.gemini/config/plugins/`（Windows 为 `%USERPROFILE%\.gemini\config\plugins\`）。
- **打开方式**：点击 Antigravity 右侧辅助栏顶部的 **`+`** → **Model Quota**，或点击左侧导航栏中的 **Model Quota**。

### 方案 B：安装 `model-quota-orb`（独立桌面置顶悬浮球版）

```bash
git clone https://github.com/Akomnenin/FashionTrash.git
pip install -r ./FashionTrash/model_quota_agy/model-quota-orb/scripts/requirements.txt
agy plugin install ./FashionTrash/model_quota_agy/model-quota-orb
```

- **免 Git 安装**：到 [GitHub Releases](https://github.com/Akomnenin/FashionTrash/releases) 下载 `model-quota-orb-v1.0.0.zip`，先 `pip install Pillow`，解压到 `~/.gemini/config/plugins/model-quota-orb/`，或直接运行 `python scripts/launch_widget.py` 启动。
- **使用说明**：
  - 在 Antigravity 对话中直接说“启动模型额度悬浮球”（或运行 `python scripts/launch_widget.py`）。
  - **左键拖动**：自由摆放位置并自动保存。
  - **鼠标悬浮**：弹出浮层显示当前主力模型组精确到 1 位小数的剩余 `%` 与每秒实时跳动的重置倒计时。
  - **左键单击**：展开所有模型组详细面板，可一键切换“设为主显”、手动刷新、设置自动刷新周期（`关 / 2分 / 5分 / 10分`，默认 `5分`）。
  - **右键点击**：快速菜单（刷新 / 切换圆环主显模型组 / 开关始终置顶 / 退出挂件）。

---

## 三、安装前远程校验与常见问题

在安装前，可直接用官方校验命令验证本仓库的两个插件：
```bash
agy plugin validate https://github.com/Akomnenin/FashionTrash/tree/main/model_quota_agy/model-quota-panel --strict
agy plugin validate https://github.com/Akomnenin/FashionTrash/tree/main/model_quota_agy/model-quota-orb --strict
```

- **自定义 `agy` 路径**：若 `agy` 不在默认位置或 `PATH` 中，可设置环境变量 `AGY_BIN=/你的路径/agy`。
- **防高频轮询说明**：重置倒计时完全在本地每秒刷新、零网络开销；建议保持默认 5 分钟自动刷新，避免触发频率限制。
