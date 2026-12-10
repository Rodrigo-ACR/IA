"""My Academy: asistente de investigacion academica + panel de administrador (observabilidad).

Ejecutar en tu PC:      python app.py
En Google Colab:        !python app.py --share      (o ejecutar las celdas del cuaderno)
"""
import sys, inspect, glob, os
import gradio as gr

from my_academy import config, nucleo, drive, panel_admin as pa, pruebas_seguridad, tema
from my_academy.config import SALIDAS

GR_MAYOR = int(gr.__version__.split(".")[0])
TITULO = "My Academy"


# ----------------------------------------------------------------------------------------------
# Navegacion
# ----------------------------------------------------------------------------------------------
def html(valor="", **kw):
    """gr.HTML sin caja propia (el tema ya dibuja sus bordes)."""
    return gr.HTML(valor, elem_classes=["ma-plano"], **kw)


VISTAS = ["chat", "biblioteca", "admin", "acerca"]


def mostrar(vista):
    return [gr.update(visible=(v == vista)) for v in VISTAS]


# ----------------------------------------------------------------------------------------------
# Drive y biblioteca
# ----------------------------------------------------------------------------------------------
def html_estado_drive():
    if drive.DRIVE.conectado:
        enlace = drive.DRIVE.enlace_carpeta()
        return (f"<div class='ma-estado-drive'>Drive: conectado. "
                f"<a href='{enlace}' target='_blank'>Abrir carpeta My Academy</a></div>")
    return "<div class='ma-estado-drive'>Drive: sin conectar. Tus PDF se guardan solo en este equipo.</div>"


def conectar_drive():
    msg = drive.DRIVE.conectar()
    return html_estado_drive(), html_estado_drive(), msg, listar_pdfs()


def subir_pendientes():
    if not drive.DRIVE.conectado:
        return "Primero conecta Google Drive.", listar_pdfs()
    n, fallos = drive.DRIVE.subir_pendientes()
    msg = f"Se subieron {n} PDF a Drive." if n else "No hay PDF pendientes: todo esta en Drive."
    if fallos:
        msg += f" {fallos} no se pudieron subir (revisa la consola)."
    return msg, listar_pdfs()


def listar_pdfs():
    rutas = sorted(glob.glob(str(SALIDAS / "*.pdf")), key=os.path.getmtime, reverse=True)
    return rutas or None


# ----------------------------------------------------------------------------------------------
# Panel de administrador
# ----------------------------------------------------------------------------------------------
def refrescar_panel(fuente):
    ev, df_eval, resumen = pa.cargar(fuente)
    ids = pa.ids_trazas(ev)
    return (pa.html_semaforo(ev, df_eval), pa.html_kpis(ev), pa.fig_precision(df_eval),
            pa.tabla_confusion(df_eval), pa.tabla_fallos(df_eval), pa.fig_latencia_etapa(ev),
            pa.fig_latencia_estrategia(ev), pa.fig_serie(ev), pa.tabla_lentas(ev), pa.tabla_errores(ev),
            pa.tabla_fallbacks(ev), pa.fig_tokens(ev), pa.html_seguridad(ev, resumen),
            gr.update(choices=ids, value=ids[0] if ids else None), pa.traza(ev, ids[0] if ids else None))


def ver_traza(fuente, trace_id):
    ev, _, _ = pa.cargar(fuente)
    return pa.traza(ev, trace_id)


def informe_pdf(fuente):
    ruta = pa.generar_pdf_informe(fuente)
    extra = ""
    if drive.DRIVE.conectado:
        try:
            extra = f" Guardado tambien en Drive: {drive.DRIVE.subir_informe(ruta)}"
        except Exception as e:
            extra = f" (no se pudo subir a Drive: {type(e).__name__})"
    return ruta, "Informe generado." + extra


def autoprueba():
    filas, r = pruebas_seguridad.ejecutar()
    return (f"<div class='kpi-grid'><div class='kpi'><div class='kpi-v'>{r['correctas']}/{r['total']}</div>"
            f"<div class='kpi-n'>pruebas correctas (intentos de sacar el prompt, inyecciones y mensajes legitimos)</div></div></div>",
            filas)


