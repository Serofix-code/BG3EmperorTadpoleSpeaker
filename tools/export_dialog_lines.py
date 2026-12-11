"""Writes every dialog line gated on a set of flags or tags as readable text, with the lines leading up to it.

Usage:
  python export_dialog_lines.py <preset> <Mods folder with .lsj dialogs> <english.xml> <names.tsv>
                                <Goals folder> <SpeakerGroups folder> <dialog bank folder> <out.txt>

preset           mindflayer or drow
Mods folder      Mods/*/Story/Dialogs/**/*.lsj unpacked from Gustav.pak and Shared.pak
english.xml      Localization/English.pak, convert-loca to xml
names.tsv        "uuid<TAB>name" lines for flags and tags, made with StoryDump names
Goals folder     Data/Mods with the story goal .txt files, used for character names
SpeakerGroups    Public/*/Voice/SpeakerGroups.lsf converted to .lsx
dialog bank      Public/*/Content/Assets/**/Dialogs/**/_merged.lsf converted to .lsx
"""
import html
import json
import os
import re
import sys
from collections import deque

if len(sys.argv) != 9:
    print(__doc__)
    sys.exit(1)

preset, mods_dir, xml_path, names_path, goals_dir, groups_dir, bank_dir, out_path = sys.argv[1:]
GUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"


def v(x):
    return x.get("value") if isinstance(x, dict) else x


# ---------- names and text ----------

texts = {}
for m in re.finditer(r'contentuid="([^"]+)"[^>]*>(.*?)</content>', open(xml_path, encoding="utf-8").read(), re.S):
    t = re.sub(r"<[^>]+>", "", html.unescape(m.group(2)))
    t = re.sub(r"\s*\(?\[[A-Za-z0-9_]+_" + r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}" + r"\]\)?", "", t)
    texts[m.group(1)] = " ".join(t.split())

flag_names = {}
for line in open(names_path, encoding="utf-8-sig"):
    p = line.rstrip("\n").split("\t")
    if len(p) >= 2:
        flag_names[p[0].lower()] = p[1]

char_names = {}
for dp, _, fs in os.walk(goals_dir):
    for f in fs:
        if f.endswith(".txt"):
            data = open(os.path.join(dp, f), encoding="utf-8", errors="ignore").read()
            for m in re.finditer(r"\bS_(\w+?)_(" + GUID + ")", data):
                char_names.setdefault(m.group(2), m.group(1))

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

in_bank = set()
for dp, _, fs in os.walk(bank_dir):
    for f in fs:
        if f.endswith(".lsx"):
            data = open(os.path.join(dp, f), encoding="utf-8-sig", errors="ignore").read()
            for sf in re.findall(r'id="SourceFile"[^>]*value="([^"]+)"', data):
                in_bank.add(os.path.basename(sf))

FRIENDLY = {
    "Player_Astarion": "Astarion", "Player_Gale": "Gale", "Player_Karlach": "Karlach", "Player_Laezel": "Lae'zel",
    "Player_ShadowHeart": "Shadowheart", "Player_Wyll": "Wyll", "Player_Jaheira": "Jaheira", "Player_Minsc": "Minsc",
    "GOB_DrowCommander": "Minthara", "GLO_Halsin": "Halsin", "GLO_Emperor": "Emperor", "GLO_Orpheus": "Orpheus",
    "GLO_Jergal": "Withers", "GLO_JergalAvatar": "Withers", "JergalAvatar": "Withers",
}


COMPANIONS = {"you", "the party", "Astarion", "Gale", "Karlach", "Lae'zel", "Shadowheart", "Wyll", "Jaheira",
              "Minsc", "Minthara", "Halsin"}


def who(name):
    if name.startswith("GROUP_"):
        g = name[6:]
        return "you" if g in ("Players", "Player", "Avatars") else g
    return FRIENDLY.get(name, name.split("_", 1)[-1] if "_" in name else name)


