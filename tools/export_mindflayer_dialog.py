"""Writes every dialog line that only plays when a character is a mind flayer as readable text.

Usage: python export_mindflayer_dialog.py <unpacked Mods folder with .lsj dialogs> <english.xml> <names.tsv> <Goals folder> <out.txt> [SpeakerGroups folder]

english.xml comes from Localization/English.pak (convert-loca to xml).
names.tsv is "uuid<TAB>name" lines, made with StoryDump names.
The Goals folder is Data/Mods, used to find character names.
The optional SpeakerGroups folder holds Public/*/Voice/SpeakerGroups.lsf converted to .lsx,
for names like the Voice of the Absolute.
"""
import html
import json
import os
import re
import sys

if len(sys.argv) not in (6, 7):
    print(__doc__)
    sys.exit(1)

mods_dir, xml_path, names_path, goals_dir, out_path = sys.argv[1:6]
groups_dir = sys.argv[6] if len(sys.argv) == 7 else None

texts = {}
for m in re.finditer(r'contentuid="([^"]+)"[^>]*>(.*?)</content>', open(xml_path, encoding="utf-8").read(), re.S):
    t = html.unescape(m.group(2))
    t = re.sub(r"<[^>]+>", "", t)
    texts[m.group(1)] = t.strip()

flag_names = {}
for line in open(names_path, encoding="utf-8-sig"):
    p = line.rstrip("\n").split("\t")
    if len(p) >= 2:
        flag_names[p[0].lower()] = p[1]

MF = {u for u, n in flag_names.items()
      if n in ("FULL_CEREMORPH", "MINDFLAYER") or re.match(r"END_General_State_\w*MindFlayer", n)}

char_names = {}
for dp, _, fs in os.walk(goals_dir):
    for f in fs:
        if f.endswith(".txt"):
            for m in re.finditer(r"\bS_(\w+?)_([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})",
                                 open(os.path.join(dp, f), encoding="utf-8", errors="ignore").read()):
                char_names.setdefault(m.group(2), m.group(1))

if groups_dir:
    for dp, _, fs in os.walk(groups_dir):
        for f in fs:
            if f.endswith(".lsx"):
                data = open(os.path.join(dp, f), encoding="utf-8", errors="ignore").read()
                for node in re.findall(r'<node id="SpeakerGroup">(.*?)</node>', data, re.S):
                    u = re.search(r'id="UUID"[^>]*value="([^"]+)"', node)
                    nme = re.search(r'id="Name"[^>]*value="([^"]+)"', node)
                    if u and nme:
                        g = re.sub(r"^GROUP_", "", nme.group(1))
                        g = re.sub(r"^[A-Z]{3}_", "", g)
                        g = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", g).replace("_", " ")
                        char_names.setdefault(u.group(1), "GROUP_" + g)

FRIENDLY = {
    "Player_Astarion": "Astarion", "Player_Gale": "Gale", "Player_Karlach": "Karlach", "Player_Laezel": "Lae'zel",
    "Player_ShadowHeart": "Shadowheart", "Player_Wyll": "Wyll", "Player_Jaheira": "Jaheira", "Player_Minsc": "Minsc",
    "GOB_DrowCommander": "Minthara", "GLO_Halsin": "Halsin", "GLO_Emperor": "Emperor", "GLO_Orpheus": "Orpheus",
    "GLO_Jergal": "Withers", "GLO_JergalAvatar": "Withers", "JergalAvatar": "Withers",
}


def v(x):
    return x.get("value") if isinstance(x, dict) else x


def who(name):
    if name.startswith("GROUP_"):
        return name[6:]
    return FRIENDLY.get(name, name.split("_", 1)[-1] if "_" in name else name)


# Same file name in GustavDev wins over Gustav.
files = {}
for dp, _, fs in os.walk(mods_dir):
    for f in fs:
        if f.endswith(".lsj"):
            p = os.path.join(dp, f)
            if f not in files or "GustavDev" in p:
                files[f] = p


def category(fname):
    if fname.startswith("EPI_"):
        return 4, "Epilogue"
    if fname.startswith("END_"):
        return 3, "Endgame"
    if "InPartyEND" in fname:
        return 2, "Companion talks in the endgame"
    return 1, "Before the endgame"


out = []
count_dialogs = 0
count_lines = 0
results = []

