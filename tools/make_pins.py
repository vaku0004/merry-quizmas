"""Pinterest pins for a game (her request, Nov 17: promote the free printable PDF and the game on Pinterest).

python tools/make_pins.py christmas pins/christmas        (needs build/<slug>-q.json and build/site-win/assets/<slug>/printable.webp,
python tools/make_pins.py newyear pins/newyear             i.e. run tools/build_site.py build/site-win first)

Five vertical pins, 1000x1500 PNG (Pinterest's 2:3), in the game's colours and title font, rendered by tools/render_pins.js
(Playwright). Each pin gets a title, description, alt text and link in pins.json next to the images: that file is what
goes into Pinterest. Links carry utm_source=pinterest so GA shows the visits per pin. The words of each game's pins are in
TEXT below; add a game by adding its entry (and putting the game in make_pdf.PRINTABLE for the PDF pin).
"""
import html, json, os, pathlib, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import games as G
from make_pdf import _font_faces, ink
from site_common import URL

e = lambda s: html.escape(str(s), quote=True)
S = os.path.abspath(".")
uri = lambda p: pathlib.Path(p).resolve().as_uri()

STEPS = lambda final: [("What you need", "a laptop, a TV or projector and speakers"), ("Teams", "2 to 4 teams of 3 to 5 people, mixed departments"),
                       ("One hour", f"two rounds, two surprises and {final}"), ("Make it yours", "swap in questions about your office"),
                       ("Prizes", "small, funny and under $25")]

