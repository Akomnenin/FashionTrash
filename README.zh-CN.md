# FashionTrash

> 一些实用插件与小工具集合（大多由 AI 协作打造）。

<p align="center">
  <a href="./README.md">English</a> ·
  <strong>简体中文</strong> ·
  <a href="./README.ja.md">日本語</a> ·
  <a href="./README.ko.md">한국어</a>
</p>

---

## 精选项目：Antigravity 模型额度监控插件（`model_quota_agy/`）

专为 **Google Antigravity** 打造的两款轻量级本地插件，实时显示各模型组（Gemini、Claude / GPT）的 **5 小时限额** 与 **每周限额** 剩余比例及重置倒计时。数据完全来自官方命令行 `agy usage --json`，不探测未公开接口、不上传任何隐私数据。

> 详细文档：[English](./model_quota_agy/README.md) · [**简体中文**](./model_quota_agy/README.zh-CN.md) · [日本語](./model_quota_agy/README.ja.md) · [한국어](./model_quota_agy/README.ko.md)

| 插件名称 | 目录路径 | 形态 | 适用场景 |
| :--- | :--- | :--- | :--- |
| **Model Quota Panel** | [`model_quota_agy/model-quota-panel`](./model_quota_agy/model-quota-panel) | Antigravity 原生 MCP App（右侧辅助栏 `+` 菜单 & 左侧导航栏） | 直接在 Antigravity 界面内查看所有模型额度，自动适配亮/暗主题；服务端与前端均已单文件预打包，无需 `npm install` |
| **Model Quota Orb** | [`model_quota_agy/model-quota-orb`](./model_quota_agy/model-quota-orb) | 桌面常驻置顶双环悬浮球 + Antigravity Skill | 无需切标签页随时一眼看水位；鼠标悬浮显示精确剩余 `%` 与每秒跳动的重置倒计时；单击展开全部模型详情 |

### 快速安装

**前置条件**：先安装并登录官方 [Antigravity CLI（`agy` v1.5.22+）](https://antigravity.google/docs/getting-started)，确认在终端执行 `agy usage --json` 能正常返回额度信息。

```bash
git clone https://github.com/Akomnenin/FashionTrash.git

# 方案 1：安装 Antigravity 内置侧边栏面板（需 Node.js 18+）
agy plugin install ./FashionTrash/model_quota_agy/model-quota-panel

# 方案 2：安装独立桌面置顶悬浮球插件（需 Python 3.10+ 与 Pillow）
pip install -r ./FashionTrash/model_quota_agy/model-quota-orb/scripts/requirements.txt
agy plugin install ./FashionTrash/model_quota_agy/model-quota-orb
```

> **不想用 Git？** 可直接前往 [GitHub Releases](https://github.com/Akomnenin/FashionTrash/releases) 下载对应的 `.zip` 压缩包，解压到 `~/.gemini/config/plugins/`（Windows 为 `%USERPROFILE%\.gemini\config\plugins\`），Antigravity 会自动发现并加载。

### 隐私与合规说明
- **100% 本地运行**，不向任何第三方服务器发送数据。
- **仅调用官方公开命令 `agy usage --json`**，不探测未公开内部端口，不抓取任何凭证或 Token。
- 两款插件均已通过官方 `agy plugin validate --strict` 严格校验（0 错误、0 警告）。