# ----------------------------------------------------------------------------------------------
# Construccion de la interfaz
# ----------------------------------------------------------------------------------------------
def construir():
    kw = {"title": TITULO}
    if GR_MAYOR < 6:
        kw.update(css=tema.CSS, head=tema.HEAD)
    with gr.Blocks(**kw) as demo:
        with (gr.Sidebar(open=True, width=290) if hasattr(gr, "Sidebar") else gr.Column(scale=0, min_width=290)):
            html(f"<div class='ma-marca'>{tema.LOGO_SVG}<div><div class='ma-nombre'>My Academy</div>"
                    f"<div class='ma-lema'>Asistente academico</div></div></div>")
            btn_admin = gr.Button("Administrador", elem_id="btn-admin", size="sm")
            html("<hr class='ma-linea'>")
            with gr.Column(elem_classes="ma-nav"):
                b_chat = gr.Button("Asistente")
                b_bib = gr.Button("Mi biblioteca")
                b_acerca = gr.Button("Acerca de")
            estado_lateral = html(html_estado_drive())
            if nucleo.modo_demo():
                html("<div class='ma-estado-drive'>Modo demo: no hay claves de API en el archivo .env, "
                        "las respuestas son de ejemplo.</div>")

        # ---- Vista: chat --------------------------------------------------------------------
        with gr.Column(visible=True, elem_classes="ma-vista") as v_chat:
            html("<div class='ma-sub'>Investigacion academica</div><div class='ma-titulo'>Asistente My Academy</div>"
                    "<p class='ma-nota'>Saluda, pregunta como funciono, o sube un paper en PDF: lo traduzco, lo resumo "
                    "y genero una ficha de lectura.</p>")
            ci_kw = dict(
                fn=nucleo.responder, multimodal=True,
                chatbot=gr.Chatbot(height=480, placeholder="<b>Hola.</b> Sube un PDF o escribe tu consulta.", elem_id="chat-zona"),
                textbox=gr.MultimodalTextbox(file_types=[".pdf"], placeholder="Escribe tu mensaje o adjunta un PDF...",
                                             sources=["upload"], file_count="single"),
                examples=[{"text": "Hola, que puedes hacer?", "files": []},
                          {"text": "Como funciona el RAG en este sistema?", "files": []}],
            )
            if "type" in inspect.signature(gr.ChatInterface.__init__).parameters:
                ci_kw["type"] = "messages"
            gr.ChatInterface(**ci_kw)

        # ---- Vista: biblioteca ----------------------------------------------------------------
        with gr.Column(visible=False, elem_classes="ma-vista") as v_bib:
            html("<div class='ma-sub'>Mis documentos</div><div class='ma-titulo'>Biblioteca</div>"
                    "<p class='ma-nota'>Al conectar Google Drive se crea la carpeta <b>My Academy</b> con subcarpetas: "
                    "Fichas de Lectura (separadas por mes) e Informes de Observabilidad.</p>")
            html(tema.RADIAL_HTML)
            html("<p class='ma-nota'>Tip: toca la G de Google, abajo a la derecha, para abrir el menu de Drive.</p>")
            with gr.Row():
                btn_drive = gr.Button("Conectar Google Drive", variant="primary", elem_id="btn-drive")
                btn_lista = gr.Button("Actualizar lista", elem_id="btn-lista")
                btn_pend = gr.Button("Subir pendientes a Drive", elem_id="btn-pend")
            msg_drive = gr.Textbox(label="Estado", interactive=False, value=drive.DRIVE.mensaje)
            estado_bib = html(html_estado_drive())
            html("<div class='ma-seccion'>PDF generados en este equipo</div>")
            archivos = gr.File(label="Fichas e informes", file_count="multiple", value=listar_pdfs(), interactive=False)

        # ---- Vista: administrador ------------------------------------------------------------
        with gr.Column(visible=False, elem_classes="ma-vista") as v_admin:
            html("<div class='ma-sub'>Observabilidad, seguridad y calidad</div><div class='ma-titulo'>Panel de administrador</div>")
            with gr.Row():
                fuente = gr.Radio(pa.FUENTES, value=pa.FUENTE_EP3, label="Fuente de los datos", scale=3)
                btn_ref = gr.Button("Actualizar", scale=1)
                btn_inf = gr.Button("Generar informe PDF", variant="primary", scale=1)
            with gr.Row():
                inf_msg = gr.Textbox(label="Informe", interactive=False, scale=2)
                inf_file = gr.File(label="Descargar", interactive=False, scale=1)

            html("<div class='ma-seccion'>KPI con meta y plazo (SMART)</div>")
            h_sem = html()
            html("<div class='ma-seccion'>Indicadores generales</div>")
            h_kpi = html()

            html("<div class='ma-seccion'>Calidad del planificador</div>")
            with gr.Row():
                f_prec = gr.Plot(show_label=False)
                with gr.Column():
                    t_conf = gr.Dataframe(label="Matriz de confusion (esperada vs elegida)", interactive=False)
                    t_fallos = gr.Dataframe(label="Entradas donde se equivoco al menos una vez", interactive=False)

            html("<div class='ma-seccion'>Latencia</div>")
            with gr.Row():
                f_lat_e = gr.Plot(show_label=False)
                f_lat_s = gr.Plot(show_label=False)
            f_serie = gr.Plot(show_label=False)
            t_lentas = gr.Dataframe(label="Las 5 respuestas mas lentas", interactive=False)

            html("<div class='ma-seccion'>Errores, fallbacks y consumo</div>")
            with gr.Row():
                t_err = gr.Dataframe(label="Errores, fallbacks y bloqueos", interactive=False)
                f_tok = gr.Plot(show_label=False)
            t_fb = gr.Dataframe(label="Detalle de cada fallback del planificador y su causa", interactive=False)

            html("<div class='ma-seccion'>Seguridad</div>")
            h_seg = html()
            btn_seg = gr.Button("Ejecutar prueba de seguridad del prompt (sin gastar tokens)")
            h_seg2 = html()
            t_seg = gr.Dataframe(headers=["entrada", "esperado", "resultado", "motivo", "estado"],
                                 label="Resultado de la prueba", interactive=False)

            html("<div class='ma-seccion'>Trazabilidad de un mensaje</div>")
            d_trace = gr.Dropdown(label="trace_id", choices=[])
            t_trace = gr.Dataframe(label="Eventos del mensaje, en orden", interactive=False)

        # ---- Vista: acerca de -----------------------------------------------------------------
        with gr.Column(visible=False, elem_classes="ma-vista") as v_acerca:
            html("<div class='ma-sub'>Informacion</div><div class='ma-titulo'>Acerca de My Academy</div>"
                    "<div class='ma-seccion'>Que hace</div>"
                    "<p>Traduce y resume papers en PDF, genera fichas de lectura academicas, responde preguntas y recuerda "
                    "la conversacion. Un agente planificador elige la estrategia antes de actuar.</p>"
                    "<div class='ma-seccion'>Privacidad y seguridad</div>"
                    "<p>Las instrucciones internas son confidenciales. Los registros guardan solo un extracto del mensaje con "
                    "datos personales enmascarados. El texto que enviaste se procesa en los servicios del modelo de lenguaje "
                    "y de embeddings configurados.</p>"
                    "<div class='ma-seccion'>Proyecto</div>"
                    "<p>Ingenieria de Soluciones con Inteligencia Artificial (ISY0101), Duoc UC. Autor: Rodrigo Concha.</p>")

        # ---- Eventos ----------------------------------------------------------------------------
        vistas = [v_chat, v_bib, v_admin, v_acerca]
        b_chat.click(lambda: mostrar("chat"), None, vistas)
        b_bib.click(lambda: mostrar("biblioteca"), None, vistas)
        b_acerca.click(lambda: mostrar("acerca"), None, vistas)
        btn_admin.click(lambda: mostrar("admin"), None, vistas)

        btn_drive.click(conectar_drive, None, [estado_lateral, estado_bib, msg_drive, archivos])
        btn_lista.click(listar_pdfs, None, archivos)
        btn_pend.click(subir_pendientes, None, [msg_drive, archivos])

        salidas_panel = [h_sem, h_kpi, f_prec, t_conf, t_fallos, f_lat_e, f_lat_s, f_serie, t_lentas, t_err,
                         t_fb, f_tok, h_seg, d_trace, t_trace]
        for disparador in (btn_ref.click, fuente.change):
            disparador(refrescar_panel, fuente, salidas_panel)
        btn_admin.click(refrescar_panel, fuente, salidas_panel)
        demo.load(refrescar_panel, fuente, salidas_panel)
        d_trace.change(ver_traza, [fuente, d_trace], t_trace)
        btn_inf.click(informe_pdf, fuente, [inf_file, inf_msg])
        btn_seg.click(autoprueba, None, [h_seg2, t_seg])
    return demo


def lanzar(share=False, inbrowser=False, puerto=7860):
    drive.DRIVE.conectar_si_hay_token()
    demo = construir()
    kw = dict(share=share, inbrowser=inbrowser, server_port=puerto, show_error=False)
    if GR_MAYOR >= 6:
        kw.update(css=tema.CSS, head=tema.HEAD)
    demo.queue().launch(**kw)


if __name__ == "__main__":
    lanzar(share="--share" in sys.argv, inbrowser="--no-browser" not in sys.argv)