for fname, path in files.items():
    try:
        d = json.load(open(path, encoding="utf-8-sig"))
        dlg = d["save"]["regions"]["dialog"]
        nodes = dlg["nodes"][0]["node"]
    except Exception:
        continue
    by_id = {v(n["UUID"]): n for n in nodes}

    speakers = {}
    for s in (dlg.get("speakerlist") or [{}])[0].get("speaker", []):
        idx = str(v(s.get("index", {"value": ""})))
        guids = str(v(s.get("list", {"value": ""}))).split(";")
        names = [who(char_names[g]) for g in guids if g in char_names]
        speakers[idx] = names[0] if names else None
    # Player choices are spoken by the player speaker slots.
    for n in nodes:
        if v(n.get("constructor")) == "TagQuestion":
            sp = str(v(n.get("speaker", {"value": ""})))
            if sp not in ("", "-1", "None") and not speakers.get(sp):
                speakers[sp] = "you"
    if "1" in speakers and not speakers["1"]:
        speakers["1"] = "you"

    def text_of(n):
        if v(n.get("constructor")) == "Alias":
            src = by_id.get(v(n.get("SourceNode", {"value": ""})))
            if src:
                return text_of(src)
        hs = re.findall(r"h[0-9a-f]{8}g[0-9a-fg]{27}", json.dumps(n.get("TaggedTexts", "")))
        return texts.get(hs[0], "") if hs else ""

    def label(n):
        c = v(n.get("constructor"))
        if c == "TagQuestion":
            return "You"
        sp = str(v(n.get("speaker", {"value": ""})))
        if sp in ("", "-1", "None"):
            return "Narrator"
        name = speakers.get(sp) or ("speaker " + sp)
        return "You" if name == "you" else name

    def conditions(n):
        out_c = []
        for g in (n.get("checkflags") or [{}])[0].get("flaggroup", []):
            for fl in g.get("flag", []):
                u = v(fl["UUID"]).lower()
                if u in MF:
                    pv = v(fl.get("paramval", {"value": None}))
                    target = "the party" if pv is None else (speakers.get(str(pv)) or "speaker " + str(pv))
                    out_c.append((flag_names[u], bool(v(fl["value"])), target))
        return out_c

    # Lines that only play for a mind flayer. Before the endgame also the ones
    # that are hidden for a mind flayer, since those are what you lose.
    early = category(fname)[0] == 1
    gated = [n for n in nodes if any(val or early for _, val, _ in conditions(n))]
    if not gated:
        continue

    block = []

    def walk(n, depth, seen):
        nid = v(n["UUID"])
        if nid in seen or depth > 4:
            return
        seen.add(nid)
        t = text_of(n)
        if t:
            block.append("    " * depth + f"{label(n)}: {t}")
        else:
            depth -= 1
        for c in (n.get("children") or [{}])[0].get("child", []):
            cn = by_id.get(v(c["UUID"]))
            if cn:
                walk(cn, depth + 1, seen)

    for n in gated:
        cs = conditions(n)
        if any(val for _, val, _ in cs):
            conds = [f"{name} on {target}" for name, val, target in cs if val]
            block.append(f"  [only if {', '.join(conds)}]")
        else:
            conds = [f"{name} on {target}" for name, val, target in cs]
            block.append(f"  [hidden if {', '.join(conds)}]")
        before = len(block)
        walk(n, 1, set())
        if len(block) == before:
            block.pop()
            continue
        count_lines += 1
        block.append("")

    if block:
        cat = category(fname)
        results.append((cat, fname, block))

results.sort(key=lambda r: (r[0][0], r[1]))
current = None
for (order, cat), fname, block in results:
    if cat != current:
        out.append("=" * 70)
        out.append(cat.upper())
        out.append("=" * 70)
        out.append("")
        current = cat
    out.append(f"--- {fname[:-4].rsplit('_', 0)[0]} ---")
    out.extend(block)
    count_dialogs += 1

header = [
    "Mind flayer dialog",
    "",
    "Every line in Baldur's Gate 3 that only plays when a character is a full mind flayer,",
    "with the lines that follow it, a few steps deep. Taken from the game's dialog files.",
    "",
    "FULL_CEREMORPH is the tag a character gets when they turn into a mind flayer.",
    "\"on you\" means the character you talk with. A companion name means that companion is the mind flayer.",
    "\"hidden if\" lines before the endgame are options you lose as a mind flayer.",
    "END_General_State_*MindFlayer flags count for the whole party.",
    "",
    f"{count_dialogs} dialogs, {count_lines} gated lines.",
    "",
]
open(out_path, "w", encoding="utf-8").write("\n".join(header + out) + "\n")
print(count_dialogs, "dialogs,", count_lines, "gated lines")
