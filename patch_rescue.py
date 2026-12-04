import io, os, sys
BASE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(BASE, "game_source.py")
s = io.open(p, "r", encoding="utf-8").read()

REPLACEMENTS = [
  # Add rescue guard to prevent double-call
  ('function rescue() {\n  if (G.phase !== "play") return;',
   'function rescue() {\n  if (G.phase !== "play" || G.rescueT > 0) return;'),
  
  # Force exit from rescue after 15 seconds
  ('  if (G.phase === "rescue" && G.rescueT > 12) nextLevel();',
   '  if (G.phase === "rescue" && G.rescueT > 15) {\n    console.warn("[rescue] timeout, forcing nextLevel");\n    nextLevel();\n  }'),
  
  # Ensure runner.stage transitions properly
  ('      if (k >= 1) { R.stage = 1; R.t = 0; }',
   '      if (k >= 1) { R.stage = 1; R.t = 0; console.log("[rescue] stage -> run"); }'),
  
  # Log when runner exits screen
  ('      if (R.x < -140 * LO.s) nextLevel();',
   '      if (R.x < -140 * LO.s) { console.log("[rescue] runner exited"); nextLevel(); }'),
  
  # Add safety check in update loop
  ('  if (G.ice <= 0) rescue();',
   '  if (G.ice <= 0 && G.phase === "play") rescue();'),
]

for old, new in REPLACEMENTS:
    if old in s:
        s = s.replace(old, new, 1)
        print("[OK] " + old[:50] + "...")
    else:
        print("[--] skip: " + old[:50] + "...")

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("[OK] game_source.py patched with rescue safeguards")