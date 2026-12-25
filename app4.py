import json
import random
import time
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Block Blast", page_icon="🧱", layout="wide")

COMPONENT_DIR = Path(__file__).resolve().parent / "blockblast_component"
if not (COMPONENT_DIR / "index.html").is_file():
    raise FileNotFoundError(
        "The Block Blast frontend is missing. Keep the blockblast_component "
        "folder (including index.html) beside this Python file in GitHub."
    )

BLOCK_UI = components.declare_component(
    "block_blast_game_ui",
    path=str(COMPONENT_DIR),
)

CAMPAIGNS = [
    "Neon Garden", "Crystal Caverns", "Solar Foundry", "Moonlit Circuit",
    "Ember Archives", "Aurora Vault", "Quantum Reef", "Starfall Citadel",
    "Obsidian Orbit", "Prism Nexus", "Singularity Crown",
]
SHAPES = [
    [(0,0),(1,0),(2,0),(3,0)], [(0,0),(0,1),(0,2),(1,2)],
    [(0,0),(1,0),(0,1),(1,1)], [(0,0),(1,0),(2,0),(1,1)],
    [(1,0),(2,0),(0,1),(1,1)], [(1,0),(0,1),(1,1),(2,1),(1,2)],
    [(0,0),(1,0),(2,0),(2,1),(2,2)], [(0,0),(0,1),(0,2)],
    [(0,0),(1,0),(2,0),(0,1),(0,2)], [(0,0),(1,0),(1,1),(2,1)],
]
COLORS = ["#38bdf8","#f472b6","#a78bfa","#34d399",
          "#fb923c","#facc15","#60a5fa","#fb7185"]
ICONS = dict(zip(COLORS, ["🟦","🩷","🟪","🟩","🟧","🟨","🔹","🟥"]))
OBJECTIVES = ["SCORE SPRINT","GEM HUNT","ZONE BREAK",
              "LINE QUOTA","TREASURE RUN","COMBO CHALLENGE"]
ZONES = [(0,4,0,4,"NORTHWEST"),(0,4,4,8,"NORTHEAST"),
         (4,8,0,4,"SOUTHWEST"),(4,8,4,8,"SOUTHEAST")]

