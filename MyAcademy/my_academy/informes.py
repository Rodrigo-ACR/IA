"""Generador de PDF academico de My Academy. Tipografia Arial (formal). Paleta: azul rey, dorado antiguo, crema."""
import os, re
from datetime import datetime
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                Image, KeepTogether, HRFlowable, PageBreak, ListFlowable, ListItem)
from .config import ASSETS

AZUL = colors.HexColor("#1F3F9E")
AZUL_OSCURO = colors.HexColor("#152C6E")
ORO = colors.HexColor("#B08D3C")
ORO_CLARO = colors.HexColor("#E6D3A1")
CREMA = colors.HexColor("#F7F1E3")
CREMA_CAJA = colors.HexColor("#FBF6E9")
TINTA = colors.HexColor("#1B2438")
GRIS = colors.HexColor("#6B7280")
VERDE, AMBAR, ROJO = colors.HexColor("#2F6B3F"), colors.HexColor("#A66A00"), colors.HexColor("#9B2C2C")

# -- Arial: Windows -> Liberation Sans (metricamente identica) -> Helvetica integrada ------------
_FUENTE = None


def fuente():
    """Registra Arial y devuelve (normal, negrita, cursiva, negrita-cursiva)."""
    global _FUENTE
    if _FUENTE:
        return _FUENTE
    candidatos = [
        ("C:/Windows/Fonts", ("arial.ttf", "arialbd.ttf", "ariali.ttf", "arialbi.ttf")),
        ("/usr/share/fonts/truetype/msttcorefonts", ("Arial.ttf", "Arial_Bold.ttf", "Arial_Italic.ttf", "Arial_Bold_Italic.ttf")),
        ("/usr/share/fonts/truetype/liberation", ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf",
                                                   "LiberationSans-Italic.ttf", "LiberationSans-BoldItalic.ttf")),
        ("/usr/share/fonts/liberation", ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf",
                                          "LiberationSans-Italic.ttf", "LiberationSans-BoldItalic.ttf")),
    ]
    for carpeta, archivos in candidatos:
        rutas = [os.path.join(carpeta, a) for a in archivos]
        if all(os.path.exists(r) for r in rutas):
            nombres = ("Arial", "Arial-Bold", "Arial-Italic", "Arial-BoldItalic")
            for n, r in zip(nombres, rutas):
                pdfmetrics.registerFont(TTFont(n, r))
            pdfmetrics.registerFontFamily("Arial", normal=nombres[0], bold=nombres[1],
                                          italic=nombres[2], boldItalic=nombres[3])
            _FUENTE = nombres
            return _FUENTE
    _FUENTE = ("Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Helvetica-BoldOblique")   # igual a Arial en forma
    return _FUENTE


