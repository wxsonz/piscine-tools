"""The page chrome the reports share: CSS, JS, theme button. See CONTRACT.md."""

import os

from .cview_fragments import cview_esc

BASE_CSS = r"""
/* tokens, fonts, canvas, buttons, pills, panels: look/skin.css (inlined by cview_page()) */
code,.src,.grid,.mono{font-family:var(--mono);font-variant-ligatures:none}
.wrap{max-width:1360px;margin:0 auto;padding:0 28px 96px}
header.top{display:flex;flex-wrap:wrap;gap:12px 20px;align-items:flex-end;padding:34px 0 18px;border-bottom:1px solid var(--line)}
header.top h1{overflow-wrap:anywhere}
.dim{color:var(--dim)}
nav.toc{display:flex;flex-wrap:wrap;gap:6px;margin:16px 0 4px;position:sticky;top:10px;z-index:5;padding:7px;border-radius:999px;
  background:var(--glass);border:1px solid var(--line);box-shadow:inset 0 1px 0 var(--rim),var(--shadow);backdrop-filter:blur(18px) saturate(140%);-webkit-backdrop-filter:blur(18px) saturate(140%)}
nav.toc a{padding:4px 13px;border-radius:999px;text-decoration:none;font-size:13px;white-space:nowrap}
nav.toc a:hover{background:var(--chip)}
section{margin-top:38px;scroll-margin-top:70px}
.panel{padding:16px 18px}
table.checks{width:100%;border-collapse:collapse}
table.checks td{padding:9px 10px;border-top:1px solid var(--line);vertical-align:top}
table.checks tr:first-child td{border-top:0}
.st{font:600 12px var(--mono);letter-spacing:.06em;white-space:nowrap}
.st.ok{color:var(--ok)}.st.bad{color:var(--bad)}.st.warn{color:var(--warn)}.st.na{color:var(--dim)}
pre.log{background:var(--code);border-radius:8px;padding:8px 10px;margin:6px 0 0;overflow:auto;font-size:12px;max-height:260px;white-space:pre-wrap}
.graphwrap{overflow:auto;padding:8px}
svg.graph{display:block;color:var(--ink)}
svg.graph .nname{font:600 14px var(--mono);fill:var(--ink)}
svg.graph .nsub{font:11px var(--sans);fill:var(--dim)}
svg.graph .ntag{font:700 9px var(--sans);letter-spacing:.08em;fill:var(--dim)}
svg.graph .ntag.bad{fill:var(--bad)}
svg.graph .ecount{font:600 11px var(--sans);fill:var(--dim)}
svg.graph .node{cursor:pointer}
svg.graph .edge path{opacity:.75}
svg.graph.focus .edge{opacity:.12}svg.graph.focus .node{opacity:.3}
svg.graph.focus .edge.on{opacity:1}svg.graph.focus .node.on{opacity:1}
.legend{display:flex;flex-wrap:wrap;gap:12px;margin:8px 2px;font-size:12px;color:var(--dim)}
.legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;vertical-align:-1px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(380px,1fr));gap:12px;margin-top:12px}
@media (max-width:520px){.cards{grid-template-columns:1fr}}
.card{background:var(--glass);border:1px solid var(--line);border-left:3px solid var(--fc);border-radius:14px;padding:12px 14px;min-width:0;box-shadow:inset 0 1px 0 var(--rim)}
.card:target{outline:2px solid var(--fc)}
.cardh{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px}
.fname{font:700 15px var(--mono);text-decoration:none}
.sig{font:12px var(--mono);color:var(--dim);overflow-wrap:anywhere}
.badge{font-size:11px;padding:1px 7px;border-radius:999px;background:var(--chip);color:var(--dim);font-weight:600}
.badge.bad{color:var(--bad);background:color-mix(in srgb,var(--bad) 14%,transparent)}
.badge.entry{color:var(--accent);background:color-mix(in srgb,var(--accent) 14%,transparent)}
.meta{display:flex;flex-wrap:wrap;align-items:center;gap:10px;font-size:12px;margin:4px 0 6px}
.bar{display:inline-block;width:80px;height:6px;border-radius:3px;background:var(--chip);overflow:hidden}
.bar i{display:block;height:100%;background:var(--ok)}.bar.over i{background:var(--bad)}
.chips{display:flex;flex-wrap:wrap;gap:4px;align-items:center;margin:3px 0}
.chips .lbl{font-size:11px;color:var(--dim);margin-right:2px;text-transform:uppercase;letter-spacing:.05em}
.authors{display:flex;flex-wrap:wrap;gap:4px;margin:2px 0}
.author{font-size:11px;border:1px solid var(--line);border-radius:999px;padding:0 7px}
.outline{margin-top:6px;font-size:12.5px}
.ol{margin:2px 0}.ol code{font-size:12.5px;overflow-wrap:anywhere}
.olh{display:flex;gap:6px;align-items:baseline}
.olk{margin-left:9px;padding-left:10px;border-left:2px solid var(--line)}
.ol.loop>.olk{border-left-color:#4c8df6}.ol.branch>.olk{border-left-color:#e39b2d}
.ol .kw{font-weight:700;font-size:12px;white-space:nowrap}
.ol.loop>.olh .kw{color:#4c8df6}.ol.branch>.olh .kw{color:#e39b2d}
.ol.ret .kw{color:#c45fd0}.ol.callst .kw{color:#3fb67e}.ol.st code{color:var(--dim)}
.ln{margin-left:auto;font-size:10.5px;color:var(--dim);text-decoration:none;padding-left:8px;white-space:nowrap}
a.call{color:#3fb67e;font-weight:600;text-decoration:none}
.ext{color:var(--ink)}
.lit{color:#d4683a}
.src{background:var(--glass);border:1px solid var(--line);border-radius:14px;font-size:12.5px;overflow:auto;tab-size:4;padding:6px 0}
.sl{display:flex;white-space:pre}.sl:target,.sl.hl{background:color-mix(in srgb,var(--accent) 16%,transparent)}
.sl.badl{background:color-mix(in srgb,var(--bad) 14%,transparent)}
.sl .no{display:inline-block;min-width:3.2em;text-align:right;padding-right:12px;color:var(--dim);user-select:none}
.src .kw{color:#4c8df6}.src .cm{color:var(--dim)}.src .pp{color:#9a7ff0}
details>summary{cursor:pointer;font-weight:600;padding:4px 0}
.themebtn{margin-left:auto}
"""

