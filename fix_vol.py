import io, os, sys
BASE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(BASE, "game_source.py")
s = io.open(p, "r", encoding="utf-8").read()

REPL = [
 ('var S={on:true,vol:.85,pool:{},ok:{},amb:null,',
  'var S={on:true,lvl:.85,pool:{},ok:{},amb:null,'),
 ('a.volume=s.on?s.vol:0;',
  'a.volume=s.on?s.lvl:0;'),
 ('vol:function(){var v=this.on?this.vol:0;',
  'applyVol:function(){var v=this.on?this.lvl:0;'),
 ('c.volume=cl(this.vol*(v==null?1:v),0,1);',
  'c.volume=cl(this.lvl*(v==null?1:v),0,1);'),
 ('a.addEventListener("loadeddata",function(){s.amb=a;s.vol();});',
  'a.addEventListener("loadeddata",function(){s.amb=a;s.applyVol();'
  'if(s.on){var q=a.play();if(q&&q.catch)q.catch(function(){});}});'),
 ('if(p&&p.catch)p.catch(function(){});}catch(e){}this.vol();},',
  'if(p&&p.catch)p.catch(function(){});}catch(e){}this.applyVol();},'),
 ('S.on=!S.on;S.vol();',
  'S.on=!S.on;S.applyVol();'),
]
bad = 0
for old, new in REPL:
    n = s.count(old)
    if n != 1:
        print("[!!] pattern x%d (need 1): %s" % (n, old[:60])); bad += 1; continue
    s = s.replace(old, new, 1)
    print("[OK] patched: %s" % old[:52])
if bad:
    print("[FATAL] %d patterns not applied" % bad); sys.exit(2)

for leftover in ("s.vol:", "s.vol;", "s.vol)", "this.vol*", "this.vol;", "this.vol)", "S.vol;"):
    if leftover in s:
        print("[!!] leftover: " + leftover); sys.exit(3)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("[OK] game_source.py fixed (volume property renamed to lvl, method to applyVol)")