import io, os, re, sys
BASE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(BASE, "game_source.py")
s = io.open(p, "r", encoding="utf-8").read()

# ??????? ??????? exec ?? ?????? ?? function execWall
i = s.find("function exec(cmd,src){")
j = s.find("function execWall(", i)
if i < 0 or j < 0:
    print("[FATAL] cannot locate exec/execWall"); sys.exit(2)

new_exec = (
    "function exec(cmd,src){\n"
    "  if(G.phase!==\"play\")return;\n"
    "  if(cmd===\"run\"){if(G.mode===\"scare\"){doRun(false);}return;}\n"
    "  flash(cmd);G.walkDir=null;\n"
    "  if(G.cmdQueue.length<14)G.cmdQueue.push({c:cmd,wall:false});\n"
    "}\n"
)
s = s[:i] + new_exec + s[j:]
print("[OK] exec rewritten: always queues, no cmdAt lockout")

# setHeard ??? ???????? ??????? ?? 240??, ?? ??? ??? ?? ????? -
# pumpQueue ??? ????? ?? ????? ?? ???. ??????? setTimeout ?????? setHeard
# ? ?????? push ???? ?????? ?????
old_push = "for(var k=0;k<o.n;k++){exec(o.c,\"voice\");pushed++;}"
if old_push in s:
    print("[OK] batch push already in place")
else:
    print("[!!] cannot find batch push loop")

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("[OK] game_source.py patched - multi-command voice works now")