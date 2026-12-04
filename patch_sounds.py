import io, os, sys, re
BASE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(BASE, "game_source.py")
s = io.open(p, "r", encoding="utf-8").read()
done = []

# 1. ???????? ?????????? soundLock ? ?????? S
if "soundLock:false," not in s:
    s = s.replace("var S={on:true,lvl:.85,pool:{},ok:{},amb:null,",
                  "var S={on:true,lvl:.85,pool:{},ok:{},amb:null,soundLock:false,", 1)
    done.append("added soundLock")

# 2. ?????????????? play() ????? ????????? lock
old_play = r'''play:function\(k,v\)\{if\(!this\.on\)return;var a=this\.pool\[k\];if\(!a\)return;
  try\{var c=a\.cloneNode\(true\);c\.volume=cl\(this\.lvl\*\(v==null\?1:v\),0,1\);
    var p=c\.play\(\);if\(p&&p\.catch\)p\.catch\(function\(\)\{\}\);\}catch\(e\)\{\}\},'''
new_play = '''play:function(k,v){if(!this.on||this.soundLock)return;var a=this.pool[k];if(!a)return;
  this.soundLock=true;var self=this;
  try{var c=a.cloneNode(true);c.volume=cl(this.lvl*(v==null?1:v),0,1);
    c.onended=function(){self.soundLock=false;};
    c.onerror=function(){self.soundLock=false;};
    setTimeout(function(){self.soundLock=false;},800);
    var p=c.play();if(p&&p.catch)p.catch(function(){self.soundLock=false;});}catch(e){this.soundLock=false;}},'''
if re.search(old_play, s):
    s = re.sub(old_play, new_play, s, count=1)
    done.append("play uses soundLock")
else:
    # ????????? ??????? ???????
    if "this.soundLock=true" not in s:
        s = s.replace("play:function(k,v){if(!this.on)return;",
                      "play:function(k,v){if(!this.on||this.soundLock)return;", 1)
        done.append("play checks soundLock (simple)")

# 3. ????????? ??????? understand/thanks ?? 30%
old_understand = 'if(pushed)setTimeout(function(){if(!S.play("understand",1))S.play("safe",.5);},140);'
new_understand = 'if(pushed&&Math.random()<.3)setTimeout(function(){if(Math.random()<.5)S.play("thanks",1);else S.play("understand",1);},140);'
if old_understand in s:
    s = s.replace(old_understand, new_understand, 1)
    done.append("understand/thanks 30% chance")
else:
    # ????????? ????? ????? regex
    pattern = r'if\(pushed\)setTimeout\(function\(\)\{[^}]+S\.play\("understand"'
    if re.search(pattern, s):
        s = re.sub(pattern, 
                   'if(pushed&&Math.random()<.3)setTimeout(function(){if(Math.random()<.5)S.play("thanks",1);else S.play("understand",1);',
                   s, count=1)
        done.append("understand/thanks 30% (regex)")

# 4. ?????????? cmdQueue ?? 8 ??????
old_queue = 'if(G.cmdQueue.length<14)G.cmdQueue.push'
new_queue = 'if(G.cmdQueue.length<8)G.cmdQueue.push'
count = s.count(old_queue)
if count > 0:
    s = s.replace(old_queue, new_queue)
    done.append(f"cmdQueue limit 8 (found {count})")

# 5. ???????? ?????????????? ????? lock ????? 1.5 ??????? (?????? ?? ?????????)
if "setTimeout(function(){self.soundLock=false;}" not in s:
    # ???? ????? ??? ????????? cloneNode
    pattern = r'(c=a\.cloneNode\(true\);[^}]+)'
    match = re.search(pattern, s)
    if match:
        old = match.group(1)
        new = old + "setTimeout(function(){self.soundLock=false;},1500);"
        s = s.replace(old, new, 1)
        done.append("soundLock auto-reset 1.5s")

# 6. praise ???? ?????????? lock
old_praise = 'if(r.praise){if(!S.play("praise",1))S.play("thanks",.8);heartsBurst();}'
new_praise = 'if(r.praise&&Math.random()<.5){S.play("praise",1);heartsBurst();}'
if old_praise in s:
    s = s.replace(old_praise, new_praise, 1)
    done.append("praise 50% chance")

if not done:
    print("[FATAL] no changes applied"); sys.exit(2)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("[OK] applied: " + "; ".join(done))