import io, os, sys, re
BASE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(BASE, "game_source.py")
s = io.open(p, "r", encoding="utf-8").read()

def find_func(s, name):
    """Finds function by name and returns (start_idx, end_idx) including closing brace."""
    # Match: function NAME(...){...}
    pattern = r'function\s+' + re.escape(name) + r'\s*\([^)]*\)\s*\{'
    m = re.search(pattern, s)
    if not m: return None
    start = m.start()
    # Find matching closing brace
    depth = 0
    i = m.end() - 1  # position of opening brace
    for j in range(i, len(s)):
        if s[j] == '{': depth += 1
        elif s[j] == '}':
            depth -= 1
            if depth == 0:
                return (start, j+1)
    return None

def replace_func(s, name, new_body):
    """Replace entire function with new body."""
    bounds = find_func(s, name)
    if not bounds:
        print(f"[!!] function {name} not found"); return s, False
    start, end = bounds
    s = s[:start] + new_body + s[end:]
    print(f"[OK] replaced function {name}")
    return s, True

ok = True

# 1. Replace exec() to clear walkDir
new_exec = '''function exec(cmd, src) {
  if (G.phase !== "play") return;
  G.walkDir = null;  // ?????????? autowalk ??? ????? ????? ???????
  G.girl.cmdQueue = G.girl.cmdQueue || [];
  G.girl.cmdQueue.push(cmd);
  if (cmd === "????" && G.mode === "scare") {
    G.scareT = 0;
    G.mode = "run";
    G.girl.runT = 1.0;
  }
}'''
s, r = replace_func(s, 'exec', new_exec)
if not r: ok = False

# 2. Replace setHeard() to handle partial correctly and not duplicate
new_setHeard = '''function setHeard(txt, final) {
  G.heard = txt;
  var hear = document.getElementById("hear");
  if (hear) hear.textContent = txt;
  
  // Partial results - only for "????" in scare mode (urgent)
  if (!final) {
    if (G.mode === "scare") {
      var lc = txt.toLowerCase().replace(/?/g, "?");
      if (lc.includes("????") || lc.includes("???") || lc.includes("??????")) {
        exec("????", "partial");
      }
    }
    return;
  }
  
  // Final result - parse and execute
  var cmds = matchAll(txt);
  for (var i = 0; i < cmds.length; i++) {
    exec(cmds[i].c, "final");
    // If it's a "do konca" command, set walkDir after queue is processed
    if (cmds[i].wall) {
      var diri = {left:0, up:1, right:2, down:3};
      if (cmds[i].c in diri) G.walkDir = diri[cmds[i].c];
    }
  }
}'''
s, r = replace_func(s, 'setHeard', new_setHeard)
if not r: ok = False