# ---------- presets ----------

if preset == "mindflayer":
    TITLE = "Mind flayer dialog"
    INTRO = [
        "Every line in Baldur's Gate 3 that only plays when a character is a full mind flayer.",
        "FULL_CEREMORPH is the tag a character gets when they turn into a mind flayer. MINDFLAYER is on the",
        "mind flayer form. END_General_State_*MindFlayer flags count for the whole party.",
        "Before the endgame it also lists \"hidden if\" lines: options you lose as a mind flayer.",
    ]

    def kind_of(name):
        if name in ("FULL_CEREMORPH", "MINDFLAYER") or re.match(r"END_General_State_\w*MindFlayer", name):
            return "Mind flayer"
        return None

    KINDS = ["Mind flayer"]
    SHOW_HIDDEN_BEFORE_ENDGAME = True
elif preset == "drow":
    TITLE = "Drow dialog"
    INTRO = [
        "Every line in Baldur's Gate 3 that only plays for a drow.",
        "Split into Lolth-sworn drow, Seldarine drow, any drow (either kind) and half-drow.",
        "DROWELF, LOLTHDROWELF, SELDARINEDROWELF and DROWHALFELF are race tags that a disguise can change.",
        "The REALLY_ versions are the character's real race, no matter what they look like.",
        "A line checked on \"you\" looks at the character you talk with, a name means that character.",
    ]
    DROW_KINDS = {
        "LOLTHDROWELF": "Lolth-sworn drow", "SELDARINEDROWELF": "Seldarine drow",
        "DROWELF": "Any drow", "DROWHALFELF": "Half-drow",
    }

    def kind_of(name):
        return DROW_KINDS.get(re.sub(r"^REALLY_", "", name))

    KINDS = ["Lolth-sworn drow", "Seldarine drow", "Any drow", "Half-drow"]
    SHOW_HIDDEN_BEFORE_ENDGAME = False
else:
    print(__doc__)
    sys.exit(1)

WATCH = {u for u, n in flag_names.items() if kind_of(n)}

WHERE_ORDER = ["Prologue", "Act 1", "Act 2", "Act 3", "Camp", "Companions", "Global and other",
               "Companion talks in the endgame", "Endgame", "Epilogue"]


def where(rel, fname):
    if fname.startswith("EPI_"):
        return "Epilogue"
    if fname.startswith("END_"):
        return "Endgame"
    if "InPartyEND" in fname:
        return "Companion talks in the endgame"
    top = rel.split("/")[0]
    if top == "Tutorial":
        return "Prologue"
    if top in ("Act1", "Act1b"):
        return "Act 1"
    if top in ("Act2", "Act2b"):
        return "Act 2"
    if top in ("Act3", "Act3i"):
        return "Act 3"
    if top in ("Camp", "Companions"):
        return top
    return "Global and other"


# ---------- dialogs ----------

files = {}
for dp, _, fs in os.walk(mods_dir):
    for f in fs:
        if f.endswith(".lsj"):
            p = os.path.join(dp, f)
            if f not in files or "GustavDev" in p:
                files[f] = p

entries = []   # (kind, where, rel, block)
stats = {"lines": 0, "dialogs": set(), "cut_dialog": 0, "unreachable": 0, "notext": 0}