TEXT = {
    "christmas": dict(
        word="Christmas", sub="with answers, for office parties, team events and family quiz nights",
        pdf_desc=("Free printable Christmas trivia: {n} questions in 10 categories, a final with wagers, a tiebreaker and an answer key "
                  "with fun facts. Great for office holiday parties, team events, classrooms and family quiz nights. "
                  "Print it, read it aloud, or play it as a game on the big screen."),
        teaser=["Under which plant", "In Home Alone", "How many sides"], teaser_pill="Christmas trivia",
        teaser_title="Can You Answer These Christmas Trivia Questions?",
        teaser_desc=("Test your holiday knowledge: mistletoe, Home Alone and snowflakes. Get the answers plus 47 more Christmas trivia "
                     "questions in a free printable PDF, perfect for office parties, Zoom calls and family game night."),
        teaser_alt="Three Christmas trivia questions on a dark green card: mistletoe, Home Alone and snowflakes",
        game_h1="Office Christmas Party Game", game_final="a Christmas Eve final",
        game_title="Office Christmas Party Game: Free Trivia on the Big Screen",
        game_desc=("{name} is a free Christmas trivia game for work: 2 to 4 teams, a game-show board, a narrator, "
                   "surprises like Naughty or Nice and Krampus's Bargain, and a Christmas Eve final with secret wagers. "
                   "One laptop and a TV, no sign-up. Works for hybrid teams on Zoom or Teams too."),
        cats_h1="Christmas Trivia Questions &amp; Answers", cats_title="Christmas Trivia Questions and Answers in 10 Categories",
        cats_desc=("Christmas trivia for adults and kids alike: Deck the Halls, Christmas movies, Santa's workshop, holiday hits, "
                   "Christmas around the world, winter folklore and Canadian traditions. 50 questions with answers as a free printable PDF."),
        cats_alt="List of ten Christmas trivia categories next to a decorated Christmas tree",
        host_h1="How to Host a Christmas Game Night at Work", host_final="a Christmas Eve final",
        host_title="How to Host a Christmas Game Night at Work (Step-by-Step)",
        host_desc=("Planning the office holiday party? A simple guide to hosting a Christmas trivia game night: equipment, teams, "
                   "a one-hour timeline, office questions and prize ideas under $25. The game itself is free to play on a big screen."),
        host_alt="Five steps for hosting a Christmas game night at work: equipment, teams, one hour, office questions, prizes",
        boards=("Christmas Trivia Questions", "Christmas Party Games for Work"), light_title="#1f5a43"),
    "newyear": dict(
        word="New Year’s Eve", sub="with answers, for end-of-year office parties, team events and New Year’s Eve at home",
        pdf_desc=("Free printable New Year’s Eve trivia: {n} questions in 10 categories, a Midnight Countdown final with wagers, a tiebreaker "
                  "and an answer key with fun facts. Great for end-of-year office parties, team events, classrooms and New Year’s Eve with family "
                  "and friends. Print it, read it aloud, or play it as a game on the big screen."),
        teaser=["In Spain, how many grapes", "In New York's Times Square", "Which song, written down"], teaser_pill="New Year’s trivia",
        teaser_title="Can You Answer These New Year’s Eve Trivia Questions?",
        teaser_desc=("Test your New Year’s knowledge: midnight grapes in Spain, the Times Square ball and Auld Lang Syne. Get the answers "
                     "plus 47 more New Year’s trivia questions in a free printable PDF, perfect for office parties, Zoom calls and New Year’s Eve at home."),
        teaser_alt="Three New Year’s Eve trivia questions on a midnight blue card: grapes in Spain, the Times Square ball and Auld Lang Syne",
        game_h1="Office New Year’s Party Game", game_final="a Midnight Countdown final",
        game_title="Office New Year’s Party Game: Free Trivia on the Big Screen",
        game_desc=("{name} is a free New Year’s Eve trivia game for work: 2 to 4 teams, a game-show board, a narrator, "
                   "surprises like the Party Popper and the Fortune Cookie, and a Midnight Countdown final with secret wagers. "
                   "One laptop and a TV, no sign-up. Works for hybrid teams on Zoom or Teams too."),
        cats_h1="New Year’s Trivia Questions &amp; Answers", cats_title="New Year’s Eve Trivia Questions and Answers in 10 Categories",
        cats_desc=("New Year’s trivia for adults and families: traditions around the world, midnight across the time zones, party food, "
                   "resolutions, Lunar New Year, fireworks, songs for midnight and New Year on screen. 50 questions with answers as a free printable PDF."),
        cats_alt="List of ten New Year’s Eve trivia categories next to a clock striking midnight",
        host_h1="How to Host a New Year’s Trivia Party at Work", host_final="a Midnight Countdown final",
        host_title="How to Host a New Year’s Trivia Party at Work (Step-by-Step)",
        host_desc=("Planning the end-of-year office party? A simple guide to hosting a New Year’s trivia game: equipment, teams, "
                   "a one-hour timeline, office questions and prize ideas under $25. The game itself is free to play on a big screen."),
        host_alt="Five steps for hosting a New Year’s trivia party at work: equipment, teams, one hour, office questions, prizes",
        boards=("New Year’s Eve Trivia Questions", "New Year’s Party Games for Work"), cats_fs=38, cats_art=230),
    "trivia": dict(
        word="General Knowledge", pdf_h1=100, sub="with answers, for team building, office parties and trivia nights",
        pdf_desc=("Free printable general knowledge trivia: {n} questions in 10 categories (geography, science, food, animals, history, space and more), "
                  "an All In final with wagers, a tiebreaker and an answer key with fun facts. Perfect for National Trivia Day (January 4), team building, "
                  "office parties, classrooms and family game night. Print it, read it aloud, or play it as a game on the big screen."),
        teaser=["What is the largest ocean", "How many hearts does an octopus", "Which planet is known as the Red Planet"], teaser_pill="Trivia time",
        teaser_sub="Three questions from our team quiz. Answers are in the free printable.",
        teaser_title="Can You Answer These General Knowledge Trivia Questions?",
        teaser_desc=("Test your general knowledge: the biggest ocean, an octopus's hearts and the Red Planet. Get the answers plus 47 more trivia "
                     "questions in a free printable PDF, perfect for team building, Zoom calls and trivia night."),
        teaser_alt="Three general knowledge trivia questions on a dark teal card: the largest ocean, an octopus's hearts and the Red Planet",
        game_h1="Team Trivia Game for Work", game_final="an All In final",
        game_title="Team Trivia Game for Work: Free Trivia on the Big Screen",
        game_desc=("{name} is a free general knowledge trivia game for work: 2 to 4 teams, a game-show board, a narrator, "
                   "surprises like the Wild Card and the Mystery Box, and an All In final with secret wagers. One laptop and a TV, no sign-up. "
                   "Great for National Trivia Day, team building and hybrid teams on Zoom or Teams."),
        cats_h1="Trivia Questions &amp; Answers", cats_title="General Knowledge Trivia Questions and Answers in 10 Categories",
        cats_desc=("General knowledge trivia for adults and teams: planet Earth, science, food and drink, animals, wordplay, history, space, "
                   "numbers, sports and art and music. 50 questions with answers as a free printable PDF."),
        cats_alt="List of ten general knowledge trivia categories next to a pink cartoon brain",
        host_h1="How to Host a Trivia Night at Work", host_final="an All In final",
        host_title="How to Host a Trivia Night at Work (Step-by-Step)",
        host_desc=("Planning a team-building event or celebrating National Trivia Day? A simple guide to hosting an office trivia game: equipment, teams, "
                   "a one-hour timeline, office questions and prize ideas under $25. The game itself is free to play on a big screen."),
        host_alt="Five steps for hosting a trivia night at work: equipment, teams, one hour, office questions, prizes",
        boards=("General Knowledge Trivia Questions", "Team Building Games for Work")),
}


