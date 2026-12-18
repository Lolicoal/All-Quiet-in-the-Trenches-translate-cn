import UnityPy, os, sys, json, re, struct, shutil
sys.stdout.reconfigure(encoding='utf-8')
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = HERE
GAME = os.environ.get('ALLQUIET_GAME', r'G:\SteamLibrary\steamapps\common\All Quiet in the Trenches')
DATA = os.path.join(GAME, 'All Quiet in the Trenches_Data')
OUT = os.environ.get('ALLQUIET_OUT', os.path.join(HERE, 'out'))
os.makedirs(OUT, exist_ok=True)

cache = json.load(open(os.path.join(BASE, 'trans_cache.json'), encoding='utf-8'))
ui = json.load(open(os.path.join(BASE, 'ui_translations.json'), encoding='utf-8'))

# Manual fixes for strings containing the game's PLURAL() function and for
# important UI terms that generic machine translation gets wrong.
overrides = {
    "{0} hand PLURAL({0},grenade,grenades) available": "{0} 枚手榴弹可用",
    "{0} smoke PLURAL({0},grenade,grenades) available": "{0} 枚烟雾弹可用",
    "Double rations for {0} PLURAL({0},turn,turns)": "双倍口粮，持续 {0} 回合",
    "Meagre rations for {0} PLURAL({0},turn,turns)": "微薄口粮，持续 {0} 回合",
    "Standard rations for {0} PLURAL({0},turn,turns)": "标准口粮，持续 {0} 回合",
    "Rations for {0} PLURAL({0},turn,turns)": "口粮，持续 {0} 回合",
    "<b>Any soldier</b> can be assigned to this project. PLURAL({0},<b>1 soldier</b> is,<b>{0} soldiers</b> are) still needed to complete this project.": "<b>任何士兵</b>都可以被分配到该项目。完成该项目还需要 <b>{0} 名士兵</b>。",
    "Quit": "退出",
    "Back": "返回",
    "Yes": "是",
    "No": "否",
    "Apply": "应用",
    "Camp": "营地",
    "Trench": "战壕",
    "Turn": "回合",
    "Number of turns remaining": "剩余回合数",
    "Home leave": "探亲假",
    "Big eater": "大胃王",
}
cache.update(overrides)

def polish(src, zh):
    s = zh
    if re.search(r'Unteroffizier', src, re.I):
        s = s.replace('下级官员先生', '军士长先生').replace('下级官员', '军士长')
        s = s.replace('下级先生', '军士长先生').replace('下官先生', '军士长先生')
        s = s.replace('下官', '军士长').replace('下级', '军士长')
        s = s.replace('Unteroffizier先生', '军士长先生').replace('Unteroffizier 先生', '军士长先生')
        s = s.replace('Unteroffizier', '军士长')
    if re.search(r'Leutnant', src, re.I):
        s = s.replace('洛特南先生', '少尉先生').replace('中尉先生', '少尉先生')
        s = s.replace('Leutnant先生', '少尉先生').replace('Leutnant 先生', '少尉先生')
        s = s.replace('中尉', '少尉').replace('Leutnant', '少尉')
    if re.search(r'Feldwebel', src, re.I):
        s = s.replace('Feldwebel', '军士长')
    if re.search(r'Hauptmann', src, re.I):
        s = s.replace('Hauptmann', '上尉')
    if re.search(r'Kaiser', src, re.I):
        s = s.replace('凯撒', '德皇')
    if re.search(r'Feldintendant', src, re.I):
        s = s.replace('Feldintendant', '军需官')
        s = s.replace('费尔丹特丹特', '军需官').replace('费尔丹当特', '军需官').replace('联邦官员', '军需官')
    if re.search(r'Kriegsminister', src, re.I):
        s = s.replace('Kriegsminister', '陆军大臣')
    if re.search(r'Gefreiter', src, re.I):
        s = s.replace('格弗赖特', '上等兵').replace('Gefreiter', '上等兵')
    s = s.replace('煤气', '毒气')
    s = s.replace('法国队', '法军').replace('英国队', '英军').replace('德国队', '德军').replace('美国队', '美军')
    return s

def preserve_ws(src, zh):
    if not zh:
        return src
    lead = re.match(r'^\s*', src).group(0)
    trail = re.search(r'\s*$', src).group(0)
    return lead + zh.strip() + trail

def zh_for(src):
    zh = cache.get(src)
    if not zh:
        return None
    return preserve_ws(src, polish(src, zh))

def rd_str(raw, pos):
    n = struct.unpack_from('<i', raw, pos)[0]
    pos += 4
    s = raw[pos:pos+n]
    pos += n
    pos = (pos + 3) & ~3
    return s.decode('utf-8'), pos

def write_str(s):
    b = s.encode('utf-8')
    return struct.pack('<i', len(b)) + b + b'\x00' * ((4 - (len(b) % 4)) % 4)