def _limpio(t):
    """Texto seguro: sin markdown, sin rayas largas ni punto medio, sin caracteres que la fuente no dibuja."""
    t = str(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", t)
    t = re.sub(r"__|`", "", t)
    t = re.sub(r"^#+\s*", "", t, flags=re.M)
    for malo in ("\u2014", "\u2013", "\u2012", "\u2212"):
        t = t.replace(malo, "--")
    for malo in ("\u2010", "\u2011"):
        t = t.replace(malo, "-")
    t = t.replace("\u00b7", ",").replace("\u2022", "-")
    for esp in ("\u00a0", "\u202f", "\u2009", "\u200b"):
        t = t.replace(esp, " ")
    if fuente()[0] == "Helvetica":
        t = t.encode("cp1252", "replace").decode("cp1252")
    return t


def _p(t):
    return escape(_limpio(t))


def estilos():
    n, b, i, bi = fuente()
    return {
        "cuerpo": ParagraphStyle("cuerpo", fontName=n, fontSize=10.5, leading=15.5, textColor=TINTA, alignment=TA_JUSTIFY),
        "caja": ParagraphStyle("caja", fontName=n, fontSize=10.5, leading=15.5, textColor=TINTA, alignment=TA_JUSTIFY, spaceAfter=6),
        "h1": ParagraphStyle("h1", fontName=b, fontSize=13.5, leading=17, textColor=AZUL, spaceBefore=16, spaceAfter=2, keepWithNext=1),
        "titulo": ParagraphStyle("titulo", fontName=b, fontSize=16, leading=21, textColor=AZUL_OSCURO, spaceAfter=4),
        "etq": ParagraphStyle("etq", fontName=b, fontSize=8.5, leading=11, textColor=ORO),
        "meta_k": ParagraphStyle("meta_k", fontName=b, fontSize=9, leading=12, textColor=AZUL_OSCURO),
        "meta_v": ParagraphStyle("meta_v", fontName=n, fontSize=9, leading=12, textColor=TINTA),
        "cita": ParagraphStyle("cita", fontName=i, fontSize=9.5, leading=13.5, textColor=TINTA, alignment=TA_LEFT),
        "nota": ParagraphStyle("nota", fontName=i, fontSize=8.5, leading=12, textColor=GRIS),
        "th": ParagraphStyle("th", fontName=b, fontSize=9, leading=12, textColor=colors.white),
        "td": ParagraphStyle("td", fontName=n, fontSize=9, leading=12, textColor=TINTA),
        "tdc": ParagraphStyle("tdc", fontName=n, fontSize=9, leading=12, textColor=TINTA, alignment=TA_CENTER),
    }


class _LienzoNumerado(canvas.Canvas):
    """Pie de pagina con 'Pagina X de Y'."""
    pie_izq = "My Academy"

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self._paginas = []

    def showPage(self):
        self._paginas.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._paginas)
        for estado in self._paginas:
            self.__dict__.update(estado)
            self._pie(total)
            super().showPage()
        super().save()

    def _pie(self, total):
        n, b, i, bi = fuente()
        w, h = LETTER
        self.setStrokeColor(ORO)
        self.setLineWidth(0.8)
        self.line(2 * cm, 1.6 * cm, w - 2 * cm, 1.6 * cm)
        self.setFont(n, 8)
        self.setFillColor(GRIS)
        self.drawString(2 * cm, 1.1 * cm, _limpio(self.pie_izq))
        self.drawRightString(w - 2 * cm, 1.1 * cm, f"Pagina {self._pageNumber} de {total}")


def _marco_pagina(c, doc):
    """Fondo crema muy suave y borde dorado fino alrededor de cada pagina."""
    w, h = LETTER
    c.saveState()
    c.setFillColor(CREMA)
    c.rect(0, 0, w, h, stroke=0, fill=1)
    c.setStrokeColor(ORO)
    c.setLineWidth(0.6)
    c.rect(1.0 * cm, 1.0 * cm, w - 2.0 * cm, h - 2.0 * cm, stroke=1, fill=0)
    c.restoreState()


def _portada(titulo_doc, subtitulo, st):
    """Banda azul rey con el logo y el nombre, filete dorado doble."""
    ancho = LETTER[0] - 4 * cm
    logo = Image(str(ASSETS / "logo.png"), width=2.3 * cm, height=2.3 * cm)
    n, b, i, bi = fuente()
    marca = ParagraphStyle("m", fontName=b, fontSize=9, leading=12, textColor=ORO_CLARO, charSpace=3)
    t_doc = ParagraphStyle("t", fontName=b, fontSize=22, leading=26, textColor=colors.white)
    sub = ParagraphStyle("s", fontName=n, fontSize=10.5, leading=14, textColor=ORO_CLARO)
    texto = [Paragraph("MY ACADEMY", marca), Spacer(1, 3), Paragraph(_p(titulo_doc), t_doc),
             Spacer(1, 3), Paragraph(_p(subtitulo), sub)]
    tabla = Table([[logo, texto]], colWidths=[3.0 * cm, ancho - 3.0 * cm])
    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), AZUL_OSCURO), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 14), ("BOTTOMPADDING", (0, 0), (-1, -1), 14),
        ("BOX", (0, 0), (-1, -1), 1.4, ORO)]))
    return [tabla, Spacer(1, 3), HRFlowable(width="100%", thickness=0.6, color=ORO, spaceBefore=0, spaceAfter=10)]


