"""Season trailer: the first screen of the home page (her idea, Nov 14, from the "animated site with video" regulation).

A pinned scene about one and a half screens tall for the game in season: the game's own night colours and glow, its
"weather" drawn on a canvas (snow for Christmas, embers for Halloween, confetti for New Year...), its art glowing, and
its title in its own display font. Scrolling down drops the title letter by letter (and scrolling up brings them back:
the animation follows the scroll position, not time), then the facts come in at the corners. No video file: the scene
is drawn by code, so it weighs a few KB, works the same on phones and has no stock footage or foreign logos.

trailer(g) -> (html, css, js). Reduced motion: no falling letters or particles, everything shown at once.
"""
import html, json, os
import games as G

e = lambda s: html.escape(s, quote=True)

# Weather per game: particle colours, direction (1 = falls, -1 = rises), sizes in px, density (per 10,000 px²), speed.
FX = {
    "christmas":  dict(colors=["#ffffff", "#eaf4ff", "#ffe6a6"], dir=1,  size=[1.2, 3.4], density=1.1, speed=[18, 55], sway=22),
    "newyear":    dict(colors=["#f5cf6b", "#ff6b81", "#f4f3ff", "#7fd0ff"], dir=1, size=[2, 4.5], density=.55, speed=[30, 80], sway=30, confetti=True),
    "halloween":  dict(colors=["#f2a24c", "#ffd58a", "#a98be0"], dir=-1, size=[1, 2.6], density=.45, speed=[12, 36], sway=18),
    "movies":     dict(colors=["#f2c14e", "#ffe4a3", "#ffffff"], dir=-1, size=[.8, 2.2], density=.5, speed=[6, 18], sway=10, beam=True),
    "valentines": dict(colors=["#ef7d9a", "#ffd6e0", "#ffffff"], dir=-1, size=[1.2, 3], density=.5, speed=[12, 30], sway=16),
    "stpatricks": dict(colors=["#e8b84a", "#5fbf73", "#ffe7a3"], dir=-1, size=[1.2, 3], density=.5, speed=[12, 30], sway=16),
    "trivia":     dict(colors=["#ffd23f", "#b48cff", "#ffffff"], dir=-1, size=[1.2, 3], density=.12, speed=[12, 30], sway=14, bulbs=["255,210,63", "180,140,255"]),
    "decades":    dict(colors=["#ff5aa8", "#3fd5ff", "#ffffff"], dir=-1, size=[1.2, 3], density=.45, speed=[12, 30], sway=14),
}
ARROW = ('<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true">'
         '<path d="M13.5 4.5L21 12m0 0l-7.5 7.5M21 12H3"/></svg>')
DOWN = ('<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true">'
        '<path d="M12 4v16m0 0l-6-6m6 6l6-6"/></svg>')


# Which part of the 16:9 frame the wide banner and the narrow phone banner keep (CSS object-position: computer, phone).
FOCUS = {"newyear": ("100% 40%", "80% 50%")}
# Share of the banner's width the title may take on computers (wide display fonts would cover the picture otherwise).
TITLE_FIT = {"newyear": .60, "trivia": .60}
# Eyebrow for the days up to a game's own day, every year: (last day MM-DD, first day MM-DD, text). Picked in the browser by
# the visitor's date, so it goes away by itself.
DAY = {"trivia": ("01-04", "12-28", "National Trivia Day · January 4")}


def video_for(slug, root="."):
    """The season's video if trailer-video/<slug>.mp4 or <slug>-loop.mp4 exists (<slug>.mp4: every frame a keyframe, for
    scrubbing in the "trailer" mode, not needed for the banner; <slug>-loop.mp4: the banner on computers;
    <slug>-m.mp4: a light looping version for phones; <slug>-poster.jpg: the first frame)."""
    has = lambda n: os.path.exists(f"{root}/trailer-video/{n}")
    if not has(f"{slug}.mp4") and not has(f"{slug}-loop.mp4"):
        return None
    pick = lambda *names: next(f"/assets/trailer/{n}" for n in names if has(n))
    return {"src": pick(f"{slug}.mp4", f"{slug}-loop.mp4"), "mobile": pick(f"{slug}-m.mp4", f"{slug}-loop.mp4", f"{slug}.mp4"),
            "loop": pick(f"{slug}-loop.mp4", f"{slug}.mp4"),
            "poster": f"/assets/trailer/{slug}-poster.jpg" if has(f"{slug}-poster.jpg") else ""}


