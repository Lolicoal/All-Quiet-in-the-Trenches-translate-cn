# 构建说明

## 依赖

- Python 3.10+
- `pip install UnityPy TypeTreeGeneratorAPI`
- 编译插件：.NET Framework `csc.exe`（Windows 自带）或其他 C# 编译器
- 原版游戏 `All Quiet in the Trenches_Data`（需要其中的 `Managed`、`sharedassets0.assets`、`level3`）

## 1. 生成汉化后的游戏数据

`src/build/` 下需要以下文件：

- `apply_patch.py`
- `trans_cache.json`：英文原文 → 中文译文
- `ui_translations.json`：Translation 资源索引（从原版游戏提取）

设置环境变量后运行：

```powershell
$env:ALLQUIET_GAME = "G:\SteamLibrary\steamapps\common\All Quiet in the Trenches"
$env:ALLQUIET_OUT  = "D:\build\out"
python src/build/apply_patch.py
```

输出目录中会生成新的 `sharedassets0.assets` 和 `level3`。把它们放入 `payload/All Quiet in the Trenches_Data/` 即可。

脚本会：

- 修改 2,853 条 UI Translation 的英文槽位（保留德文槽位）。
- 修改 230 个 Ink 剧情文件 `ENGLISH` 分支中的 5,085 处显示文本。
- 跳过 `#` 开头的 Ink 标签和 `img: ...` 这类内部图片指令。
- 把主菜单语言按钮和设置下拉框的 `English` 显示文本改为 `中文`。

## 2. 编译字体插件

`src/plugin/AllQuietZhPlugin.cs` 是 BepInEx 插件源码。它只负责：

- 用 `Font(ttfPath)` 从随补丁附带的 `font.ttf` 创建动态字体；
- 用 `TMP_FontAsset.CreateFontAsset(...)` 生成动态 TMP 字体；
- 把该字体加入 `TMP_Settings.fallbackFontAssets` 以及当前所有 TMP 字体资产的回退列表。

编译时可参考以下引用（路径按本机调整）：

```powershell
csc /target:library /platform:x64 /out:AllQuietZh.dll ^
  /reference:BepInEx.dll ^
  /reference:0Harmony.dll ^
  /reference:netstandard.dll ^
  /reference:UnityEngine.dll ^
  /reference:UnityEngine.CoreModule.dll ^
  /reference:UnityEngine.TextCoreFontEngineModule.dll ^
  /reference:UnityEngine.TextRenderingModule.dll ^
  /reference:UnityEngine.UI.dll ^
  /reference:UnityEngine.UIModule.dll ^
  /reference:Unity.TextMeshPro.dll ^
  /reference:UnityEngine.IMGUIModule.dll ^
  AllQuietZhPlugin.cs
```

## 3. 打包

`payload/` 的结构：

```
payload/
  winhttp.dll
  doorstop_config.ini
  .doorstop_version
  BepInEx/core/*
  BepInEx/plugins/AllQuietZh/AllQuietZh.dll
  BepInEx/plugins/AllQuietZh/font.ttf
  BepInEx/plugins/AllQuietZh/OFL.txt
  All Quiet in the Trenches_Data/sharedassets0.assets
  All Quiet in the Trenches_Data/level3
```

把 `payload/`、`Install.bat`、`Uninstall.bat`、`install.ps1`、`uninstall.ps1` 和 `README.txt` 一起压缩成发布包。

## 修改翻译

`trans_cache.json` 是 UTF-8 JSON，键为英文原文，值为中文译文。修改后重新运行 `apply_patch.py` 即可重新生成数据文件。格式占位符（如 `{0}`、`{1}`）必须保留；带 `PLURAL(...)` 的字符串需要在 `apply_patch.py` 的 `overrides` 中处理。