for fname, path in files.items():
    raw = open(path, encoding="utf-8-sig").read()
    if not any(u in raw.lower() for u in WATCH):
        continue
    try:
        dlg = json.loads(raw)["save"]["regions"]["dialog"]
        container = dlg["nodes"][0]
        nodes = container["node"]
    except Exception:
        continue
    rel = path.replace("\\", "/").split("/Story/Dialogs/", 1)[-1][:-4]
    by_id = {v(n["UUID"]): n for n in nodes}

    speakers = {}
    for s in (dlg.get("speakerlist") or [{}])[0].get("speaker", []):
        idx = str(v(s.get("index", {"value": ""})))
        guids = str(v(s.get("list", {"value": ""}))).split(";")
        names = [who(char_names[g]) for g in guids if g in char_names]
        speakers[idx] = names[0] if names else None
    for n in nodes:
        if v(n.get("constructor")) == "TagQuestion":
            sp = str(v(n.get("speaker", {"value": ""})))
            if sp not in ("", "-1", "None") and not speakers.get(sp):
                speakers[sp] = "you"
    if "1" in speakers and not speakers["1"]:
        speakers["1"] = "you"

    def edges(n):
        out = [v(c["UUID"]) for c in (n.get("children") or [{}])[0].get("child", [])]
        jt = v(n.get("jumptarget", {"value": ""}))
        if jt:
            out.append(jt)
        return [x for x in out if x in by_id]

    roots = [v(r["RootNodes"]) for r in container.get("RootNodes", [])]
    parent = {r: None for r in roots if r in by_id}
    q = deque(parent)
    while q:
        cur = q.popleft()
        for nx in edges(by_id[cur]):
            if nx not in parent:
                parent[nx] = cur
                q.append(nx)

    def handle_of(n):
        if v(n.get("constructor")) == "Alias":
            src = by_id.get(v(n.get("SourceNode", {"value": ""})))
            if src:
                return handle_of(src)
        # Each line has the current text in TagText. OldText is an earlier version and is skipped.
        current = []
        for tt in n.get("TaggedTexts") or []:
            for tagged in tt.get("TaggedText", []):
                for tts in tagged.get("TagTexts", []):
                    for t in tts.get("TagText", []):
                        h = (t.get("TagText") or {}).get("handle")
                        if h:
                            current.append(h)
        for h in current:
            if h in texts:
                return h
        return current[0] if current else None

    def note_of(n):
        for e in (n.get("editorData") or [{}])[0].get("data", []):
            if v(e["key"]) == "NodeContext" and v(e["val"]):
                return " ".join(str(v(e["val"])).split())[:140]
        return None

    def label(n):
        if v(n.get("constructor")) == "TagQuestion":
            return "You"
        sp = str(v(n.get("speaker", {"value": ""})))
        if sp in ("", "-1", "None"):
            return "Narrator"
        name = speakers.get(sp) or ("speaker " + sp)
        return "You" if name == "you" else name

    def line_of(n):
        h = handle_of(n)
        if not h:
            return None
        t = texts.get(h)
        if t is None:
            stats["notext"] += 1
            t = "(no text: a silent action, or a line that was never written)"
        out = f"{label(n)}: {t}"
        note = note_of(n)
        if note:
            out += f"   [writer note: {note}]"
        return out

    def conditions(n):
        res = []
        for g in (n.get("checkflags") or [{}])[0].get("flaggroup", []):
            for fl in g.get("flag", []):
                u = v(fl["UUID"]).lower()
                if u in WATCH:
                    pv = v(fl.get("paramval", {"value": None}))
                    target = "the party" if pv is None else (speakers.get(str(pv)) or "speaker " + str(pv))
                    # Real mind flayer NPCs have the MINDFLAYER tag too. Only keep it for the party.
                    if preset == "mindflayer" and flag_names[u] == "MINDFLAYER" and target not in COMPANIONS:
                        continue
                    res.append((flag_names[u], bool(v(fl["value"])), target))
        return res

    cat = where(rel, fname)
    endgame = cat in ("Companion talks in the endgame", "Endgame", "Epilogue")
    cut_dialog = fname not in in_bank

    for n in nodes:
        cs = conditions(n)
        if not cs:
            continue
        positive = [c for c in cs if c[1]]
        if not positive and not (SHOW_HIDDEN_BEFORE_ENDGAME and not endgame):
            continue

        if positive:
            kinds = [kind_of(name) for name, _, _ in positive]
            kind = next(k for k in KINDS if k in kinds)
            if preset == "drow" and kind == "Any drow":
                negative = [kind_of(name) for name, val, _ in cs if not val]
                if "Lolth-sworn drow" in negative:
                    kind = "Seldarine drow"
                elif "Seldarine drow" in negative:
                    kind = "Lolth-sworn drow"
            head = "only if " + ", ".join(
                (f"{name} on {t}" for name, _, t in positive)) + "".join(
                f", not {name} on {t}" for name, val, t in cs if not val)
        else:
            kind = KINDS[0]
            head = "hidden if " + ", ".join(f"{name} on {t}" for name, _, t in cs)

        block = [f"  [{head}]"]
        nid = v(n["UUID"])
        if nid not in parent:
            block.append("    leads up to it: nothing in this dialog leads here (unreachable, probably cut)")
            stats["unreachable"] += 1
        else:
            chain = []
            cur = parent[nid]
            while cur is not None and len(chain) < 3:
                ln = line_of(by_id[cur])
                if ln:
                    chain.append(ln)
                cur = parent[cur]
            if chain:
                block.append("    leads up to it:")
                block.extend("      " + ln for ln in reversed(chain))
            else:
                block.append("    leads up to it: start of the conversation")

        body = []

        def walk(node, depth, seen):
            i = v(node["UUID"])
            if i in seen or depth > 4 or len(body) >= 30:
                return
            seen.add(i)
            ln = line_of(node)
            if ln:
                body.append("      " + "    " * depth + ln)
            else:
                depth -= 1
            for c in edges(node):
                walk(by_id[c], depth + 1, seen)

        walk(n, 0, set())
        if not body:
            continue
        block.append("    the line and what follows:")
        block.extend(body)
        block.append("")
        stats["lines"] += 1
        stats["dialogs"].add(fname)
        entries.append((kind, cat, rel, cut_dialog, speakers, block))