def _contrast(a, b):
    def lum(h):
        r, g, b_ = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
        f = lambda v: v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
        return .2126 * f(r) + .7152 * f(g) + .0722 * f(b_)
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + .05) / (y + .05)


def css(g, light=False):
    th, fam, w = g["theme"], g["display"][0], g["display"][1]
    from build_home import FONT_SCALE
    sc = FONT_SCALE.get(fam, 1)                          # wide title fonts (Bungee) get smaller sizes
    t = TEXT[g["slug"]]
    dark_title = t.get("light_title") or ink(th["line"], "#f6f1e6")
    bg, fg, title, sub = (("#f6f1e6", "#1d2a24", dark_title, "#4a5a52") if light else (th["night"], th["bone"], th["ember"], th["ash"]))
    glow = "rgba(230,179,76,.16)" if not light else "rgba(201,72,79,.10)"
    pill_bg, pill_fg = (th["witch"], "#fff") if _contrast(th["witch"], "#ffffff") >= 3 else (th["candle"], "#14100a")
    return f"""{_font_faces()}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1000px;height:1500px;overflow:hidden}}
body{{font-family:'Alegreya Sans',sans-serif;color:{fg};
  background:radial-gradient(circle at 85% 8%,{glow},transparent 45%),radial-gradient(circle at 10% 95%,{glow},transparent 40%),{bg};
  display:flex;flex-direction:column;padding:70px 70px 0;position:relative}}
body:before{{content:"";position:absolute;inset:26px;border:2px solid {th['line'] if not light else '#d8cfba'};border-radius:30px;pointer-events:none}}
.snow{{position:absolute;inset:0;pointer-events:none;opacity:{.0 if light else .55};
  background-image:radial-gradient(circle,#fff 1.3px,transparent 2px),radial-gradient(circle,#fff 1px,transparent 1.6px);
  background-size:120px 130px,77px 83px;background-position:13px 21px,51px 7px}}
.pill{{align-self:flex-start;font-weight:800;font-size:27px;letter-spacing:.14em;text-transform:uppercase;padding:12px 24px;border-radius:999px;
  background:{pill_bg};color:{pill_fg};position:relative}}
h1{{font-family:'{fam}',serif;font-weight:{w};color:{title};font-size:calc(var(--h1,132px) * {sc});line-height:.98;margin:26px 0 18px;position:relative}}
.sub{{font-family:'Alegreya',serif;font-size:40px;line-height:1.25;color:{sub};position:relative}}
.grow{{flex:1;display:flex;align-items:center;justify-content:center;position:relative;min-height:0}}
.cta{{position:relative;margin:0 -70px;padding:34px 70px 58px;display:flex;align-items:center;justify-content:space-between;gap:20px}}
.btn{{background:{th['candle']};color:#14100a;font-weight:800;font-size:38px;padding:22px 34px;border-radius:18px}}
.url{{font-weight:800;font-size:34px;color:{th['candle'] if not light else ink(th['witch'], '#f6f1e6')}}}
.brand{{font-size:24px;letter-spacing:.12em;text-transform:uppercase;font-weight:800;color:{sub};margin-bottom:6px}}
"""


def page(g, body, light=False):
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{css(g, light)}{body[1]}</style></head><body><div class="snow"></div>{body[0]}</body></html>'