# 3. Replace matchAll() to handle counts and merging
new_matchAll = '''function matchAll(txt) {
  var s = txt.toLowerCase().replace(/?/g, "?").replace(/[^?-?0-9 ]/g, " ").replace(/\\s+/g, " ").trim();
  var words = s.split(" ").filter(w => w);
  var res = [];
  
  var DIRS = {
    "?????": "left", "??????": "left", "????": "left",
    "??????": "right", "???????": "right", "?????": "right",
    "?????": "up", "??????": "up", "????": "up",
    "????": "down", "?????": "down",
    "?????": "back", "???????": "back", "?????????": "back", "???????": "back",
    "??????": "fwd", "???": "fwd", "??????": "fwd", "??????": "fwd", "?????????": "fwd"
  };
  var NUMS = {
    "????":1,"????":1,"????":1,"???":2,"???":2,"???":3,"??????":4,"????":5,
    "?????":6,"????":7,"??????":8,"??????":9,"??????":10
  };
  var SKIP = {"???":1,"????":1,"????":1,"???":1,"????":1,"?????":1,"??????":1,"??????":1};
  
  for (var i = 0; i < words.length; i++) {
    var w = words[i];
    
    // Skip filler words
    if (SKIP[w]) continue;
    
    // Check for number
    var n = NUMS[w] || (w.match(/^\\d+$/) ? parseInt(w) : 0);
    
    // Check for "?? ?????"
    if (w === "??" && i+1 < words.length && words[i+1] === "?????") {
      i++; // skip "?????"
      // Look for direction after
      if (i+1 < words.length && DIRS[words[i+1]]) {
        res.push({c: DIRS[words[i+1]], n: 1, wall: true});
        i++;
      } else if (res.length > 0) {
        // Apply to last command
        res[res.length-1].wall = true;
      }
      continue;
    }
    
    // Check for direction
    if (DIRS[w]) {
      var cmd = DIRS[w];
      // Look for count after direction
      var count = 1;
      if (i+1 < words.length) {
        var nw = words[i+1];
        var nn = NUMS[nw] || (nw.match(/^\\d+$/) ? parseInt(nw) : 0);
        if (nn > 0) {
          count = nn;
          i++; // consume number
          // Skip "???/????" after number
          if (i+1 < words.length && SKIP[words[i+1]]) i++;
        } else if (SKIP[nw]) {
          i++; // skip "???" if it comes right after direction
        }
      }
      
      // Merge with previous if same command
      if (res.length > 0 && res[res.length-1].c === cmd && !res[res.length-1].wall) {
        res[res.length-1].n += count;
      } else {
        res.push({c: cmd, n: count, wall: false});
      }
      continue;
    }
    
    // Number without direction - apply to previous
    if (n > 0 && res.length > 0) {
      res[res.length-1].n = n;
    }
  }
  
  // Expand counts into individual commands for queue
  var expanded = [];
  for (var i = 0; i < res.length; i++) {
    var cmd = res[i];
    for (var j = 0; j < cmd.n; j++) {
      expanded.push({c: cmd.c, wall: cmd.wall && j === 0});
    }
    // For wall commands, only first is wall, rest are regular
    if (cmd.wall && cmd.n > 1) {
      // Actually wall means "go until wall", so we just set walkDir once
      // Don't expand wall commands
      expanded = expanded.slice(0, -cmd.n + 1);
      expanded.push(cmd);
    }
  }
  
  return expanded;
}'''
s, r = replace_func(s, 'matchAll', new_matchAll)
if not r: ok = False

# 4. Fix update() to process command queue
# Find the section in update that handles movement
if 'G.girl.cmdQueue' not in s:
    # Add queue processing to update function
    # Find where girl movement is updated
    anchor = 'if (G.girl.mv) {'
    if anchor in s:
        queue_code = '''  // Process command queue when not moving
  if (!G.girl.mv && G.phase === "play" && G.mode === "play") {
    var q = G.girl.cmdQueue || [];
    if (q.length > 0) {
      var cmd = q.shift();
      var diri = {left:0, up:1, right:2, down:3};
      if (cmd === "back") {
        if (G.hist.length > 0) {
          var prev = G.hist.pop();
          step(prev.x, prev.y);
        }
      } else if (cmd === "fwd" && G.lastDir !== null) {
        var dx = [?1, 0, 1, 0][G.lastDir];
        var dy = [0, ?1, 0, 1][G.lastDir];
        step(G.girl.x + dx, G.girl.y + dy);
      } else if (cmd in diri) {
        var d = diri[cmd];
        var dx = [?1, 0, 1, 0][d];
        var dy = [0, ?1, 0, 1][d];
        step(G.girl.x + dx, G.girl.y + dy);
        G.lastDir = d;
      }
    } else if (G.walkDir !== null) {
      // Autowalk in walkDir direction until wall
      var d = G.walkDir;
      var dx = [?1, 0, 1, 0][d];
      var dy = [0, ?1, 0, 1][d];
      step(G.girl.x + dx, G.girl.y + dy);
    }
  }
'''
        # Insert after the movement update block
        idx = s.find(anchor)
        # Find the end of this if block
        depth = 0
        for j in range(idx, len(s)):
            if s[j] == '{': depth += 1
            elif s[j] == '}':
                depth -= 1
                if depth == 0:
                    s = s[:j+1] + '\n' + queue_code + s[j+1:]
                    print("[OK] added queue processing to update")
                    break

if not ok:
    print("[FATAL] some replacements failed"); sys.exit(2)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("[OK] game_source.py rewritten with proper voice parsing")