# ---------- write ----------

out = [TITLE, ""] + INTRO + [
    "",
    "Each entry shows the condition, up to 3 lines that lead up to it, then the line and the replies after it.",
    "\"unreachable\" means nothing in its dialog leads to that line. \"not in the dialog bank\" means the game",
    "can't start that dialog at all. Both are cut content. A line marked \"no text\" has a text slot with no",
    "English text, usually a silent action. Text in |pipes| is placeholder text the developers left in.",
    "Writer notes are the developers' own notes on how a line is meant.",
    "",
]
counts = {k: sum(1 for e in entries if e[0] == k) for k in KINDS}
if len(KINDS) > 1:
    out += [f"{k}: {counts[k]} lines" for k in KINDS] + [""]
out += [f"{stats['lines']} lines in {len(stats['dialogs'])} dialogs. "
        f"{stats['unreachable']} unreachable, {sum(1 for e in entries if e[3])} in dialogs that aren't in the dialog bank.", ""]

for kind in KINDS:
    if len(KINDS) > 1:
        out += ["#" * 78, f"# {kind.upper()}", "#" * 78, ""]
    for cat in WHERE_ORDER:
        group = sorted((e for e in entries if e[0] == kind and e[1] == cat), key=lambda e: e[2])
        if not group:
            continue
        out += ["=" * 78, cat.upper(), "=" * 78, ""]
        last = None
        for _, _, rel, cut_dialog, speakers, block in group:
            if rel != last:
                people = sorted({s for s in speakers.values() if s and s != "you"})
                out.append(f"--- {rel} ---")
                if people:
                    out.append(f"  with: {', '.join(people)}")
                if cut_dialog:
                    out.append("  (not in the dialog bank, the game can't start this dialog: cut)")
                out.append("")
                last = rel
            out += block

open(out_path, "w", encoding="utf-8").write("\n".join(out) + "\n")
print(f"{preset}: {stats['lines']} lines in {len(stats['dialogs'])} dialogs, "
      f"{stats['unreachable']} unreachable, {stats['notext']} without English text")
for k in KINDS:
    print(f"  {k}: {counts[k]}")
