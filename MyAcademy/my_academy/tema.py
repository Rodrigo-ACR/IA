"""Tema visual: fondo crema, azul rey y bordes dorado antiguo. Tipografia del bot: ADLaM Display."""
from .config import ASSETS

LOGO_SVG = (ASSETS / "logo.svg").read_text(encoding="utf-8")

HEAD = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=ADLaM+Display&display=swap" rel="stylesheet">
<title>My Academy</title>
<script>
(function(){try{var u=new URL(window.location.href);
if(u.searchParams.get("__theme")!=="light"){u.searchParams.set("__theme","light");window.location.replace(u.toString());}
document.documentElement.classList.remove("dark");document.body&&document.body.classList.remove("dark");}catch(e){}})();
</script>
"""

CSS = """
@import url('https://fonts.googleapis.com/css2?family=ADLaM+Display&display=swap');
:root, .dark, :root.dark {
  --ma-crema: #F7F1E3; --ma-crema-2: #FBF6E9; --ma-crema-3: #EFE6CF;
  --ma-azul: #1F3F9E; --ma-azul-osc: #152C6E; --ma-azul-claro: #2D55C8;
  --ma-oro: #B08D3C; --ma-oro-claro: #E6D3A1; --ma-tinta: #1B2438;
  --body-background-fill: var(--ma-crema); --background-fill-primary: var(--ma-crema-2);
  --background-fill-secondary: var(--ma-crema); --block-background-fill: var(--ma-crema-2);
  --body-text-color: var(--ma-tinta); --block-label-text-color: var(--ma-azul);
  --block-title-text-color: var(--ma-azul); --border-color-primary: var(--ma-oro);
  --block-border-color: var(--ma-oro); --input-border-color: var(--ma-oro);
  --input-background-fill: #FFFDF6; --button-primary-background-fill: var(--ma-azul);
  --button-primary-background-fill-hover: var(--ma-azul-claro); --button-primary-text-color: #FBF6E9;
  --button-primary-border-color: var(--ma-oro); --button-secondary-background-fill: var(--ma-crema-2);
  --button-secondary-text-color: var(--ma-azul); --button-secondary-border-color: var(--ma-oro);
  --color-accent: var(--ma-oro); --link-text-color: var(--ma-azul); --radius-lg: 10px;
  --table-even-background-fill: #FBF6E9; --table-odd-background-fill: #F4EBD3; --table-row-focus: #EFE6CF;
  --table-border-color: #E6D3A1; --table-text-color: #1B2438; --body-text-color-subdued: #5b5f70;
  --block-label-background-fill: #FBF6E9; --block-label-text-color: #1F3F9E; --input-text-color: #1B2438;
  --neutral-50: #FBF6E9; --neutral-100: #F7F1E3; --neutral-200: #E6D3A1; --neutral-800: #1B2438; --neutral-950: #1B2438;
  --font: 'ADLaM Display', 'Georgia', serif; --font-mono: 'Consolas', monospace;
}
html, body, .gradio-container, .gradio-container * { font-family: 'ADLaM Display', Georgia, serif; }
.gradio-container code, .gradio-container pre, .gradio-container pre * { font-family: Consolas, monospace !important; }
body, .gradio-container { background: var(--ma-crema) !important; color: var(--ma-tinta); }
.gradio-container { max-width: 100% !important; padding: 0 !important; }
footer { display: none !important; }