def patch_translation_raw(raw, en_src, zh):
    pos = 28
    _, pos = rd_str(raw, pos)          # m_Name
    _, pos = rd_str(raw, pos)          # DeveloperDescription
    cnt = struct.unpack_from('<i', raw, pos)[0]; pos += 4
    for _ in range(cnt):
        _, pos = rd_str(raw, pos)      # DeveloperTodo entries
    pos += 4                            # Hash
    pos += 12                           # TranslationManager PPtr
    data_off = pos
    cnt = struct.unpack_from('<i', raw, pos)[0]; pos += 4
    data = []
    for _ in range(cnt):
        lang = struct.unpack_from('<i', raw, pos)[0]; pos += 4
        text, pos = rd_str(raw, pos)
        data.append([lang, text])
    data_end = pos
    changed = False
    for item in data:
        if item[0] == 10 and item[1] == en_src:
            item[1] = zh
            changed = True
    if not changed:
        return raw, False
    new_data = struct.pack('<i', len(data))
    for lang, text in data:
        new_data += struct.pack('<i', lang) + write_str(text)
    return raw[:data_off] + new_data + raw[data_end:], True

def patch_ink_json(j, missing, counter):
    root = j.get('root')
    dic = None
    for x in root:
        if isinstance(x, dict) and 'ENGLISH' in x:
            dic = x
            break
    if dic is None:
        return False

    def walk(x):
        if isinstance(x, list):
            i = 0
            while i < len(x):
                if isinstance(x[i], str) and x[i].startswith('^') and not (i > 0 and x[i-1] == 'str'):
                    j2 = i
                    parts = []
                    while (j2 < len(x) and isinstance(x[j2], str) and x[j2].startswith('^')
                           and not (j2 > 0 and x[j2-1] == 'str')):
                        parts.append(x[j2][1:])
                        j2 += 1
                    src = ''.join(parts)
                    if (src.strip() and not src.lstrip().startswith('#')
                            and not re.match(r'^\s*img\s*:', src, re.I)):
                        zh = zh_for(src)
                        if zh is not None:
                            x[i:j2] = ['^' + zh]
                            counter[0] += 1
                            i += 1
                            continue
                        else:
                            missing.append(src)
                    i = j2
                else:
                    if isinstance(x[i], (list, dict)):
                        walk(x[i])
                    i += 1
        elif isinstance(x, dict):
            for v in x.values():
                walk(v)
    walk(dic['ENGLISH'])
    return True

# ---------- sharedassets0 ----------
src_file = os.path.join(DATA, 'sharedassets0.assets')
env = UnityPy.load(src_file)
objs = {o.path_id: o for o in env.objects}

print('Patching UI translations...')
patched_ui = 0
missing_ui = []
for item in ui:
    en = item['en']
    if not en:
        continue
    zh = cache.get(en)
    if not zh:
        missing_ui.append(item['name'])
        continue
    zh = zh_for(en)
    raw = objs[item['pid']].get_raw_data()
    newraw, changed = patch_translation_raw(raw, en, zh)
    if changed:
        objs[item['pid']].set_raw_data(newraw)
        patched_ui += 1
print('UI patched', patched_ui, 'missing', len(missing_ui), missing_ui[:10])

print('Patching Ink story TextAssets...')
missing_ink = []
ink_runs = [0]
ink_files = 0
for o in env.objects:
    if o.type.name != 'TextAsset':
        continue
    tt = o.read_typetree()
    s = tt['m_Script']
    if isinstance(s, bytes):
        s = s.decode('utf-8-sig', errors='replace')
    body = s.lstrip('\ufeff').lstrip()
    if not body.startswith('{'):
        continue
    try:
        j = json.loads(body)
    except Exception:
        continue
    if 'inkVersion' not in j:
        continue
    before = ink_runs[0]
    if not patch_ink_json(j, missing_ink, ink_runs):
        continue
    tt['m_Script'] = '\ufeff' + json.dumps(j, ensure_ascii=False, separators=(',', ':'))
    o.save_typetree(tt)
    ink_files += 1
print('Ink files patched', ink_files, 'runs replaced', ink_runs[0], 'missing', len(missing_ink))
if missing_ink:
    print('First missing Ink groups:', [m[:100] for m in missing_ink[:5]])

# Patch the in-game settings language dropdown option in sharedassets0.
try:
    gen = TypeTreeGenerator('2022.3.62f2')
    gen.load_local_dll_folder(os.path.join(DATA, 'Managed'))
    env.typetree_generator = gen
    tt = objs[57737].read_typetree()
    opts = tt['m_Options']['m_Options']
    for opt in opts:
        if opt['m_Text'] == 'English / Englisch':
            opt['m_Text'] = '中文'
    objs[57737].save_typetree(tt)
    print('Patched sharedassets0 language dropdown option.')
except Exception as e:
    print('WARN: failed to patch sharedassets0 language dropdown:', repr(e))

env.save(out_path=OUT)
print('Saved', os.path.join(OUT, 'sharedassets0.assets'))

# ---------- level3 ----------
print('Patching level3 language labels...')
gen = TypeTreeGenerator('2022.3.62f2')
gen.load_local_dll_folder(os.path.join(DATA, 'Managed'))
env3 = UnityPy.load(os.path.join(DATA, 'level3'))
env3.typetree_generator = gen
objs3 = {o.path_id: o for o in env3.objects}
for pid in (496, 656):
    tt = objs3[pid].read_typetree()
    if 'm_text' in tt and tt['m_text'] == 'English':
        tt['m_text'] = '中文'
    if 'm_Options' in tt:
        for opt in tt['m_Options']['m_Options']:
            if opt['m_Text'] == 'English':
                opt['m_Text'] = '中文'
    objs3[pid].save_typetree(tt)
env3.save(out_path=OUT)
print('Saved', os.path.join(OUT, 'level3'))

json.dump({'missing_ui': missing_ui, 'missing_ink': missing_ink}, open(os.path.join(BASE, 'patch_missing.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('DONE')
