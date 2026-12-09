# Astrona

![Astrona · MUSIC & UNIVERSE](Astrona-poster.png)

> **MUSIC & UNIVERSE** · 聆听宇宙的回响

面向 Windows 的桌面音乐与有声书播放器。Plex、Subsonic / Navidrome、Audiobookshelf、哔哩哔哩、LX 音源与本地文件，可以进同一个播放队列。

---

## 下载

| 版本 | 安装包 | 大小 | SHA-256（前 16 位） |
| --- | --- | --- | --- |
| **0.3.0**（最新） | [Astrona-0.3.0-Setup.exe](../../releases/download/v0.3.0/Astrona-0.3.0-Setup.exe) | 120.6 MB | `7D91D531A7E66EBB` |

所有历史版本见 [Releases](../../releases)。

**系统要求**：Windows 10 1809 及以上，x64。安装到 `Program Files`，需要管理员权限。

### 安装提示

安装包暂未配置代码签名。首次运行时 Windows SmartScreen 会提示「Windows 已保护你的电脑」，点 **更多信息 → 仍要运行** 即可，发布者为「银河探长」。

### 校验下载完整性

```powershell
Get-FileHash .\Astrona-0.3.0-Setup.exe -Algorithm SHA256
# 期望值
# 7D91D531A7E66EBB8F8C480569B60D4D8ACBF4DB917E79C9F281CDDBB5A7DEBC
```

---

## 能做什么

**一个队列，五类音源**

- **Plex**：接自己的媒体服务器，播放私有音乐库里的专辑与无损音频
- **Subsonic**：兼容标准 Subsonic / OpenSubsonic，含极空间 NAS 的极音乐库
- **Audiobookshelf**：同步书库、章节与云端播放进度，当有声书听
- **哔哩哔哩**：视频、收藏夹、分集视频都可以当音频 / 有声书章节播放，支持扫码登录与 Cookie 导入
- **LX 音源**：兼容 LX Music v2 自定义源脚本（`.js` / `.json` 合集 / 在线链接 / 粘贴代码）
- **本地文件**：扫描目录、读标签、拖拽导入

**播放与界面**

- 白色画布 + 细边框的克制桌面音乐库，另附深色毛玻璃主题；九套配色、八色强调色
- 全屏「现在就听」、动态封面、桌面歌词、迷你播放器、睡眠定时、同步歌词与偏移
- 播放队列与断点续播、收藏、播放历史、可拖动排序的自建歌单
- 10 段均衡器与音量均衡、离线下载队列、系统托盘与全局媒体键
- 「回响」听歌统计，以及支持专注 / 冥想 / 呼吸 / 睡眠的「静心」空间

**数据**

- 本地 SQLite 为主存储，JSON 兜底备份
- 设置、歌单、收藏、统计可经本地文件或 WebDAV 同步，备份文件名统一 `Astrona.json`
- 兼容旧版「宇宙音乐」（OpAmpHarmony）与「澄听」的备份文件

> Astrona 本身不提供任何音频内容。Plex / Audiobookshelf 需自备服务器；哔哩哔哩与在线音乐平台的内容版权归各平台所有；LX 音源由使用者自行导入并对其来源负责。

---

## 更新日志

每个版本的改动写在对应的 [Release](../../releases) 里，安装包与校验值一并附上。

## 反馈

在 [Issues](../../issues) 提交，请带上：

- Windows 版本与 Astrona 版本（设置 → 关于）
- 复现步骤，以及涉及的功能与音源类型
- `%APPDATA%\Astrona\logs` 里对应的日志片段

## 链接

- 版本下载与更新日志：[Releases](../../releases)
- 问题反馈：[Issues](../../issues)