st.markdown("""
<style>
.stApp {
  background:radial-gradient(circle at 12% 2%,#172849 0,transparent 28%),
             linear-gradient(145deg,#080d19,#101a2e 58%,#0b1020);
  color:#f1f5f9;
}
[data-testid="stHeader"]{background:transparent}
.block-container{max-width:1180px;padding-top:1rem}
div[data-testid="stButton"]>button{
  border:1px solid #31425f;border-radius:14px;color:#f1f5f9;
  background:linear-gradient(145deg,#18253d,#111b2d);
  min-height:2.55rem;font-weight:700;transition:.12s ease;
}
div[data-testid="stButton"]>button:hover{
  border-color:#38bdf8;color:white;transform:translateY(-1px)
}
div[data-testid="stButton"]>button[kind="primary"]{
  background:linear-gradient(135deg,#2563eb,#0e7490);border-color:#38bdf8
}
.hero{text-align:center;padding:.65rem 0 .25rem}
.eyebrow{color:#38bdf8;text-transform:uppercase;font-size:.77rem;
  font-weight:850;letter-spacing:.18em}
.subtitle,.hint{color:#94a3b8}
.panel{padding:.85rem 1rem;border-radius:17px;border:1px solid #273752;
  background:rgba(17,26,45,.94);margin:.35rem 0 .7rem}
.goal-title{color:#f1f5f9;font-size:.87rem;font-weight:850;letter-spacing:.06em}
.goal-copy{color:#c3cee0;font-size:.92rem;margin-top:.25rem}
.fx{display:inline-block;padding:.5rem 1rem;margin:.15rem 0 .6rem;
  border:1px solid #3b82f6;border-radius:999px;color:#e0f2fe;
  background:#14233d;animation:pop .46s cubic-bezier(.2,.8,.2,1)}
@keyframes pop{
  0%{opacity:0;transform:scale(.7) translateY(8px)}
  65%{opacity:1;transform:scale(1.09) translateY(-2px)}
  100%{opacity:1;transform:scale(1) translateY(0)}
}
.board-wrap{width:min(100%,590px);margin:.4rem auto 1rem}
.board{
  display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:5px;
  padding:9px;border:1px solid #2c3c58;border-radius:21px;
  background:linear-gradient(145deg,#121c30,#0d1729);
  box-shadow:0 18px 50px #02061788;
}
.cell{
  aspect-ratio:1;position:relative;display:flex;align-items:center;
  justify-content:center;box-sizing:border-box;overflow:hidden;
  border-radius:9px;text-decoration:none;color:#dbeafe;
  background:#1a263b;border:1px solid #25344c;
  transition:transform .12s ease,border-color .12s ease,filter .12s ease;
  font-size:clamp(.8rem,2vw,1.25rem);font-weight:800;
}
.cell:hover{transform:scale(1.04);border-color:#7dd3fc;filter:brightness(1.12)}
.cell.filled{
  background:linear-gradient(145deg,color-mix(in srgb,var(--block) 86%,white),
                                      var(--block) 68%,color-mix(in srgb,var(--block) 72%,#101827));
  border:1px solid #ffffff38;
  box-shadow:inset 0 2px 0 #ffffff55,inset 0 -4px 0 #07101b44,0 3px 7px #02061766;
}
.cell.zone{outline:1px dashed #a3e635;outline-offset:-3px}
.gem{position:absolute;right:3px;top:1px;font-size:.75rem;
  color:#fde047;text-shadow:0 1px 5px #facc15}
.break-fragment{
  position:absolute;inset:1px;border-radius:8px;background:var(--block);
  box-shadow:inset 0 2px 0 #ffffff66;
  animation:shatter .48s ease-out forwards;pointer-events:none
}
@keyframes shatter{
  0%{opacity:1;transform:scale(1) rotate(0)}
  30%{opacity:1;transform:scale(1.08) rotate(-3deg)}
  100%{opacity:0;transform:scale(.16) rotate(18deg)}
}
.spark{
  position:absolute;width:7px;height:7px;border-radius:50%;
  background:#e0f2fe;pointer-events:none;animation:spark .48s ease-out forwards
}
.spark.s1{left:18%;top:20%;--dx:-15px;--dy:-16px}
.spark.s2{right:15%;top:25%;--dx:17px;--dy:-14px;background:#facc15}
.spark.s3{left:55%;bottom:12%;--dx:8px;--dy:18px;background:#f472b6}
@keyframes spark{
  0%{opacity:1;transform:translate(0,0) scale(1)}
  100%{opacity:0;transform:translate(var(--dx),var(--dy)) scale(.1)}
}
.pieces{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));
  gap:12px;max-width:760px;margin:.4rem auto 1rem}
.piece-card{
  min-height:118px;display:flex;flex-direction:column;align-items:center;
  justify-content:center;gap:9px;padding:10px;border-radius:16px;
  border:1px solid #2b3c58;background:linear-gradient(145deg,#131f34,#0e1728);
  color:#e2e8f0;text-decoration:none;cursor:grab;user-select:none;
  box-shadow:0 8px 22px #02061755
}
.piece-card-link{display:block;color:inherit;text-decoration:none}
.piece-card:hover{border-color:#38bdf8;transform:translateY(-2px)}
.piece-card.selected{border:2px solid #38bdf8;box-shadow:0 0 18px #0ea5e955}
.piece-card.used{opacity:.38;cursor:default}
.piece-name{font-size:.7rem;letter-spacing:.13em;color:#94a3b8;font-weight:800}
.piece-shape{display:grid;gap:3px}
.mini-block{width:19px;height:19px;border-radius:5px;
  box-shadow:inset 0 2px 0 #ffffff66,0 2px 4px #0005}
.mini-empty{width:19px;height:19px}
.menu-art{display:grid;grid-template-columns:repeat(3,54px);
  grid-template-rows:repeat(3,54px);gap:8px;justify-content:center;
  margin:1rem auto 1.4rem}
.menu-block{border-radius:13px;box-shadow:inset 0 3px 0 #ffffff55,0 6px 14px #0006}
.statbox{padding:.8rem;border:1px solid #263650;border-radius:15px;
  background:#111a2d}
</style>
""", unsafe_allow_html=True)