def _seccion(num, texto, st):
    hr = HRFlowable(width="100%", thickness=1.1, color=ORO, spaceBefore=1, spaceAfter=7)
    hr.keepWithNext = True
    return [Paragraph(f"{num}.  {_p(texto)}", st["h1"]), hr]


def _meta(filas, st):
    datos = [[Paragraph(_p(k), st["meta_k"]), Paragraph(_p(v), st["meta_v"])] for k, v in filas]
    t = Table(datos, colWidths=[4.2 * cm, LETTER[0] - 4 * cm - 4.2 * cm])
    t.setStyle(TableStyle([
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, ORO_CLARO), ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 2), ("BACKGROUND", (0, 0), (0, -1), CREMA_CAJA)]))
    return t


def _caja(parrafos, st):
    """Texto destacado en caja crema con barra dorada a la izquierda."""
    t = Table([[parrafos]], colWidths=[LETTER[0] - 4 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CREMA_CAJA), ("BOX", (0, 0), (-1, -1), 0.5, ORO_CLARO),
        ("LINEBEFORE", (0, 0), (0, -1), 3, ORO), ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
    return t


def _tabla(encabezado, filas, anchos, st, centradas=(), colorear_estado=None):
    thc = ParagraphStyle("thc", parent=st["th"], alignment=TA_CENTER)
    data = [[Paragraph(_p(h), thc if j in centradas else st["th"]) for j, h in enumerate(encabezado)]]
    for f in filas:
        data.append([Paragraph(_p(c), st["tdc"] if j in centradas else st["td"]) for j, c in enumerate(f)])
    t = Table(data, colWidths=anchos, repeatRows=1)
    estilo = [("BACKGROUND", (0, 0), (-1, 0), AZUL), ("LINEBELOW", (0, 0), (-1, 0), 1.2, ORO),
              ("ROWBACKGROUNDS", (0, 1), (-1, -1), [CREMA_CAJA, colors.white]),
              ("LINEBELOW", (0, 1), (-1, -1), 0.3, ORO_CLARO), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
              ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
              ("BOX", (0, 0), (-1, -1), 0.6, ORO)]
    t.setStyle(TableStyle(estilo))
    return t


def _construir(ruta, historia, pie):
    _LienzoNumerado.pie_izq = pie
    fuente()
    w, h = LETTER
    doc = BaseDocTemplate(ruta, pagesize=LETTER, leftMargin=2 * cm, rightMargin=2 * cm,
                          topMargin=1.9 * cm, bottomMargin=2.2 * cm, title=_limpio(pie), author="My Academy")
    doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(2 * cm, 2.2 * cm, w - 4 * cm, h - 4.1 * cm, id="f",
                                                             leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)],
                                       onPage=_marco_pagina)])
    doc.build(historia, canvasmaker=_LienzoNumerado)
    return ruta


def generar_ficha_lectura(ruta, titulo, resumen, puntos, contexto_rag, archivo="", paginas=0,
                          estrategia="", trace_id="-"):
    """Ficha de lectura academica en PDF."""
    st = estilos()
    h = _portada("Ficha de Lectura", "Asistente de investigacion academica", st)
    h += [Spacer(1, 4), Paragraph("DOCUMENTO ANALIZADO", st["etq"]), Spacer(1, 2),
          Paragraph(_p(titulo), st["titulo"]), Spacer(1, 4)]
    h.append(_meta([("Archivo original", archivo or "-"), ("Paginas", str(paginas or "-")),
                    ("Fecha de generacion", datetime.now().strftime("%d-%m-%Y, %H:%M")),
                    ("Estrategia aplicada", estrategia or "-"), ("Identificador de traza", trace_id)], st))
    h += _seccion(1, "Resumen", st)
    parrafos = [Paragraph(_p(par), st["caja"]) for par in re.split(r"\n\s*\n|\n", str(resumen)) if par.strip()]
    h.append(_caja(parrafos or [Paragraph("Sin resumen disponible.", st["caja"])], st))
    if puntos:
        h += _seccion(2, "Puntos clave", st)
        filas = [[Paragraph(f"<font color='#B08D3C'><b>{k}</b></font>", st["tdc"]), Paragraph(_p(p), st["cuerpo"])]
                 for k, p in enumerate(puntos, 1)]
        t = Table(filas, colWidths=[1.0 * cm, LETTER[0] - 4 * cm - 1.0 * cm])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.3, ORO_CLARO),
                               ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
        h.append(t)
    if contexto_rag:
        h += _seccion(3 if puntos else 2, "Contexto recuperado (RAG)", st)
        h.append(_tabla(["N.", "Fragmento de la base de conocimiento"],
                        [[str(k), c] for k, c in enumerate(contexto_rag, 1)],
                        [1.0 * cm, LETTER[0] - 4 * cm - 1.0 * cm], st, centradas=(0,)))
    h += [Spacer(1, 16), HRFlowable(width="100%", thickness=0.5, color=ORO_CLARO, spaceAfter=5),
          Paragraph("Documento generado automaticamente por My Academy con apoyo de un modelo de lenguaje. "
                    "Verifique los datos importantes contra el documento original antes de citarlos.", st["nota"])]
    return _construir(ruta, h, "My Academy  |  Ficha de lectura")


