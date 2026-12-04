import io, os, sys
BASE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(BASE, "game_source.py")
s = io.open(p, "r", encoding="utf-8").read()

# 1) ???????? ??????? ??????? ????????? ?????? (voice sounds don't overlap)
old_sound = 'var S={on:true,lvl:.85,pool:{},ok:{},amb:null,'
new_sound = '''var S={on:true,lvl:.85,pool:{},ok:{},amb:null,voiceLock:false,'''
if old_sound in s:
    s = s.replace(old_sound, new_sound, 1)
    print("[OK] added voiceLock to sound system")

# 2) ???????? playVoice ????? ??????? ?? ??????????? ?????
old_play = '''play:function(k,v){if(!this.on)return;var a=this.pool[k];if(!a)return;
  try{var c=a.cloneNode(true);c.volume=cl(this.lvl*(v==null?1:v),0,1);
    var p=c.play();if(p&&p.catch)p.catch(function(){});}catch(e){}},'''
new_play = '''play:function(k,v){if(!this.on)return;var a=this.pool[k];if(!a)return;
  try{var c=a.cloneNode(true);c.volume=cl(this.lvl*(v==null?1:v),0,1);
    var p=c.play();if(p&&p.catch)p.catch(function(){});}catch(e){}},
playVoice:function(k,v){if(!this.on||this.voiceLock)return;var a=this.pool[k];if(!a)return;
  this.voiceLock=true;var self=this;
  try{var c=a.cloneNode(true);c.volume=cl(this.lvl*(v==null?1:v),0,1);
    c.onended=function(){self.voiceLock=false;};
    c.onerror=function(){self.voiceLock=false;};
    var p=c.play();if(p&&p.catch)p.catch(function(){self.voiceLock=false;});}catch(e){this.voiceLock=false;}},'''
if old_play in s:
    s = s.replace(old_play, new_play, 1)
    print("[OK] added playVoice method with lock")

# 3) ???????? understand/thanks ??????: thanks ?????? ????? (20%) ?????? understand
old_voice = 'if(pushed)setTimeout(function(){if(!S.play("understand",1))S.play("safe",.5);},140);'
new_voice = 'if(pushed)setTimeout(function(){if(Math.random()<.2){S.playVoice("thanks",1);}else{S.playVoice("understand",1);}},140);'
if old_voice in s:
    s = s.replace(old_voice, new_voice, 1)
    print("[OK] thanks plays 20% instead of understand")

# 4) praise ?????? ?? "???????" ? ????? playVoice
old_praise = 'if(r.praise){if(!S.play("praise",1))S.play("safe",.9);heartsBurst();}'
new_praise = 'if(r.praise){S.playVoice("praise",1);heartsBurst();}'
if old_praise in s:
    s = s.replace(old_praise, new_praise, 1)
    print("[OK] praise uses playVoice")

# 5) safe.wav ? finishEscape ? ???????? ??? ????, ??? ?????????
# (?? ?????? ?????? ??? ???????? ?????? ??? penalty)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("[OK] game_source.py patched - voice sounds no longer overlap")