def default_state():
    return {
        "screen":"menu","mode":None,"high_score":0,"total_gems":0,
        "unlocked_campaign":1,"progress_campaign":1,"progress_level":1,
        "all_campaigns_complete":False,"resume_run":None,"effect":None,
        "last_nonce":None,
    }


if "block_blast" not in st.session_state:
    st.session_state.block_blast = default_state()
g = st.session_state.block_blast


def make_spec(campaign, level):
    n = (campaign-1)*100 + level
    d = n-1
    kind = ("score","gems","zone","lines","hybrid","combo")[(level-1)%6]
    s = {"kind":kind,"moves":max(12,20-d//16),
         "name":OBJECTIVES[(level-1)%6]}
    if kind == "score":
        s["score_goal"] = 55+min(145,int(d*1.15))
    elif kind == "gems":
        s["gem_goal"] = 2+min(6,d//18)
    elif kind == "zone":
        s["zone_goal"] = 6+min(22,d//5)
        s["zone"] = ZONES[(n-1)%4]
    elif kind == "lines":
        s["line_goal"] = 2+min(8,d//14)
    elif kind == "hybrid":
        s["score_goal"] = 35+min(95,d)
        s["gem_goal"] = 1+min(4,d//25)
    else:
        s["combo_goal"] = 2+min(1,d//45)
    return s


def deal_pieces():
    return [{"shape":random.choice(SHAPES),"color":random.choice(COLORS)}
            for _ in range(3)]


def checkpoint():
    if g.get("screen") != "game" or g.get("mode") != "campaign":
        return
    g["resume_run"] = {
        "campaign":g["campaign"],"level":g["level"],
        "board":g["board"],"pieces":g["pieces"],"score":g["score"],
        "moves_used":g["moves_used"],"gems":[list(p) for p in g["gems"]],
        "gems_collected":g["gems_collected"],
        "zone_progress":g["zone_progress"],
        "lines_cleared":g["lines_cleared"],"best_combo":g["best_combo"],
        "selected":g["selected"],"status":g["status"],
    }
    g["progress_campaign"],g["progress_level"] = g["campaign"],g["level"]


def start_game(mode,campaign=None,level=None,resume=None):
    c = campaign or g["progress_campaign"]
    lv = level or g["progress_level"]
    g.update({
        "screen":"game","mode":mode,"score":0,
        "board":[[None]*8 for _ in range(8)],"pieces":deal_pieces(),
        "selected":None,"status":"Select a piece, then place it on the board.",
        "effect":None,"break_fx":[],"moves_used":0,"lines_cleared":0,
        "best_combo":0,"gems_collected":0,"zone_progress":0,
        "gems":set(),"zone":None,"zone_cells":set(),"result_kind":None,
    })
    if mode == "endless":
        g["campaign"],g["level"],g["spec"] = None,None,None
        return

    g["campaign"],g["level"],g["spec"] = c,lv,make_spec(c,lv)
    spec = g["spec"]
    if spec["kind"] in ("gems","hybrid"):
        count = min(12,spec["gem_goal"]+2)
        rng = random.Random(c*100003+lv*8731+41)
        g["gems"] = set(rng.sample([(r,col) for r in range(8)
                                    for col in range(8)],count))
    if spec["kind"] == "zone":
        g["zone"] = spec["zone"]
        r0,r1,c0,c1,_ = g["zone"]
        g["zone_cells"] = {(r,col) for r in range(r0,r1)
                           for col in range(c0,c1)}

    if resume:
        try:
            board,pieces = resume["board"],resume["pieces"]
            if len(board)!=8 or any(len(row)!=8 for row in board) or len(pieces)!=3:
                raise ValueError("Invalid saved board")
            g["board"],g["pieces"] = board,pieces
            g["score"] = max(0,int(resume.get("score",0)))
            g["moves_used"] = max(0,int(resume.get("moves_used",0)))
            g["gems"] = {tuple(p) for p in resume.get("gems",[])}
            g["gems_collected"] = max(0,int(resume.get("gems_collected",0)))
            g["zone_progress"] = max(0,int(resume.get("zone_progress",0)))
            g["lines_cleared"] = max(0,int(resume.get("lines_cleared",0)))
            g["best_combo"] = max(0,int(resume.get("best_combo",0)))
            i = resume.get("selected")
            if i in (0,1,2) and g["pieces"][i]:
                g["selected"] = i
            g["status"] = resume.get("status","Progress restored.")
        except (KeyError,TypeError,ValueError,IndexError):
            g["board"],g["pieces"] = [[None]*8 for _ in range(8)],deal_pieces()
            g["selected"],g["score"],g["moves_used"] = None,0,0
            g["status"] = "Save couldn't be restored; this level restarted."
    else:
        g["resume_run"] = None
        if g["all_campaigns_complete"]:
            g["all_campaigns_complete"] = False

    g["progress_campaign"],g["progress_level"] = c,lv
    checkpoint()


def can_place(shape,row,col):
    for dx,dy in shape:
        r,c = row+dy,col+dx
        if not (0<=r<8 and 0<=c<8) or g["board"][r][c] is not None:
            return False
    return True


def has_any_move():
    return any(can_place(p["shape"],r,c)
               for p in g["pieces"] if p is not None
               for r in range(8) for c in range(8))


def objective_complete():
    if g["mode"] != "campaign":
        return False
    s,k = g["spec"],g["spec"]["kind"]
    if k == "score": return g["score"] >= s["score_goal"]
    if k == "gems": return g["gems_collected"] >= s["gem_goal"]
    if k == "zone": return g["zone_progress"] >= s["zone_goal"]
    if k == "lines": return g["lines_cleared"] >= s["line_goal"]
    if k == "hybrid":
        return g["score"] >= s["score_goal"] and g["gems_collected"] >= s["gem_goal"]
    return g["best_combo"] >= s["combo_goal"]


def finish_level():
    g["screen"] = "result"
    g["completed_campaign"],g["completed_level"] = g["campaign"],g["level"]
    g["total_gems"] += 2+g["level"]//10
    g["resume_run"] = None
    if g["level"] < 100:
        g["progress_campaign"],g["progress_level"] = g["campaign"],g["level"]+1
        g["result_kind"] = "win"
    elif g["campaign"] < 11:
        g["progress_campaign"],g["progress_level"] = g["campaign"]+1,1
        g["unlocked_campaign"] = max(g["unlocked_campaign"],g["campaign"]+1)
        g["result_kind"] = "win"
    else:
        g["progress_campaign"],g["progress_level"] = 11,100
        g["unlocked_campaign"],g["all_campaigns_complete"] = 11,True
        g["result_kind"] = "complete"


def advance_turn():
    if all(p is None for p in g["pieces"]):
        g["pieces"] = deal_pieces()
        g["status"] = "New pieces — keep going!"
    if g["mode"] == "campaign":
        if objective_complete():
            finish_level()
        elif g["moves_used"] >= g["spec"]["moves"]:
            g.update(screen="result",result_kind="loss",
                     status="Out of moves.",resume_run=None)
        elif not has_any_move():
            g.update(screen="result",result_kind="loss",
                     status="No pieces fit.",resume_run=None)
        else:
            checkpoint()
    elif not has_any_move():
        g.update(screen="result",result_kind="endless_over",
                 status="No pieces fit.")


def place_piece(row,col,piece_index=None):
    i = g["selected"] if piece_index is None else piece_index
    if i not in (0,1,2) or g["pieces"][i] is None:
        g["status"] = "Choose an available piece first."
        return
    p = g["pieces"][i]
    if not can_place(p["shape"],row,col):
        g["status"] = "That piece doesn't fit there."
        return

    placed = [(row+dy,col+dx,p["color"]) for dx,dy in p["shape"]]
    for rr,cc,color in placed:
        g["board"][rr][cc] = color
    g["score"] += len(p["shape"])
    g["pieces"][i],g["selected"] = None,None
    if g["mode"] == "campaign":
        g["moves_used"] += 1

    rows = [r for r in range(8)
            if all(g["board"][r][c] is not None for c in range(8))]
    cols = [c for c in range(8)
            if all(g["board"][r][c] is not None for r in range(8))]
    if rows or cols:
        cells = {(r,c) for r in rows for c in range(8)}
        cells.update((r,c) for c in cols for r in range(8))
        gems_found = len(g["gems"] & cells)
        zone_hits = len(g["zone_cells"] & cells)
        clear_colors = {
            (r,c,g["board"][r][c]) for r,c in cells
            if g["board"][r][c] is not None
        }
        g["break_fx"] = [
            {"r":r,"c":c,"color":color,"gem":(r,c) in g["gems"]}
            for r,c,color in clear_colors
        ]
        lines = len(rows)+len(cols)
        for r in rows:
            for c in range(8): g["board"][r][c] = None
        for c in cols:
            for r in range(8): g["board"][r][c] = None
        g["gems"].difference_update(cells)
        g["gems_collected"] += gems_found
        g["total_gems"] += gems_found
        g["zone_progress"] += zone_hits
        g["lines_cleared"] += lines
        g["best_combo"] = max(g["best_combo"],lines)
        g["score"] += lines*10
        g["effect"] = {"kind":"clear","lines":lines,"gems":gems_found}
        g["status"] = f"Cleared {lines} line(s)!"
    else:
        g["break_fx"] = []
        g["effect"] = {"kind":"place"}
        g["status"] = "Piece placed. Keep building."

    g["high_score"] = max(g["high_score"],g["score"])
    advance_turn()


def continue_campaign():
    if g["all_campaigns_complete"]:
        start_game("campaign",11,1)
    elif isinstance(g.get("resume_run"),dict):
        snap = g["resume_run"]
        start_game("campaign",g["progress_campaign"],g["progress_level"],snap)
    else:
        start_game("campaign",g["progress_campaign"],g["progress_level"])


def process_query_action():
    action = st.query_params.get("bb_action")
    if not action:
        return
    nonce = st.query_params.get("bb_nonce")
    if nonce != g.get("last_nonce"):
        g["last_nonce"] = nonce
        if action == "select":
            try:
                i = int(st.query_params.get("piece","-1"))
                if i in (0,1,2) and g.get("pieces") and g["pieces"][i]:
                    g["selected"] = i
                    g["status"] = "Click a board cell or drop this piece onto it."
                    checkpoint()
            except (TypeError,ValueError):
                pass
        elif action in ("place","drop") and g.get("screen") == "game":
            try:
                r,c = int(st.query_params["row"]),int(st.query_params["col"])
                pi = int(st.query_params.get("piece","-1")) if action=="drop" else None
                if pi in (0,1,2):
                    g["selected"] = pi
                if 0<=r<8 and 0<=c<8:
                    place_piece(r,c,pi if pi in (0,1,2) else None)
            except (KeyError,TypeError,ValueError):
                pass
    st.query_params.clear()


def board_html():
    stamp = time.time_ns()
    fx = {(x["r"],x["c"]):x for x in g.get("break_fx",[])}
    out = ['<div class="board-wrap"><div class="board">']
    for r in range(8):
        for c in range(8):
            value = g["board"][r][c]
            gem = (r,c) in g["gems"]
            zone = (r,c) in g["zone_cells"]
            classes = ["cell"]
            style = ""
            label = ""
            if value is not None:
                classes.append("filled")
                style = f"--block:{value};"
                label = "■"
            if zone:
                classes.append("zone")
            href = f"?bb_action=place&row={r}&col={c}&bb_nonce={stamp+r*8+c}"
            drop = (
                "ondragover=\"event.preventDefault()\" "
                "ondrop=\"event.preventDefault();"
                "const p=event.dataTransfer.getData('text/plain');"
                f"window.location.href='?bb_action=drop&piece='+p+'&row={r}&col={c}"
                "&bb_nonce='+Date.now()\""
            )
            out.append(
                f'<a class="{" ".join(classes)}" style="{style}" '
                f'href="{href}" aria-label="Board row {r+1}, column {c+1}" '
                f'{drop}>{label}'
            )
            if gem:
                out.append('<span class="gem">◆</span>')
            broken = fx.get((r,c))
            if broken:
                out.append(
                    f'<span class="break-fragment" '
                    f'style="--block:{broken["color"]}"></span>'
                    '<i class="spark s1"></i><i class="spark s2"></i>'
                    '<i class="spark s3"></i>'
                )
            out.append("</a>")
    out.append("</div></div>")
    g["break_fx"] = []
    return "".join(out)


def piece_cards_html():
    stamp = time.time_ns()
    out = ['<div class="pieces">']
    for i,p in enumerate(g["pieces"]):
        if p is None:
            out.append('<div class="piece-card used"><div class="piece-name">USED</div></div>')
            continue
        shape = p["shape"]
        width = max(x for x,_ in shape)+1
        height = max(y for _,y in shape)+1
        cells = {tuple(x) for x in shape}
        selected = " selected" if g["selected"] == i else ""
        out.append(
            f'<div class="piece-card{selected}" draggable="true" '
            f'ondragstart="event.dataTransfer.setData(\'text/plain\',\'{i}\')">'
            f'<div class="piece-name">PIECE {i+1}</div>'
            f'<a class="piece-card-link" href="?bb_action=select&piece={i}'
            f'&bb_nonce={stamp+i}"><div class="piece-shape" '
            f'style="grid-template-columns:repeat({width},19px)">'
        )
        for y in range(height):
            for x in range(width):
                if (x,y) in cells:
                    out.append(f'<span class="mini-block" style="background:{p["color"]}"></span>')
                else:
                    out.append('<span class="mini-empty"></span>')
        out.append("</div></a></div>")
    out.append("</div>")
    return "".join(out)


def backup_data():
    checkpoint()
    keys = ("high_score","total_gems","unlocked_campaign","progress_campaign",
            "progress_level","all_campaigns_complete","resume_run")
    return {"format":"block-blast-save-v1",
            "progress":{k:g.get(k) for k in keys}}


def load_backup(data):
    p = data.get("progress",{})
    for key in ("high_score","total_gems","unlocked_campaign",
                "progress_campaign","progress_level"):
        if key in p: g[key] = int(p[key])
    g["unlocked_campaign"] = min(11,max(1,g["unlocked_campaign"]))
    g["progress_campaign"] = min(11,max(1,g["progress_campaign"]))
    g["progress_level"] = min(100,max(1,g["progress_level"]))
    g["all_campaigns_complete"] = bool(p.get("all_campaigns_complete",False))
    g["resume_run"] = p.get("resume_run")
    g["screen"],g["effect"] = "menu",None


def render_menu():
    st.markdown(
        "<div class='hero'><div class='eyebrow'>ENDLESS ARCADE</div>"
        "<h1>BLOCK BLAST</h1><div class='subtitle'>"
        "Place · Clear · Keep going</div></div>",
        unsafe_allow_html=True,
    )
    art = (
        '<div class="menu-art">'
        '<div class="menu-block" style="background:#38bdf8"></div>'
        '<div class="menu-block" style="background:#a78bfa"></div>'
        '<div class="menu-block" style="background:#34d399"></div>'
        '<div class="menu-block" style="background:#fb923c"></div>'
        '<div></div><div class="menu-block" style="background:#f472b6"></div>'
        '<div class="menu-block" style="background:#60a5fa"></div>'
        '<div class="menu-block" style="background:#facc15"></div>'
        '<div class="menu-block" style="background:#38bdf8"></div></div>'
    )
    st.markdown(art,unsafe_allow_html=True)
    a,b,c = st.columns(3)
    a.metric("Personal best",g["high_score"])
    b.metric("Gems banked",g["total_gems"])
    if g["all_campaigns_complete"]:
        progress = "All 11 campaigns complete"
    else:
        progress = (f"Campaign {g['progress_campaign']}/11 · "
                    f"Level {g['progress_level']}/100 · "
                    f"{CAMPAIGNS[g['progress_campaign']-1]}")
    c.metric("Campaign progress",progress)
    left,right = st.columns(2)
    with left:
        if st.button("▶  Continue Campaign",type="primary",
                     use_container_width=True,key="continue_campaign"):
            continue_campaign()
            st.rerun()
    with right:
        if st.button("∞  Endless Mode",use_container_width=True,key="endless_mode"):
            start_game("endless")
            st.rerun()
    st.markdown(
        "<div class='panel'><div class='goal-title'>11 CAMPAIGNS · "
        "100 LEVELS EACH</div><div class='goal-copy'>Score targets, gem "
        "hunts, zone breaks, line quotas, treasure runs, and combo challenges."
        "</div></div>",unsafe_allow_html=True)
    st.caption("Progress stays during this session. Download a sidebar backup "
               "to keep it between sessions.")


def render_game():
    left,title,_ = st.columns([1,3,1])
    with left:
        if st.button("← Main menu",key="return_main"):
            checkpoint()
            g["screen"] = "menu"
            st.rerun()
    with title:
        st.markdown(
            "<div class='hero'><div class='eyebrow'>BLOCK BLAST</div></div>",
            unsafe_allow_html=True,
        )

    a,b,c = st.columns(3)
    a.metric("Score",g["score"])
    b.metric("Personal best",g["high_score"])
    if g["mode"] == "campaign":
        name = CAMPAIGNS[g["campaign"]-1]
        c.metric(f"Campaign {g['campaign']} · {name}",f"Level {g['level']} / 100")
        s,k = g["spec"],g["spec"]["kind"]
        moves = s["moves"]-g["moves_used"]
        if k=="score": detail=f"Score {g['score']} / {s['score_goal']} · Moves left {moves}"
        elif k=="gems": detail=f"Gems {g['gems_collected']} / {s['gem_goal']} · Moves left {moves}"
        elif k=="zone": detail=f"{g['zone'][4].title()} blocks {g['zone_progress']} / {s['zone_goal']} · Moves {moves}"
        elif k=="lines": detail=f"Lines {g['lines_cleared']} / {s['line_goal']} · Moves {moves}"
        elif k=="hybrid": detail=f"Score {g['score']}/{s['score_goal']} · Gems {g['gems_collected']}/{s['gem_goal']} · Moves {moves}"
        else: detail=f"Best multi-line clear {g['best_combo']} / {s['combo_goal']} · Moves {moves}"
        title_text=f"LEVEL {g['level']} · {s['objective_name']}"
    else:
        c.metric("Mode","Endless")
        title_text,detail="ENDLESS · SURVIVE AS LONG AS YOU CAN",f"Score {g['score']} · No move limit"

    st.markdown(
        f"<div class='panel'><div class='goal-title'>{title_text}</div>"
        f"<div class='goal-copy'>{detail}</div>"
        f"<div class='hint'>{g['status']}</div></div>",
        unsafe_allow_html=True,
    )
    effect = g.get("effect")
    if effect:
        if effect["kind"]=="clear":
            msg=f"💥 {effect['lines']} line(s) cleared!"
            if effect["gems"]: msg += f" &nbsp; ✨ 💎 +{effect['gems']} gem(s)"
        else:
            msg="🧱 Block placed"
        st.markdown(f"<div class='fx'>{msg}</div>",unsafe_allow_html=True)
        g["effect"] = None

    event = BLOCK_UI(
        board=g["board"],
        pieces=g["pieces"],
        gems=[list(cell) for cell in g["gems"]],
        zone_cells=[list(cell) for cell in g["zone_cells"]],
        selected=g["selected"],
        break_fx=g.get("break_fx", []),
        key="block_blast_game_ui",
        default=None,
    )
    g["break_fx"] = []

    if isinstance(event, dict):
        event_id = event.get("id")
        if event_id and event_id != g.get("last_component_event"):
            g["last_component_event"] = event_id
            action = event.get("action")
            if action == "select":
                try:
                    index = int(event.get("piece", -1))
                    if index in (0, 1, 2) and g["pieces"][index] is not None:
                        g["selected"] = index
                        g["status"] = (
                            "Click a board cell or drag the piece onto it."
                        )
                        checkpoint()
                except (TypeError, ValueError):
                    pass
            elif action in ("place", "drop"):
                try:
                    row, col = int(event["row"]), int(event["col"])
                    piece_index = None
                    if action == "drop":
                        piece_index = int(event["piece"])
                    if 0 <= row < 8 and 0 <= col < 8:
                        place_piece(row, col, piece_index)
                except (KeyError, TypeError, ValueError):
                    pass
            st.rerun()


def render_result():
    result = g["result_kind"]
    if result == "win":
        st.success(f"Level complete — Campaign {g['completed_campaign']}, "
                   f"Level {g['completed_level']}.")
        st.metric("Level score",g["score"])
        a,c = st.columns(2)
        with a:
            if st.button("Next level",type="primary",use_container_width=True):
                start_game("campaign",g["progress_campaign"],g["progress_level"])
                st.rerun()
        with c:
            if st.button("Main menu",use_container_width=True):
                g["screen"]="menu"; st.rerun()
    elif result == "complete":
        st.success("You cleared all 1,100 campaign levels!")
        if st.button("Replay Campaign 11",type="primary",use_container_width=True):
            start_game("campaign",11,1); st.rerun()
        if st.button("Main menu",use_container_width=True):
            g["screen"]="menu"; st.rerun()
    elif result == "loss":
        st.warning(f"Level ended: {g['status']}")
        a,b = st.columns(2)
        with a:
            if st.button("Try again",type="primary",use_container_width=True):
                start_game("campaign",g["campaign"],g["level"]); st.rerun()
        with b:
            if st.button("Main menu",use_container_width=True):
                g["screen"]="menu"; st.rerun()
    else:
        st.info(f"Endless run complete. Final score: {g['score']}")
        a,b = st.columns(2)
        with a:
            if st.button("Play again",type="primary",use_container_width=True):
                start_game("endless"); st.rerun()
        with b:
            if st.button("Main menu",use_container_width=True):
                g["screen"]="menu"; st.rerun()


# A checkpoint is kept for the sidebar backup and Main menu action.
if g.get("screen") == "game" and g.get("mode") == "campaign":
    checkpoint()

with st.sidebar:
    st.markdown("## 🧱 Block Blast")
    st.caption("11 campaigns · 100 levels each")
    st.markdown("### Progress backup")
    st.caption("Download a save file to keep progress between sessions.")
    st.download_button(
        "Download progress",
        data=json.dumps({
            "format":"block-blast-save-v1",
            "progress":{
                key:g.get(key) for key in (
                    "high_score","total_gems","unlocked_campaign",
                    "progress_campaign","progress_level",
                    "all_campaigns_complete","resume_run")
            }
        },indent=2),
        file_name="block_blast_progress.json",
        mime="application/json",
        use_container_width=True,
    )
    uploaded = st.file_uploader("Load a progress file",type=["json"])
    if st.button("Load backup",disabled=uploaded is None,
                 use_container_width=True,key="load_backup"):
        try:
            data = json.loads(uploaded.getvalue().decode("utf-8"))["progress"]
            for key in ("high_score","total_gems","unlocked_campaign",
                        "progress_campaign","progress_level"):
                if key in data: g[key] = int(data[key])
            g["unlocked_campaign"] = min(11,max(1,g["unlocked_campaign"]))
            g["progress_campaign"] = min(11,max(1,g["progress_campaign"]))
            g["progress_level"] = min(100,max(1,g["progress_level"]))
            g["all_campaigns_complete"] = bool(
                data.get("all_campaigns_complete",False))
            g["resume_run"] = data.get("resume_run")
            g["screen"],g["effect"] = "menu",None
            st.rerun()
        except (ValueError,TypeError,KeyError,json.JSONDecodeError):
            st.error("That save file couldn't be loaded.")
    st.markdown("---")
    st.markdown("### How to play")
    st.markdown("Select then click a board cell, or drag a piece onto the board. "
                "Clear full rows and columns. Gem markers are collected when "
                "their row or column clears.")

if g["screen"] == "menu":
    render_menu()
elif g["screen"] == "game":
    render_game()
else:
    render_result()