def trailer(g, new=False, video=None, mode="trailer"):
    """mode "trailer": the pinned scene described above. mode "banner": the same scene as a banner on the top half of the
    screen (the games follow right under it): the video loops instead of being scrubbed, no corner facts, and the title
    letters only drop a little as the banner scrolls away."""
    th, rgb = g["theme"], g["rgb"]
    fam, w = g["display"][3].replace('"', "'"), g["display"][1]
    art = G.art(g, g["page_art"].get("trivia-questions", g["icon"]))
    chips = "".join(f"<li>{e(t)}</li>" for _, t in g["chips"])
    fx = json.dumps(FX.get(g["slug"], FX["trivia"]))
    title = g["short"].upper() if g["display"][0] in ("Bungee", "Lilita One", "Righteous") else g["short"]
    label = ("New · " if new else "Now playing · ") + g["holiday"]
    style = (f"--tr-night:{th['night']};--tr-dusk:{th['dusk']};--tr-bone:{th['bone']};--tr-ash:{th['ash']};--tr-ember:{th['ember']};"
             f"--tr-candle:{th['candle']};--tr-glow:{rgb['glow']};--tr-glow2:{rgb['glow2']};--tr-font:{fam};--tr-w:{w}")
    if video and g["slug"] in FOCUS:
        style += f";--tr-pos:{FOCUS[g['slug']][0]};--tr-pos-m:{FOCUS[g['slug']][1]}"
    vid = (f'<video class="trailer__video" muted playsinline preload="auto" poster="{video["poster"]}" '
           f'data-src="{video["src"]}" data-src-m="{video["mobile"]}" data-src-loop="{video["loop"]}" aria-hidden="true"></video>') if video else ""
    d = DAY.get(g["slug"])
    day = f' data-day="{d[1]}|{d[0]}|{e(d[2])}"' if d else ""
    html_ = f'''<section class="trailer{' has-video' if video else ''}{' banner' if mode == 'banner' else ''}{' side-art' if g['slug'] in TITLE_FIT and not video else ''}" style="{style}" data-fit="{TITLE_FIT.get(g['slug'], 1)}" aria-labelledby="tr-title">
<div class="trailer__sticky">
  {vid}
  <canvas class="trailer__fx" data-fx='{fx}' aria-hidden="true"></canvas>
  <div class="trailer__art" aria-hidden="true">{art}</div>
  <div class="trailer__fade" aria-hidden="true"></div>
  <div class="trailer__hero">
    <p class="trailer__eyebrow"{day}>{e(label)}</p>
    <h2 class="trailer__title" id="tr-title" data-text="{e(title)}">{e(title)}</h2>
    <div class="trailer__cta"><a class="trailer__play" href="/{g['slug']}/" data-play>Play {e(g['short'])} {ARROW}</a>
      <a class="trailer__all" href="#games">All games {DOWN}</a></div>
  </div>
  <div class="trailer__orbit" aria-hidden="true">
    <p class="trailer__item trailer__item--tl"><span>Victoria’s Game Nights</span>{e(g['name'].replace("Victoria’s ", ""))}, a quiz for the whole office.<br>A narrator reads every question, teams answer out loud.</p>
    <ul class="trailer__item trailer__item--bl">{chips}</ul>
    <p class="trailer__item trailer__item--br">2–4 teams · about an hour<br>free, no sign-up</p>
  </div>
</div>
</section>'''
    return html_, CSS, JS