def footer(btn, url):
    return (f'<div class="cta"><div><div class="brand">Victoria’s Game Nights</div><div class="url">{e(url)}</div></div>'
            f'<div class="btn">{e(btn)}</div></div>')


def pins(g, Q):
    slug, art, t, th = g["slug"], G.art(g, g["icon"]), TEXT[g["slug"]], g["theme"]
    site = URL.replace("https://", "").rstrip("/")
    cats = [c for r in Q["rounds"] for c in r["categories"]]
    n_q = sum(len(c["qs"]) for c in cats)
    prev = uri(f"{S}/build/site-win/assets/{slug}/printable.webp")
    board = uri(f"{S}/games/{slug}/shots/board.webp")
    find = lambda start: next(q for c in cats for q in c["qs"] if q["q"].startswith(start))
    teaser = [find(s) for s in t["teaser"]]
    link = lambda path, pin: f"{URL}{path}?utm_source=pinterest&utm_medium=social&utm_campaign={slug}-{pin}"
    b_trivia, b_party = t["boards"]
    word = t["word"]
    out = []

    # 1. the free printable PDF
    out.append(dict(
        file="01-free-printable.png",
        html=page(g, (f"""<div class="pill">Free printable PDF</div>
<h1 style="--h1:{t.get('pdf_h1', 132)}px">{n_q} {e(word)} Trivia Questions</h1>
<p class="sub">{e(t['sub'])}</p>
<div class="grow"><img src="{prev}" style="width:1010px;margin:0 -60px"></div>
<p class="sub" style="text-align:center;font-family:'Alegreya Sans';font-weight:700;color:inherit;font-size:34px">10 categories · a final with wagers · answer key</p>
{footer("Download free", f"{site}/{slug}/")}""", "")),
        title=f"{n_q} {word} Trivia Questions with Answers (Free Printable PDF)",
        description=t["pdf_desc"].format(n=n_q),
        alt=f"Two pages of a printable PDF with {n_q} {word} trivia questions and an answer key",
        link=link(f"{slug}/trivia-questions/", "printable"), board=b_trivia))

    # 2. teaser questions
    cards = "".join(f'<div class="q"><span class="n">{i + 1}</span><span>{e(q["q"])}</span></div>' for i, q in enumerate(teaser))
    out.append(dict(
        file="02-can-you-answer.png",
        html=page(g, (f"""<div class="pill">{e(t['teaser_pill'])}</div>
<h1>Can you answer these?</h1>
<p class="sub">{e(t.get("teaser_sub", "Three questions from our holiday quiz. Answers are in the free printable."))}</p>
<div class="grow" style="flex-direction:column;gap:26px;align-items:stretch">{cards}</div>
<p class="sub" style="text-align:center;margin-bottom:6px">+ {n_q - 3} more questions and an answer key</p>
{footer("Get the answers", f"{site}/{slug}/")}""",
            f""".q{{display:flex;gap:26px;align-items:flex-start;background:{th['dusk']};border:2px solid {th['line']};border-radius:24px;padding:30px 34px;
  font-family:'Alegreya',serif;font-size:42px;line-height:1.22}}
.q .n{{flex:none;width:66px;height:66px;border-radius:50%;background:{th['candle']};color:#14100a;font-family:'Alegreya Sans';font-weight:800;
  font-size:38px;display:flex;align-items:center;justify-content:center;margin-top:2px}}""")),
        title=t["teaser_title"], description=t["teaser_desc"], alt=t["teaser_alt"],
        link=link(f"{slug}/trivia-questions/", "teaser"), board=b_trivia))

    # 3. the game on the big screen
    chips = "".join(f"<li>{e(c)}</li>" for _, c in g["chips"])
    out.append(dict(
        file="03-office-party-game.png",
        html=page(g, (f"""<div class="pill">Free · no sign-up</div>
<h1 style="--h1:122px">{e(t['game_h1'])}</h1>
<p class="sub">Trivia on the big screen: teams, scores, a narrator who reads every question and {e(t['game_final'])}.</p>
<div class="grow"><img class="tv" src="{board}"></div>
<ul class="chips">{chips}</ul>
{footer("Play free", f"{site}/{slug}/")}""",
            f""".tv{{width:880px;border-radius:18px;border:10px solid #050807;box-shadow:0 30px 60px rgba(0,0,0,.55),0 0 0 2px {th['line']};transform:rotate(-2deg)}}
.chips{{list-style:none;display:flex;flex-wrap:wrap;gap:14px;justify-content:center;position:relative;margin-bottom:4px}}
.chips li{{border:2px solid {th['candle']};color:{th['ember']};border-radius:999px;padding:10px 22px;font-size:30px;font-weight:700}}""")),
        title=t["game_title"], description=t["game_desc"].format(name=g["name"]),
        alt=f"The {g['name']} game board on a TV screen with {word} trivia categories and point values",
        link=link(f"{slug}/", "game"), board=b_party))

    # 4. categories, light pin
    cat_list = "".join(f"<li>{e(c['name'])}</li>" for c in cats)
    btn_bg = t.get("light_title") or ink(th["line"], "#f6f1e6")
    out.append(dict(
        file="04-categories.png",
        html=page(g, (f"""<div class="pill">{n_q} questions · answers included</div>
<h1>{t['cats_h1']}</h1>
<div class="grow" style="gap:40px"><div class="art">{art}</div><ol class="cats">{cat_list}</ol></div>
{footer("Free printable", f"{site}/{slug}/")}""",
            f""".art svg{{width:{t.get('cats_art', 300)}px;height:{t.get('cats_art', 300)}px}}
.cats{{list-style:none;counter-reset:c;columns:1;font-size:{t.get('cats_fs', 50)}px;font-weight:700;line-height:1.45;white-space:nowrap}}
.cats li{{counter-increment:c}}
.cats li:before{{content:counter(c) ". ";color:{ink(th['witch'], '#f6f1e6', 3)};font-weight:800}}
.cta .btn{{background:{btn_bg};color:#fff}}""", ), light=True),
        title=t["cats_title"], description=t["cats_desc"], alt=t["cats_alt"],
        link=link(f"{slug}/trivia-questions/", "categories"), board=b_trivia))

    # 5. host guide
    st = "".join(f'<li><b>{e(a)}</b>{e(b)}</li>' for a, b in STEPS(t["host_final"]))
    out.append(dict(
        file="05-host-guide.png",
        html=page(g, (f"""<div class="pill">Step-by-step guide</div>
<h1 style="--h1:120px">{e(t['host_h1'])}</h1>
<div class="grow"><ol class="steps">{st}</ol></div>
{footer("Read the guide", f"{site}/{slug}/")}""",
            f""".steps{{list-style:none;counter-reset:s;display:flex;flex-direction:column;gap:22px;width:100%}}
.steps li{{counter-increment:s;display:grid;grid-template-columns:76px 1fr;column-gap:24px;font-size:36px;line-height:1.25;font-family:'Alegreya',serif}}
.steps li:before{{content:counter(s);grid-row:span 2;width:76px;height:76px;border-radius:50%;border:3px solid {th['candle']};color:{th['ember']};
  font-family:'Alegreya Sans';font-weight:800;font-size:40px;display:flex;align-items:center;justify-content:center}}
.steps b{{font-family:'Alegreya Sans';font-size:40px;color:{th['ember']}}}""")),
        title=t["host_title"], description=t["host_desc"], alt=t["host_alt"],
        link=link(f"{slug}/how-to-host-a-game-night/", "host"), board=b_party))
    return out


def make(slug, out_dir):
    g = next(x for x in G.GAMES if x["slug"] == slug)
    Q = json.load(open(f"{S}/build/{slug}-q.json", encoding="utf-8"))
    os.makedirs(out_dir, exist_ok=True)
    jobs, meta = [], []
    for p in pins(g, Q):
        src = os.path.join(out_dir, p["file"].replace(".png", ".html"))
        open(src, "w", encoding="utf-8").write(p.pop("html"))
        jobs.append({"src": os.path.abspath(src), "out": os.path.abspath(os.path.join(out_dir, p["file"]))})
        meta.append(p)
    subprocess.run(["node", f"{S}/tools/render_pins.js", json.dumps(jobs)], check=True)
    for j in jobs:
        os.remove(j["src"])
    json.dump(meta, open(os.path.join(out_dir, "pins.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    make(sys.argv[1], sys.argv[2])
