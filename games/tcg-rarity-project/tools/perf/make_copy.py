# 測る用の複製を /tmp/perf/index.html に作る（ゲームの本体は変えない）：1フレームの時間と描く量を記録し、中の変数を外から見えるようにする
import os, sys
sys.path.insert(0,'/home/claude/battle'); os.makedirs('/tmp/perf',exist_ok=True)
from build import build
s=build(plain=True)
def r(a,b,n):
    global s; assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
r('requestAnimationFrame(frame)','requestAnimationFrame(__fr)',2)
r('function frame(now) {','''const __M = window.__M = {on: 0, js: [], calls: [], tri: [], passes: [], gap: [], last: 0, r: renderer, scene, blurRT, get tween() { return tweens.length; }};
renderer.info.autoReset = false; { const rr = renderer.render.bind(renderer); renderer.render = (a, b) => { __M.p++; const t = renderer.getRenderTarget(), v = t ? t.width * t.height : renderer.domElement.width * renderer.domElement.height; __M.px += v; rr(a, b); }; }
function __fr(now) { renderer.info.reset(); __M.p = 0; __M.px = 0; const t = performance.now(); frame(now); const e = performance.now() - t; if (__M.on) { __M.js.push(e); __M.calls.push(renderer.info.render.calls); __M.tri.push(renderer.info.render.triangles); __M.passes.push(__M.p); __M.gap.push(now - __M.last); __M.pxl = __M.px; } __M.last = now; }
function frame(now) {''',1)
open('/tmp/perf/index.html','w',encoding='utf-8').write(s); print('作った',len(s))