CSS = """
.trailer{position:relative;height:190vh;background:var(--tr-night);color:var(--tr-bone)}
body:has(.trailer) .site-head{position:absolute;top:0;left:0;right:0;z-index:5;background:transparent;border-bottom-color:transparent}
body:has(.trailer) .site-nav a:not(.cta){background:rgba(12,12,14,.6);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}
.trailer__sticky{position:sticky;top:0;height:100vh;height:100svh;overflow:hidden;--tr-pad:max(clamp(16px,4vw,56px),calc((100% - 1200px) / 2 + 20px));
 background:radial-gradient(70% 60% at 78% 62%,rgba(var(--tr-glow),.20),transparent 70%),radial-gradient(60% 50% at 10% 10%,rgba(var(--tr-glow2),.12),transparent 70%),var(--tr-night)}
.trailer.banner{height:auto;background:transparent;max-width:var(--wrap,1200px);margin:16px auto 0;padding-inline:20px}
body:has(.trailer.banner) .site-head{position:relative;background:transparent;border-bottom-color:#1c1c22}
body:has(.trailer.banner) .site-nav a:not(.cta){background:none;-webkit-backdrop-filter:none;backdrop-filter:none}
.trailer.banner .trailer__sticky{position:relative;height:clamp(320px,48vh,540px);border-radius:24px;border:1px solid #26262c;--tr-pad:clamp(22px,4vw,56px);
 box-shadow:0 24px 60px rgba(0,0,0,.45),0 0 0 1px rgba(var(--tr-glow),.10)}
.trailer.banner .trailer__fade{background:linear-gradient(to bottom,transparent 55%,rgba(12,12,14,.6) 100%)}
@media (max-width:640px){.trailer.banner{margin-top:12px}.trailer.banner .trailer__sticky{border-radius:18px;height:clamp(300px,50vh,420px)}}
.trailer.banner .trailer__orbit{display:none}
.trailer.banner .trailer__hero{padding-bottom:clamp(22px,4vh,40px)}
.trailer.banner .trailer__art{top:clamp(64px,10vh,96px);width:min(24vw,30vh,320px)}
.trailer.banner.side-art .trailer__art{--a:min(27vw,39vh,400px);width:var(--a);top:calc(50% - var(--a) / 2);right:clamp(28px,6vw,110px);filter:drop-shadow(0 0 46px rgba(var(--tr-night-rgb,8,18,24),.9)) drop-shadow(0 0 70px rgba(var(--tr-glow),.35))}
.trailer.banner.side-art .trailer__art{z-index:1}.trailer.banner.side-art .trailer__hero{z-index:2}
.trailer.banner.side-art .trailer__art svg{animation:tr-float 7s ease-in-out infinite}
@keyframes tr-float{0%,100%{transform:translateY(6px) rotate(-2.5deg)}50%{transform:translateY(-10px) rotate(2.5deg)}}
@media (max-width:640px){.trailer.banner.side-art .trailer__eyebrow{letter-spacing:.08em;white-space:nowrap}.trailer.banner.side-art .trailer__art{--a:min(50vw,21vh,200px);top:16px;right:calc(50% - var(--a) / 2)}}
@media (prefers-reduced-motion:reduce){.trailer.banner.side-art .trailer__art svg{animation:none}}
.trailer__fx{position:absolute;inset:0;width:100%;height:100%;display:block}
.trailer__video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:var(--tr-pos,50% 50%);display:block}
@media (max-width:640px){.trailer__video{object-position:var(--tr-pos-m,50% 50%)}}
.trailer.has-video .trailer__art,.trailer.has-video .trailer__fx{display:none}
.trailer__art{position:absolute;right:calc(var(--tr-pad) + 2%);top:clamp(72px,11vh,120px);width:min(30vw,44vh,440px);aspect-ratio:1;filter:drop-shadow(0 0 60px rgba(var(--tr-glow),.55));
 transform-origin:50% 50%;will-change:transform}
.trailer__art svg{width:100%;height:100%}
.trailer__fade{position:absolute;inset:0;pointer-events:none;background:linear-gradient(to bottom,transparent 62%,rgba(12,12,14,.55) 84%,#0c0c0e 100%)}
.trailer__hero{position:absolute;inset:0;padding:0 var(--tr-pad) clamp(28px,6vh,64px);display:flex;flex-direction:column;justify-content:flex-end;gap:10px}
.trailer__eyebrow{margin:0;font-family:var(--f-ui);font-weight:800;font-size:.8rem;letter-spacing:.16em;text-transform:uppercase;color:var(--tr-candle)}
.trailer__title{margin:0;font-family:var(--tr-font);font-weight:var(--tr-w);line-height:.9;letter-spacing:-.01em;white-space:nowrap;
 display:inline-flex;align-self:flex-start;width:max-content;font-size:14vw;color:var(--tr-ember);text-shadow:0 0 50px rgba(var(--tr-glow),.45)}
.trailer__title .ch{display:inline-block;transform-origin:50% 100%;white-space:pre}
.trailer__cta{display:flex;flex-wrap:wrap;gap:12px 22px;align-items:center;margin-top:6px;font-family:var(--f-ui)}
.trailer__play{display:inline-flex;align-items:center;gap:8px;background:var(--tr-candle);color:#0c0c0e;text-decoration:none;font-weight:800;font-size:.9rem;
 letter-spacing:.06em;text-transform:uppercase;border-radius:12px;padding:14px 20px}
.trailer__play:hover{filter:brightness(1.08);color:#0c0c0e}
.trailer__all{display:inline-flex;align-items:center;gap:6px;color:var(--tr-bone);font-weight:700;font-size:.9rem;text-decoration:none;opacity:.85}
.trailer__all:hover{opacity:1;color:var(--tr-ember)}
.trailer__orbit{position:absolute;inset:0;opacity:0;pointer-events:none;font-family:var(--f-ui)}
.trailer__item{position:absolute;margin:0;max-width:34ch;font-size:clamp(.95rem,1.4vw,1.15rem);line-height:1.45;font-weight:600;color:var(--tr-bone)}
.trailer__item span{display:block;margin-bottom:6px;font-size:.72rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase;color:var(--tr-ash)}
.trailer__item--tl{top:clamp(88px,12vh,120px);left:var(--tr-pad)}
.trailer__item--tr{top:clamp(88px,12vh,120px);right:var(--tr-pad);text-align:right}
.trailer__item--bl{bottom:clamp(120px,22vh,220px);left:var(--tr-pad);list-style:none;padding:0;display:flex;flex-direction:column;gap:6px;
 font-family:var(--tr-font);font-weight:var(--tr-w);font-size:clamp(1.4rem,3.2vw,2.6rem);line-height:1.1;color:var(--tr-ember);max-width:none}
.trailer__item--br{bottom:clamp(120px,22vh,220px);right:var(--tr-pad);text-align:right}
@media (max-width:760px){
 .trailer{height:170vh}
 .trailer__art{right:-4%;top:84px;width:min(60vw,40vh)}
 .trailer__item--bl{left:var(--tr-pad)}
 .trailer__item--br{display:none}
 .trailer__item--bl{bottom:auto;top:clamp(110px,20vh,180px)}
}
@media (prefers-reduced-motion:reduce){.trailer{height:auto}.trailer__sticky{position:relative}.trailer__orbit{opacity:1}}
"""