def generar_informe_observabilidad(ruta, fuente_datos, kpis_smart, kpis_generales, calidad_planificador,
                                   latencia_etapas, errores, seguridad_resumen, graficos=()):
    """Informe del panel de administrador. Cada argumento es una lista de filas (listas de texto)."""
    st = estilos()
    ancho = LETTER[0] - 4 * cm
    h = _portada("Informe de Observabilidad", "Panel de administrador", st)
    h.append(Spacer(1, 4))
    h.append(_meta([("Fuente de los datos", fuente_datos), ("Fecha de generacion", datetime.now().strftime("%d-%m-%Y, %H:%M"))], st))
    h += _seccion(1, "Indicadores con meta y plazo (SMART)", st)
    h.append(_tabla(["Indicador", "Hoy", "Meta", "Plazo", "Estado"], kpis_smart,
                    [6.2 * cm, 2.0 * cm, 2.0 * cm, 3.0 * cm, ancho - 13.2 * cm], st, centradas=(1, 2, 3, 4)))
    h += _seccion(2, "Indicadores generales", st)
    h.append(_tabla(["Indicador", "Valor"], kpis_generales, [ancho * 0.65, ancho * 0.35], st, centradas=(1,)))
    n_sec = 3
    if calidad_planificador:
        h += _seccion(n_sec, "Calidad del planificador por categoria", st)
        h.append(_tabla(["Categoria", "Precision"], calidad_planificador, [ancho * 0.65, ancho * 0.35], st, centradas=(1,)))
        n_sec += 1
    if latencia_etapas:
        h += _seccion(n_sec, "Latencia por etapa", st)
        h.append(_tabla(["Etapa", "Llamadas", "Media (s)", "Maxima (s)"], latencia_etapas,
                        [ancho * 0.4, ancho * 0.2, ancho * 0.2, ancho * 0.2], st, centradas=(1, 2, 3)))
        n_sec += 1
    h += _seccion(n_sec, "Errores, fallbacks y bloqueos de seguridad", st)
    h.append(_tabla(["Origen", "Tipo", "Cantidad"], errores or [["-", "Sin eventos", "0"]],
                    [ancho * 0.3, ancho * 0.5, ancho * 0.2], st, centradas=(2,)))
    n_sec += 1
    if seguridad_resumen:
        h += _seccion(n_sec, "Seguridad", st)
        h.append(_tabla(["Control", "Resultado"], seguridad_resumen, [ancho * 0.65, ancho * 0.35], st, centradas=(1,)))
        n_sec += 1
    for k, g in enumerate(graficos):
        if os.path.exists(g):
            if k == 0:
                h += _seccion(n_sec, "Graficos", st)
            h += [Image(g, width=ancho, height=ancho * 0.45), Spacer(1, 8)]
    h += [Spacer(1, 10), Paragraph("Informe generado automaticamente a partir de los registros JSON Lines con trace_id.", st["nota"])]
    return _construir(ruta, h, "My Academy  |  Informe de observabilidad")
