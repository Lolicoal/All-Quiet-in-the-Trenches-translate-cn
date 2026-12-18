using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Runtime.InteropServices;
using BepInEx;
using BepInEx.Logging;
using TMPro;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TextCore.LowLevel;
using UnityEngine.UI;

namespace AllQuietZh
{
    [BepInPlugin("com.deepseek.allquietzh", "All Quiet in the Trenches - Chinese", "1.0.0")]
    public class AllQuietZhPlugin : BaseUnityPlugin
    {
        internal static ManualLogSource Log;
        private static TMP_FontAsset _zhFont;
        private static Font _osFont;
        private static bool _fontReady;

        [DllImport("gdi32.dll", CharSet = CharSet.Unicode)]
        private static extern int AddFontResourceEx(string lpszFilename, uint fl, IntPtr pdv);

        private void Awake()
        {
            Log = Logger;
            Log.LogInfo("AllQuietZh plugin loaded, preparing Chinese font fallback.");
            SceneManager.sceneLoaded += OnSceneLoaded;
            InstallFont();
        }

        private IEnumerator Start()
        {
            for (int i = 0; i < 5 && !_fontReady; i++)
            {
                yield return new WaitForSecondsRealtime(2f);
                InstallFont();
            }
        }

        private void OnSceneLoaded(Scene scene, LoadSceneMode mode)
        {
            InstallFont();
        }

        private static void InstallFont()
        {
            try
            {
                if (!_fontReady)
                {
                    string dir = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location);
                    string ttf = Path.Combine(dir, "font.ttf");
                    if (File.Exists(ttf))
                    {
                        int added = AddFontResourceEx(ttf, 0x10, IntPtr.Zero);
                        Log.LogInfo("AddFontResourceEx(" + ttf + ") = " + added);
                    }

                    if (File.Exists(ttf))
                    {
                        try
                        {
                            Font fileFont = new Font(ttf);
                            TMP_FontAsset fileFontAsset = TMP_FontAsset.CreateFontAsset(
                                fileFont, 48, 4, GlyphRenderMode.SDFAA, 2048, 2048,
                                AtlasPopulationMode.Dynamic, true);
                            if (fileFontAsset != null)
                            {
                                _osFont = fileFont;
                                _zhFont = fileFontAsset;
                                Log.LogInfo("Created Chinese TMP fallback font from bundled TTF: " + ttf);
                            }
                            else
                            {
                                Log.LogInfo("TMP could not load bundled TTF font face.");
                            }
                        }
                        catch (Exception ex2)
                        {
                            Log.LogInfo("Error creating Font from bundled TTF: " + ex2);
                        }
                    }

                    if (_zhFont == null)
                    {
                        string[] candidates = new string[]
                        {
                            "Microsoft YaHei", "Microsoft YaHei UI", "SimHei", "DengXian",
                            "SimSun", "NSimSun", "Arial Unicode MS", "Noto Sans SC",
                            "Noto Sans CJK SC", "Source Han Sans SC", "PingFang SC",
                            "WenQuanYi Micro Hei"
                        };
                        for (int i = 0; i < candidates.Length; i++)
                        {
                            string candidate = candidates[i];
                            Font f = Font.CreateDynamicFontFromOSFont(candidate, 48);
                            if (f == null)
                            {
                                Log.LogInfo("OS font not available: " + candidate);
                                continue;
                            }
                            TMP_FontAsset fa = TMP_FontAsset.CreateFontAsset(
                                f, 48, 4, GlyphRenderMode.SDFAA, 2048, 2048,
                                AtlasPopulationMode.Dynamic, true);
                            if (fa == null)
                            {
                                Log.LogInfo("TMP could not load font face: " + candidate + " (font.name=" + f.name + ")");
                                continue;
                            }
                            _osFont = f;
                            _zhFont = fa;
                            Log.LogInfo("Created Chinese TMP fallback font from OS font: " + candidate + " (font.name=" + f.name + ")");
                            break;
                        }
                    }
                    if (_zhFont == null)
                    {
                        Log.LogError("Could not create a Chinese TMP font asset from the bundled TTF or any OS font.");
                        return;
                    }

                    _zhFont.name = "Noto Sans SC Chinese Fallback";
                    _zhFont.hideFlags = HideFlags.HideAndDontSave;
                    _fontReady = true;
                    Log.LogInfo("Chinese fallback font created with dynamic atlas.");
                }

                // Global TMP fallback list.
                List<TMP_FontAsset> global = TMP_Settings.fallbackFontAssets;
                if (global != null && !global.Contains(_zhFont))
                {
                    global.Add(_zhFont);
                    Log.LogInfo("Registered Chinese font in TMP_Settings.fallbackFontAssets.");
                }

                // Per-font fallback list, in case the global list is skipped by a font.
                TMP_FontAsset[] fonts = Resources.FindObjectsOfTypeAll<TMP_FontAsset>();
                for (int i = 0; i < fonts.Length; i++)
                {
                    TMP_FontAsset f = fonts[i];
                    if (f == null || f == _zhFont) continue;
                    if (f.fallbackFontAssetTable == null)
                        f.fallbackFontAssetTable = new List<TMP_FontAsset>();
                    if (!f.fallbackFontAssetTable.Contains(_zhFont))
                        f.fallbackFontAssetTable.Add(_zhFont);
                }

                // Some rare legacy Text components should also be able to show Chinese.
                Text[] texts = Resources.FindObjectsOfTypeAll<Text>();
                for (int i = 0; i < texts.Length; i++)
                {
                    if (texts[i] != null && texts[i].font != _osFont)
                        texts[i].font = _osFont;
                }
            }
            catch (Exception e)
            {
                Log.LogError("Failed to install Chinese font fallback: " + e);
            }
        }
    }
}