JS = """<script>
(function(){
  var st = document.querySelector('.trailer'); if (!st) return;
  var banner = st.classList.contains('banner');
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var clamp = function(v,a,b){ return Math.min(b===undefined?1:b, Math.max(a===undefined?0:a, v)); };
  var range = function(v,a,b){ return clamp((v-a)/(b-a)); };
  var smooth = function(p){ return p*p*(3-2*p); };
  var hero = st.querySelector('.trailer__hero'), title = st.querySelector('.trailer__title');
  var orbit = st.querySelector('.trailer__orbit'), items = [].slice.call(orbit.querySelectorAll('.trailer__item'));
  var art = st.querySelector('.trailer__art'), eyebrow = st.querySelector('.trailer__eyebrow'), cta = st.querySelector('.trailer__cta');
  // the game's own day (National Trivia Day...): shown only around the date
  var dd = (eyebrow.getAttribute('data-day') || '').split('|');
  if (dd.length === 3){ var now = new Date(), md = ('0' + (now.getMonth()+1)).slice(-2) + '-' + ('0' + now.getDate()).slice(-2);
    if (dd[0] <= dd[1] ? (md >= dd[0] && md <= dd[1]) : (md >= dd[0] || md <= dd[1])) eyebrow.textContent = dd[2]; }
  // title letters
  var chars = [], text = title.getAttribute('data-text'); title.textContent = '';
  for (var i = 0; i < text.length; i++){ var s = document.createElement('span'); s.className = 'ch'; s.textContent = text[i]; title.appendChild(s); chars.push(s); }
  title.setAttribute('aria-label', text);
  function fit(){
    var cs = getComputedStyle(hero), avail = hero.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
    if (banner && innerWidth > 640) avail = Math.min(avail, hero.clientWidth * (parseFloat(st.getAttribute('data-fit')) || 1));
    if (avail <= 0) return; title.style.fontSize = '100px';
    var cap = banner ? st.querySelector('.trailer__sticky').clientHeight * 0.36 : innerHeight * 0.27;
    var w = title.getBoundingClientRect().width; if (w > 0) title.style.fontSize = Math.min(100 * avail / w, cap) + 'px';
  }
  var progress = 0;
  function read(){ if (banner){ progress = clamp(-st.getBoundingClientRect().top / st.offsetHeight) * 0.55; return; }
    var travel = st.offsetHeight - innerHeight; progress = travel > 0 ? clamp(-st.getBoundingClientRect().top / travel) : 0; }
  function render(){
    if (reduce) return;
    var n = chars.length, STAG = 0.32 / Math.max(n, 1), SPAN = 0.16;
    for (var i = 0; i < n; i++){ var k = smooth(range(progress, 0.04 + i*STAG, 0.04 + i*STAG + SPAN));
      chars[i].style.transform = 'translateY(' + (k*130) + 'px) scaleY(' + (1 - k*0.22) + ')'; chars[i].style.opacity = String(1 - k); }
    var f = String(1 - range(progress, 0.05, 0.22)); eyebrow.style.opacity = f; cta.style.opacity = f; cta.style.pointerEvents = +f < .2 ? 'none' : '';
    art.style.transform = 'translateY(' + (-progress*6) + 'vh) scale(' + (1 + progress*0.18) + ')';
    var start = 0.36, out = range(progress, 0.9, 1);
    orbit.style.opacity = String(range(progress, start, start + 0.14) * (1 - out));
    items.forEach(function(it, j){ var k = smooth(range(progress, start + j*0.05, start + 0.22 + j*0.05));
      it.style.transform = 'translateY(' + ((1-k)*24) + 'px)'; it.style.opacity = String(k); });
  }
  // video: scrubbed by the scroll on computers, a quiet loop on phones and touch screens (seeking there is unreliable)
  var video = st.querySelector('.trailer__video');
  var touch = matchMedia('(max-width: 860px), (hover: none)').matches, scrub = !!video && !touch && !reduce && !banner;
  var target = 0, smoothT = 0, seeking = false;
  if (video){
    video.addEventListener('seeked', function(){ seeking = false; });
    video.addEventListener('error', function(){ seeking = false; });
    if (reduce){ video.preload = 'none'; video.removeAttribute('data-src'); }
    else if (scrub){ video.src = video.getAttribute('data-src'); }
    else { video.src = video.getAttribute(touch ? 'data-src-m' : 'data-src-loop'); video.loop = true; video.autoplay = true; video.play().catch(function(){}); }
  }
  var dur = function(){ return video && isFinite(video.duration) && video.duration > 0 ? video.duration : 0; };
  function scrubTick(){
    var d = dur(); if (!scrub || !d || video.readyState < 2) return;
    target = progress * (d - 0.05); smoothT += (target - smoothT) * 0.18;
    if (!seeking && Math.abs(video.currentTime - smoothT) > 1/36){ seeking = true; video.currentTime = smoothT; }
  }
  // weather
  var cv = st.querySelector('.trailer__fx'), ctx = cv.getContext('2d'), fx = JSON.parse(cv.getAttribute('data-fx')), parts = [], W = 0, H = 0, dpr = 1;
  function rnd(a,b){ return a + Math.random()*(b-a); }
  function spawn(p, anywhere){ p.x = rnd(0, W); p.y = anywhere ? rnd(0, H) : (fx.dir > 0 ? -10 : H + 10); p.r = rnd(fx.size[0], fx.size[1]);
    p.v = rnd(fx.speed[0], fx.speed[1]); p.ph = rnd(0, 6.28); p.c = fx.colors[(Math.random()*fx.colors.length)|0]; p.a = rnd(.35, .95); p.rot = rnd(0, 6.28); return p; }
  function size(){ dpr = Math.min(devicePixelRatio || 1, 2); W = cv.clientWidth; H = cv.clientHeight; cv.width = W*dpr; cv.height = H*dpr;
    ctx.setTransform(dpr,0,0,dpr,0,0); var want = Math.round(W*H/10000*fx.density); while (parts.length < want) parts.push(spawn({}, true)); parts.length = want; }
  // game-show wall of light bulbs behind the art: slow waves of light, fading out towards the title
  var glow = (fx.bulbs || []).map(function(c){ var g = document.createElement('canvas'); g.width = g.height = 64; var x = g.getContext('2d'), r = x.createRadialGradient(32,32,0,32,32,32);
    r.addColorStop(0,'rgba(255,255,255,1)'); r.addColorStop(.12,'rgba(' + c + ',1)'); r.addColorStop(.3,'rgba(' + c + ',.38)'); r.addColorStop(1,'rgba(' + c + ',0)');
    x.fillStyle = r; x.fillRect(0,0,64,64); return g; });
  function bulbs(t){
    var step = W > 700 ? 34 : 26, s = t/1000, cols = Math.ceil(W/step), rows = Math.ceil(H/step), wide = innerWidth > 640;
    for (var i = 0; i <= cols; i++) for (var j = 0; j <= rows; j++){
      var x = W - (i + .5)*step, y = (j + .5)*step;
      var f = wide ? smooth(range(x/W, .46, .86)) : smooth(1 - range(y/H, .30, .62)); if (f <= 0) continue;
      var w = Math.sin(i*.55 + s*.9) + Math.sin(j*.7 - s*.7 + i*.18) + Math.sin((i + j)*.33 + s*.45);
      var k = clamp((w + 1.1)/3.4); k = .1 + .9*Math.pow(k, 1.5); var z = step*(.62 + 1.25*k);
      ctx.globalAlpha = f*(.24 + .76*k); ctx.drawImage(glow[(i*7 + j*11) % 9 === 0 && glow[1] ? 1 : 0], x - z/2, y - z/2, z, z); }
    ctx.globalAlpha = 1;
  }
  var visible = true, last = 0;
  function draw(t){
    var dt = Math.min(.05, (t - last)/1000 || 0); last = t; ctx.clearRect(0,0,W,H); if (glow.length) bulbs(t);
    if (fx.beam){ var gr = ctx.createLinearGradient(W*.85, 0, W*.35, H); gr.addColorStop(0,'rgba(255,228,163,.16)'); gr.addColorStop(1,'rgba(255,228,163,0)');
      ctx.fillStyle = gr; ctx.beginPath(); ctx.moveTo(W*.9, 0); ctx.lineTo(W*.2, H); ctx.lineTo(W*.6, H); ctx.lineTo(W*.98, 0); ctx.fill(); }
    for (var i = 0; i < parts.length; i++){ var p = parts[i];
      p.y += fx.dir * p.v * dt; p.ph += dt; var x = p.x + Math.sin(p.ph*0.8) * fx.sway * 0.3;
      if (p.y > H + 12 || p.y < -12) spawn(p, false);
      ctx.globalAlpha = p.a; ctx.fillStyle = p.c;
      if (fx.confetti){ p.rot += dt*2; ctx.save(); ctx.translate(x, p.y); ctx.rotate(p.rot); ctx.fillRect(-p.r, -p.r*.45, p.r*2, p.r*.9); ctx.restore(); }
      else { ctx.beginPath(); ctx.arc(x, p.y, p.r, 0, 6.283); ctx.fill(); } }
    ctx.globalAlpha = 1;
  }
  function frame(t){ render(); scrubTick(); if (visible && !reduce && !video) draw(t); requestAnimationFrame(frame); }
  new IntersectionObserver(function(es){ visible = es[0].isIntersecting; }).observe(st);
  addEventListener('scroll', read, { passive: true });
  addEventListener('resize', function(){ fit(); size(); read(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
  fit(); size(); read();
  if (reduce) draw(0);   // one still frame of the weather
  requestAnimationFrame(frame);
})();
</script>"""