/* barra lateral */
.sidebar, [class*="sidebar"] > .sidebar-parent, .sidebar-parent { background: var(--ma-crema-3) !important; }
.sidebar { border-right: 2px solid var(--ma-oro) !important; background: linear-gradient(180deg, #F2E9D0 0%, #F7F1E3 100%) !important; }
.ma-marca { display:flex; align-items:center; gap:10px; padding: 6px 2px 2px 2px; }
.ma-marca svg { width: 64px; height: 64px; flex: none; filter: drop-shadow(0 2px 3px rgba(21,44,110,.25)); }
.ma-nombre { font-size: 1.35rem; color: var(--ma-azul-osc); line-height: 1.05; margin: 0; }
.ma-lema { font-size: .72rem; color: var(--ma-oro); letter-spacing: .12em; text-transform: uppercase; }
#btn-admin { min-width: 0 !important; width: auto !important; padding: 3px 12px !important; font-size: .74rem !important;
  border: 1.5px solid var(--ma-oro) !important; background: var(--ma-azul-osc) !important; color: var(--ma-oro-claro) !important;
  border-radius: 999px !important; margin: 2px 0 6px 0; }
#btn-admin:hover { background: var(--ma-azul) !important; color: #fff !important; }
.ma-linea { height: 2px; background: linear-gradient(90deg, var(--ma-oro), transparent); margin: 6px 0 10px 0; border: 0; }
.ma-nav button { width: 100%; justify-content: flex-start; text-align: left; border: 1px solid var(--ma-oro) !important;
  background: var(--ma-crema-2) !important; color: var(--ma-azul) !important; border-radius: 8px !important; margin-bottom: 6px; }
.ma-nav button:hover { background: var(--ma-azul) !important; color: var(--ma-crema-2) !important; }
.ma-estado-drive { font-size: .78rem; color: var(--ma-tinta); background: var(--ma-crema-2); border: 1px dashed var(--ma-oro);
  border-radius: 8px; padding: 6px 8px; margin-top: 6px; }

/* botones, entradas y bloques */
button.primary, .primary { border: 1.5px solid var(--ma-oro) !important; box-shadow: 0 1px 0 rgba(176,141,60,.5); }
.block, .form, .gr-box { border-color: var(--ma-oro) !important; }
.block { border-width: 1.5px !important; }
input[type=text], input[type=number] { border: 1.5px solid var(--ma-oro) !important; background: #FFFDF6 !important; }
h1, h2, h3, h4 { color: var(--ma-azul-osc); }
.ma-titulo { font-size: 1.9rem; color: var(--ma-azul-osc); margin: 4px 0 0 0; }
.ma-sub { color: var(--ma-oro); letter-spacing: .08em; font-size: .8rem; text-transform: uppercase; margin-bottom: 4px; }
.ma-seccion { font-size: 1.15rem; color: var(--ma-azul); border-bottom: 2px solid var(--ma-oro); padding-bottom: 3px; margin: 14px 0 8px 0; }
.ma-vista { padding: 14px 22px; }

/* chat: fondo crema con trama sutil dorada (inspirado en el patron del boceto) */
#chat-zona { background-color: var(--ma-crema);
  background-image: radial-gradient(circle at 20% 20%, rgba(176,141,60,.10) 1.2px, transparent 1.4px),
                    radial-gradient(circle at 70% 60%, rgba(31,63,158,.06) 1.2px, transparent 1.4px);
  background-size: 34px 34px, 46px 46px; border: 2px solid var(--ma-oro); border-radius: 14px; padding: 6px; }



.ma-plano { border: none !important; background: transparent !important; box-shadow: none !important; padding: 0 !important; }
.ma-plano .prose, .ma-plano .html-container { padding: 0 !important; }
.gradio-container textarea { border: none !important; background: transparent !important; box-shadow: none !important; }

/* tarjetas de KPI */
.kpi-fila { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 12px; }
.kpi-sem { background: var(--ma-crema-2); border: 1.5px solid var(--ma-oro); border-radius: 10px; padding: 12px 14px; }
.kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; }
.kpi { background: var(--ma-crema-2); border: 1.5px solid var(--ma-oro); border-radius: 10px; padding: 10px 12px; }
.kpi-v { font-size: 1.55rem; color: var(--ma-azul-osc); line-height: 1.1; }
.kpi-n { font-size: .78rem; color: #5b5f70; margin-top: 3px; }
.kpi-sem .kpi-n { font-size: .85rem; color: var(--ma-azul); }
.kpi-m { font-size: .74rem; color: #5b5f70; margin: 4px 0; }
.kpi-e { font-size: .95rem; }
.vacio { padding: 14px; border: 1.5px dashed var(--ma-oro); border-radius: 10px; color: #5b5f70; background: var(--ma-crema-2); }
.ma-nota { font-size: .8rem; color: #5b5f70; }
table { border-color: var(--ma-oro) !important; }
th { background: var(--ma-azul) !important; color: #FBF6E9 !important; }

/* indicador de carga: triangulos dorados girando (idea del boceto) */
.generating, .pending { border-color: var(--ma-oro) !important; }
.progress-bar { background: var(--ma-oro) !important; }
"""
CSS += """
.message.panel-full-width, .message-content, .message-row .message { border: none !important; box-shadow: none !important; }
"""

CSS += """
.dark, .dark body { color-scheme: light !important; }
table, td, tr, .table-wrap, .cell-wrap, .cell-wrap span, [role=gridcell], .gradio-container td span { color: #1B2438 !important; }
td, .table-wrap td, [role=gridcell] { background: #FBF6E9 !important; }
tr:nth-child(even) td { background: #F4EBD3 !important; }
th, th span, [role=columnheader], [role=columnheader] span { background: #1F3F9E !important; color: #FBF6E9 !important; }
.plot-container, .plot-container > div { background: #F7F1E3 !important; }
"""


# ---------------------------------------------------------------------------------------------
# Menu radial de Google (adaptado del boceto botcino.txt): la "G" central abre las acciones de Drive
# ---------------------------------------------------------------------------------------------
_G = ('<svg viewBox="0 0 16 16" xmlns="http://www.w3.org/2000/svg" fill="none">'
      '<path fill="#4285F4" d="M14.9 8.161c0-.476-.039-.954-.121-1.422h-6.64v2.695h3.802a3.24 3.24 0 01-1.407 2.127v1.75h2.269c1.332-1.22 2.097-3.02 2.097-5.15z"/>'
      '<path fill="#34A853" d="M8.14 15c1.898 0 3.499-.62 4.665-1.69l-2.268-1.749c-.631.427-1.446.669-2.395.669-1.836 0-3.393-1.232-3.952-2.888H1.85v1.803A7.044 7.044 0 008.14 15z"/>'
      '<path fill="#FBBC04" d="M4.187 9.342a4.17 4.17 0 010-2.68V4.859H1.849a6.97 6.97 0 000 6.286l2.338-1.803z"/>'
      '<path fill="#EA4335" d="M8.14 3.77a3.837 3.837 0 012.7 1.05l2.01-1.999a6.786 6.786 0 00-4.71-1.82 7.042 7.042 0 00-6.29 3.858L4.186 6.66c.556-1.658 2.116-2.89 3.952-2.89z"/></svg>')
_DRIVE = ('<svg viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg"><path fill="#1E88E5" d="M38.59 39c-.535.93-.298 1.68-1.195 2.197S35.24 41.5 34.17 41.5H13.83c-1.07 0-1.52-.78-2.38-1.3.0 0-.33-.52-.8-1.2z" opacity="0"/>'
          '<path fill="#0066DA" d="M6 33.2l2.2 3.8c.46.8 1.1 1.4 1.9 1.8L18 25H4c0 .9.2 1.8.7 2.6z"/>'
          '<path fill="#00AC47" d="M24 12L16 25 8 38.8c.8.4 1.7.7 2.6.7h26.8c.9 0 1.8-.3 2.6-.7L24 12z" opacity="0"/>'
          '<path fill="#00AC47" d="M24 11.5L17.2 6.1c-.8.4-1.4 1-1.9 1.8L4.7 26.4c-.5.8-.7 1.7-.7 2.6h14z"/>'
          '<path fill="#EA4335" d="M38.6 38.8c.8-.4 1.4-1 1.9-1.8l.9-1.5 4.3-7.4c.5-.8.7-1.7.7-2.6H30l3 5.7z"/>'
          '<path fill="#00832D" d="M24 11.5l6.8-5.4c-.8-.4-1.7-.6-2.6-.6h-8.4c-.9 0-1.8.2-2.6.6z"/>'
          '<path fill="#2684FC" d="M30 25H18l-6.8 12.7c.8.4 1.7.7 2.6.7h20.4c.9 0 1.8-.3 2.6-.7z"/>'
          '<path fill="#FFBA00" d="M38.4 14.3l-6-10.4c-.5-.8-1.1-1.4-1.9-1.8L24 11.5 30 25h14c0-.9-.2-1.8-.7-2.6z"/></svg>')
_FOLDER = ('<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path fill="#B08D3C" d="M3 6a2 2 0 012-2h4l2 2h8a2 2 0 012 2v10a2 2 0 01-2 2H5a2 2 0 01-2-2z"/>'
           '<path fill="#E6D3A1" d="M3 10h18v8a2 2 0 01-2 2H5a2 2 0 01-2-2z"/></svg>')
_REFRESH = ('<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" fill="none" stroke="#1F3F9E" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M20 11a8 8 0 10-2.3 5.7"/><path d="M20 4v7h-7"/></svg>')

RADIAL_HTML = f"""
<div class="ma-radial">
  <input type="checkbox" id="ma-menu-toggle" class="ma-toggle">
  <label for="ma-menu-toggle" class="ma-centro" tabindex="0" role="button" aria-label="Menu de Google Drive">{_G}</label>
  <svg class="ma-lineas" viewBox="0 0 400 400" preserveAspectRatio="xMidYMid meet" aria-hidden="true">
    <path class="ma-l ma-l1" d="M 200 200 Q 230 130 200 70"/>
    <path class="ma-l ma-l2" d="M 200 200 Q 130 230 70 200"/>
    <path class="ma-l ma-l3" d="M 200 200 Q 150 170 104 104"/>
  </svg>
  <div class="ma-item ma-i1"><button class="ma-icono" data-tip="Conectar Drive" aria-label="Conectar Google Drive"
       onclick="var b=document.getElementById('btn-drive');if(b)b.click();">{_DRIVE}</button></div>
  <div class="ma-item ma-i2"><a class="ma-icono" data-tip="Abrir Drive" href="https://drive.google.com/drive/my-drive"
       target="_blank" rel="noopener" aria-label="Abrir Google Drive">{_FOLDER}</a></div>
  <div class="ma-item ma-i3"><button class="ma-icono" data-tip="Actualizar lista" aria-label="Actualizar lista de PDF"
       onclick="var b=document.getElementById('btn-lista');if(b)b.click();">{_REFRESH}</button></div>
</div>
"""

CSS += """
.ma-radial { --tinta: #152C6E; --oro: #B08D3C; --azul: #1F3F9E; --crema: #FBF6E9;
  position: fixed; right: -44px; bottom: -44px; width: 270px; height: 270px; z-index: 99999; pointer-events: none; overflow: visible; }
.ma-radial .ma-centro, .ma-radial .ma-icono { pointer-events: auto; }
.ma-toggle { position: absolute; opacity: 0; pointer-events: none; }
.ma-centro { position: absolute; left: 50%; top: 50%; width: 4.6em; height: 4.6em; transform: translate(-50%,-50%);
  background: var(--crema); border: 3.5px solid var(--tinta); border-radius: 45% 55% 45% 55% / 55% 45% 55% 45%;
  display: flex; align-items: center; justify-content: center; cursor: pointer; z-index: 100;
  box-shadow: 5px 5px 0 var(--oro); transition: transform .2s, box-shadow .2s; }
.ma-centro:hover { transform: translate(-50%,-50%) scale(1.06) rotate(-3deg); box-shadow: 7px 7px 0 var(--azul); }
.ma-centro:active { transform: translate(-50%,-50%) scale(.95); box-shadow: 2px 2px 0 var(--tinta); }
.ma-centro svg { width: 2.6em; height: 2.6em; transition: transform .5s cubic-bezier(.68,-.55,.265,1.55); }
.ma-toggle:checked ~ .ma-centro svg { transform: rotate(180deg) scale(.9); }
.ma-lineas { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; z-index: 1; overflow: visible; }
.ma-l { fill: none; stroke-width: 4; stroke-linecap: round; opacity: 0; stroke-dasharray: 200; stroke-dashoffset: 200;
  transition: opacity .3s, stroke-dashoffset .6s cubic-bezier(.4,0,.2,1); }
.ma-l1 { stroke: #B08D3C; } .ma-l2 { stroke: #1F3F9E; } .ma-l3 { stroke: #E6D3A1; }
.ma-toggle:checked ~ .ma-lineas .ma-l { opacity: 1; stroke-dashoffset: 0; }
.ma-item { position: absolute; left: 50%; top: 50%; opacity: 0; transform: translate(-50%,-50%) scale(0) rotate(-20deg); z-index: 10;
  transition: opacity .35s, top .55s cubic-bezier(.68,-.55,.265,1.55), left .55s cubic-bezier(.68,-.55,.265,1.55), transform .55s cubic-bezier(.68,-.55,.265,1.55); }
.ma-toggle:checked ~ .ma-item { opacity: 1; transform: translate(-50%,-50%) scale(1) rotate(0); }
.ma-toggle:checked ~ .ma-i1 { top: 17%; left: 50%; transition-delay: .08s; }
.ma-toggle:checked ~ .ma-i2 { top: 50%; left: 17%; transition-delay: .16s; }
.ma-toggle:checked ~ .ma-i3 { top: 26%; left: 26%; transition-delay: .24s; }
.ma-icono { position: relative; width: 3.4em; height: 3.4em; background: var(--crema); display: flex; align-items: center; justify-content: center;
  cursor: pointer; border: 3px solid var(--tinta); padding: 0; text-decoration: none; transition: transform .2s, box-shadow .2s; }
.ma-i1 .ma-icono { border-radius: 50% 45% 55% 40% / 55% 45% 50% 50%; box-shadow: 4px 4px 0 var(--oro); }
.ma-i2 .ma-icono { border-radius: 40% 60% 45% 55% / 50% 55% 40% 60%; box-shadow: -4px 4px 0 var(--azul); }
.ma-i3 .ma-icono { border-radius: 55% 45% 50% 55% / 45% 55% 60% 40%; box-shadow: 4px -4px 0 #E6D3A1; }
@keyframes ma-wiggle { 0%{transform:scale(1.15) rotate(-6deg)} 50%{transform:scale(1.15) rotate(6deg)} 100%{transform:scale(1.15) rotate(-6deg)} }
.ma-icono:hover { animation: ma-wiggle .4s ease-in-out infinite; box-shadow: 6px 6px 0 var(--tinta) !important; z-index: 20; }
.ma-icono svg { width: 1.9em; height: 1.9em; }
.ma-icono::after { content: attr(data-tip); position: absolute; bottom: 125%; left: 50%; z-index: 100000; transform: translateX(-50%) translateY(8px) rotate(-3deg) scale(.8);
  background: var(--crema); color: var(--tinta); border: 2px solid var(--tinta); border-radius: 12px 12px 12px 0; padding: .35em .8em;
  font-size: .8em; white-space: nowrap; opacity: 0; pointer-events: none; box-shadow: 3px 3px 0 var(--oro); transition: all .2s; }
.ma-icono:hover::after { opacity: 1; transform: translateX(-50%) translateY(0) rotate(-3deg) scale(1); }
"""

CSS += """
.ma-item:hover, .ma-item:focus-within { z-index: 60 !important; }
.ma-i2 .ma-icono::after, .ma-i3 .ma-icono::after { bottom: auto; top: 50%; left: auto; right: 125%;
  transform: translateY(-50%) translateX(8px) rotate(-2deg) scale(.8); border-radius: 12px 0 12px 12px; }
.ma-i2 .ma-icono:hover::after, .ma-i3 .ma-icono:hover::after { transform: translateY(-50%) translateX(0) rotate(-2deg) scale(1); }
"""

CSS += """
/* ---- burbujas del chat ---- */
#chat-zona .message.user, #chat-zona .message.bot { padding: 11px 16px !important; max-width: 78%;
  box-shadow: 0 2px 6px rgba(21,44,110,.12) !important; }
#chat-zona .message.user { background: linear-gradient(135deg, #1F3F9E 0%, #152C6E 100%) !important;
  border: 1.5px solid #B08D3C !important; border-radius: 20px 20px 6px 20px !important; }
#chat-zona .message.bot { background: #FFFDF6 !important; border: 1.5px solid #E6D3A1 !important;
  border-left: 4px solid #B08D3C !important; border-radius: 20px 20px 20px 6px !important; }
#chat-zona .message.user *, #chat-zona .message.bot * { background: transparent !important; border: none !important;
  box-shadow: none !important; outline: none !important; }
#chat-zona .message.user, #chat-zona .message.user * { color: #FFF8E8 !important; }
#chat-zona .message.bot, #chat-zona .message.bot * { color: #1B2438 !important; }
#chat-zona .message.bot em { color: #8A6D2B !important; font-size: .85em; }
#chat-zona .message p { margin: 0 0 .4em 0; line-height: 1.5; }
#chat-zona .message p:last-child { margin-bottom: 0; }
#chat-zona .message.user ::selection { background: #B08D3C; color: #fff; }
#chat-zona .message-buttons-left button, #chat-zona .message-buttons-right button,
#chat-zona [class*="message-buttons"] button { border-radius: 999px !important; }
"""
CSS += """
#chat-zona .message.user *, #chat-zona .message.bot * { opacity: 1 !important; }
#chat-zona .message.user p { font-size: 1rem; letter-spacing: .01em; }
"""