BASE_JS = r"""
(function(){
  var root=document.documentElement;
  try{var t=localStorage.getItem('rush-theme');if(t)root.setAttribute('data-theme',t);}catch(e){}
  var b=document.querySelector('.themebtn');
  if(b)b.onclick=function(){var dark=root.getAttribute('data-theme')==='dark'||
    (!root.getAttribute('data-theme')&&matchMedia('(prefers-color-scheme: dark)').matches);
    var t=dark?'light':'dark';root.setAttribute('data-theme',t);try{localStorage.setItem('rush-theme',t);}catch(e){}};
  document.querySelectorAll('svg.graph').forEach(function(svg){
    svg.querySelectorAll('.node').forEach(function(n){
      var id=n.getAttribute('data-id');
      n.addEventListener('mouseenter',function(){svg.classList.add('focus');n.classList.add('on');
        svg.querySelectorAll('.edge').forEach(function(e){
          if(e.getAttribute('data-from')===id||e.getAttribute('data-to')===id){e.classList.add('on');
            var o=e.getAttribute('data-from')===id?e.getAttribute('data-to'):e.getAttribute('data-from');
            var on=svg.querySelector('.node[data-id="'+CSS.escape(o)+'"]');if(on)on.classList.add('on');}});});
      n.addEventListener('mouseleave',function(){svg.classList.remove('focus');
        svg.querySelectorAll('.on').forEach(function(e){e.classList.remove('on');});});
      n.addEventListener('click',function(){var a=n.getAttribute('data-anchor');
        if(a){var el=document.getElementById(a);if(el){location.hash=a;el.scrollIntoView({behavior:'smooth',block:'center'});}}});
    });
  });
  document.querySelectorAll('[data-tabs]').forEach(function(box){
    var btns=box.querySelectorAll('[data-tab]');
    btns.forEach(function(b){b.onclick=function(){
      btns.forEach(function(x){x.classList.toggle('on',x===b);});
      box.querySelectorAll('[data-pane]').forEach(function(p){p.hidden=p.getAttribute('data-pane')!==b.getAttribute('data-tab');});
    };});
  });
})();
"""


SKIN_CSS_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "look", "skin.css")


def skin_css():
    try:
        with open(SKIN_CSS_PATH, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def cview_page(title, body, extra_css=""):
    return ("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            f"<title>{cview_esc(title)}</title><style>{skin_css()}{BASE_CSS}{extra_css}</style></head>"
            f"<body><div class=\"wrap\">{body}</div><script>{BASE_JS}</script></body></html>")
