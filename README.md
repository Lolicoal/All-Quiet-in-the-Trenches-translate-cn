# All Quiet in the Trenches 简体中文汉化补丁

非官方简体中文汉化补丁，适用于 **All Quiet in the Trenches v0.13.3（Steam build 25532018）**。

![汉化后的主菜单](docs/preview.png)

## 下载

- 补丁压缩包：[release/AllQuietZh_CN_v1.0.zip](release/AllQuietZh_CN_v1.0.zip)
- 解压后双击 `Install.bat`，脚本会自动寻找游戏目录并安装。

> 本补丁使用原 `English` 语言槽位来显示中文，因此安装后英文界面和英文剧情不再提供；德文 `Deutsch` 仍然保留。
> 游戏更新后补丁可能失效，需要重新安装适配新版本的补丁。

## 汉化内容

- 界面、菜单、属性、事件、物品、特质、历史介绍等 2,853 条 UI 文本。
- 230 个 Ink 剧情文件的英文文本分支，共 5,085 处文本。
- 运行时中文字体回退，使用 Noto Sans SC 动态生成汉字字形。
- 主菜单语言按钮 `English` 改为 `中文`；设置里的 `English / Englisch` 改为 `中文`。
- 德文 `Deutsch` 界面与德文剧情保留。
- 内部图片指令 `img: ...` 等标记不参与翻译，避免破坏剧情插图。

> 当前文本为机器翻译初版，尚未经过人工逐句校对。详见下方“已知问题”。

## 安装

1. 从本仓库下载 `release/AllQuietZh_CN_v1.0.zip` 并完整解压。
2. 退出游戏。
3. 双击 `Install.bat`。
   - 脚本会通过 Steam 注册表、`libraryfolders.vdf` 和常见 `SteamLibrary` 路径自动寻找游戏。
   - 找不到时会提示手动输入游戏根目录（包含 `All Quiet in the Trenches.exe`）。
4. 安装脚本会先把原版 `sharedassets0.assets` 和 `level3` 备份到：
   `游戏根目录\_汉化备份_原始文件\`
5. 启动游戏，在主菜单点击 `中文`，或在 `OPTIONS → Language` 中选择 `中文`。

也可以手动将压缩包内 `payload` 目录的内容按原结构复制到游戏根目录，但不会自动备份。

## 卸载

1. 退出游戏，双击 `Uninstall.bat`。
2. 脚本会从 `_汉化备份_原始文件` 恢复 `sharedassets0.assets` 和 `level3`，并删除汉化插件。
3. BepInEx 框架文件会保留。如需彻底清理，请手动删除：
   `BepInEx` 文件夹、`winhttp.dll`、`doorstop_config.ini`、`.doorstop_version`。
4. 如果没有备份文件，可在 Steam 中右键游戏 → 属性 → 已安装文件 → 验证游戏文件完整性。

## 已知问题

- 机器翻译初版，未人工逐句校对，可能出现误译、语气生硬、专有名词不统一等问题。
- 已对 `Unteroffizier`、`Leutnant`、`Feldintendant`、`Kaiser` 等少量德语称谓做统一处理，但其他历史名词仍可能保留机翻结果。
- 极少数带多行换行的长文本可能仍有漏翻或排版不理想。
- 中文字体在运行时动态生成，首次显示新汉字时可能有轻微卡顿。
- 补丁依赖 BepInEx 5.4.23.6；`winhttp.dll` 是常见游戏模组加载器，部分杀毒软件可能误报，请自行判断。
- 游戏更新后 `sharedassets0.assets` / `level3` 会被覆盖，需要重新安装新版补丁。
- 补丁不联网、不收集信息、不修改游戏存档。

## 仓库结构

```
release/AllQuietZh_CN_v1.0.zip    最终补丁压缩包（含 BepInEx、字体、已汉化资产和安装脚本）
docs/preview.png                  汉化后的主菜单截图
src/plugin/AllQuietZhPlugin.cs    中文字体回退插件源码
src/build/apply_patch.py          把翻译写回游戏资产的脚本
src/build/ui_translations.json    UI 文本索引（从游戏 Translation 资源提取）
src/build/trans_cache.json        英文原文 → 中文译文映射，可用于校对或改进
src/licenses/                     BepInEx 与 Noto Sans SC 的许可证
```

## 构建

参见 [src/README.md](src/README.md)。

大致流程：

1. 安装 Python 依赖 `UnityPy` 与 `TypeTreeGeneratorAPI`。
2. 运行 `src/build/apply_patch.py`，从原版游戏资产生成新的 `sharedassets0.assets` 与 `level3`。
3. 编译 `src/plugin/AllQuietZhPlugin.cs` 为 `AllQuietZh.dll`。
4. 将插件、`font.ttf`、BepInEx 运行时和新的数据文件按 `payload` 结构打包。

## 致谢

- 汉化文本：Google Translate 机器翻译初版，本仓库做格式占位符校验、术语统一与资产打包。
- 字体：[Noto Sans SC](https://fonts.google.com/noto/specimen/Noto+Sans+SC)，SIL Open Font License 1.1。
- 模组框架：[BepInEx](https://github.com/BepInEx/BepInEx) 5.4.23.6，LGPL-2.1。
- 游戏本体与原文版权归 **Totally Not Aliens** 所有。

## 声明

本仓库是非官方粉丝汉化项目，与游戏作者无关。补丁中的游戏资产文件仅用于让正版玩家获得中文体验，请支持正版游戏；请勿将本补丁或其中文本用于商业用途。如有侵权，请联系删除。
