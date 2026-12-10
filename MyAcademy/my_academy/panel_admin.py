"""Panel de administrador: calcula todo lo que pedia la EP3 (metricas, latencia, errores, tokens,
seguridad, trazabilidad) y los KPI con meta y plazo. No depende de la interfaz."""
import json, os
from datetime import datetime
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from . import metricas as m
from .config import LOG_DIR, DATOS_EP3, METAS_KPI, SALIDAS

AZUL, ORO, CREMA, TINTA = "#1F3F9E", "#B08D3C", "#F7F1E3", "#1B2438"
VERDE, AMBAR, ROJO = "#2F6B3F", "#A66A00", "#9B2C2C"
FUENTE_EP3 = "Evaluacion EP3 (datos de referencia)"
FUENTE_VIVO = "Uso en vivo (esta aplicacion)"
FUENTES = [FUENTE_EP3, FUENTE_VIVO]


def cargar(fuente):
    """Devuelve (eventos, df_eval o None, resumen o None)."""
    carpeta = DATOS_EP3 if fuente == FUENTE_EP3 else LOG_DIR
    ruta = carpeta / "agent_trace.jsonl"
    ev = m.cargar_eventos(str(ruta)) if ruta.exists() and ruta.stat().st_size else pd.DataFrame()
    csv = carpeta / "evaluacion_planificador.csv"
    df_eval = pd.read_csv(csv) if csv.exists() else None
    if df_eval is None and fuente == FUENTE_VIVO and (DATOS_EP3 / "evaluacion_planificador.csv").exists():
        df_eval = None
    js = carpeta / "metricas_resumen.json"
    resumen = json.loads(js.read_text(encoding="utf-8")) if js.exists() else None
    return ev, df_eval, resumen


def estado_kpi(valor, meta, mayor_mejor, margen=0.10):
    if valor is None:
        return "SIN DATOS", "#6B7280"
    cumple = valor >= meta if mayor_mejor else valor <= meta
    if cumple:
        return "CUMPLE", VERDE
    cerca = valor >= meta * (1 - margen) if mayor_mejor else valor <= meta * (1 + margen)
    return ("EN RIESGO", AMBAR) if cerca else ("NO CUMPLE", ROJO)


def valores_actuales(ev, df_eval):
    plan = ev[ev["evento"] == "planificador"] if len(ev) else pd.DataFrame()
    if df_eval is not None and len(df_eval):
        return {"Precision del planificador": float(df_eval["acierto"].mean()),
                "Latencia p95 del planificador (s)": float(df_eval["latencia_s"].quantile(0.95)),
                "Tasa de fallback": float(df_eval["fallback"].mean())}
    if len(plan):
        return {"Precision del planificador": None,
                "Latencia p95 del planificador (s)": float(plan["duracion_s"].quantile(0.95)),
                "Tasa de fallback": float(plan["fallback"].fillna(False).astype(bool).mean())}
    return {k: None for k in METAS_KPI}


def kpi_smart(ev, df_eval):
    """Filas para tabla/HTML: (nombre, hoy, meta, plazo, estado, color)."""
    act, filas = valores_actuales(ev, df_eval), []
    for nombre, (meta, mayor, plazo) in METAS_KPI.items():
        v = act[nombre]
        est, col = estado_kpi(v, meta, mayor)
        es_pct = "Latencia" not in nombre
        fmt = (lambda x: f"{x:.1%}") if es_pct else (lambda x: f"{x:.3f} s")
        filas.append((nombre, "N/D" if v is None else fmt(v),
                      (">= " if mayor else "<= ") + fmt(meta), plazo, est, col))
    return filas


def html_semaforo(ev, df_eval):
    tarjetas = []
    for nombre, hoy, meta, plazo, est, col in kpi_smart(ev, df_eval):
        tarjetas.append(
            f"<div class='kpi-sem' style='border-top:4px solid {col}'>"
            f"<div class='kpi-n'>{nombre}</div><div class='kpi-v'>{hoy}</div>"
            f"<div class='kpi-m'>Meta {meta} &nbsp;|&nbsp; Plazo {plazo}</div>"
            f"<div class='kpi-e' style='color:{col}'>&#9679; {est}</div></div>")
    return "<div class='kpi-fila'>" + "".join(tarjetas) + "</div>"


def _t(v, suf=""):
    return "N/D" if v is None else f"{v}{suf}"


def kpis_generales(ev):
    if not len(ev):
        return []
    k = m.kpis(ev)
    return [("Solicitudes recibidas", k["solicitudes"]), ("Bloqueadas por seguridad", k["bloqueadas_seguridad"]),
            ("Respuestas con error", k["respuestas_con_error"]), ("Latencia p50 de respuesta", _t(k["latencia_p50_s"], " s")),
            ("Latencia p95 de respuesta", _t(k["latencia_p95_s"], " s")), ("Llamadas al LLM", k["llamadas_llm"]),
            ("Tasa de error del LLM", f"{k['tasa_error_llm']:.1%}"),
            ("Tasa de fallback del planificador", f"{k['tasa_fallback_planificador']:.1%}"),
            ("Tokens de entrada", f"{k['tokens_entrada']:,}"), ("Tokens de salida", f"{k['tokens_salida']:,}"),
            ("Costo estimado", f"US$ {k['costo_estimado_usd']:.5f}"), ("Memoria maxima", _t(k["memoria_max_mb"], " MB"))]


def html_kpis(ev):
    filas = kpis_generales(ev)
    if not filas:
        return "<div class='vacio'>Aun no hay eventos registrados en esta fuente.</div>"
    return "<div class='kpi-grid'>" + "".join(
        f"<div class='kpi'><div class='kpi-v'>{v}</div><div class='kpi-n'>{n}</div></div>" for n, v in filas) + "</div>"


def _fig(w=6.2, h=3.2):
    fig, ax = plt.subplots(figsize=(w, h), dpi=110)
    fig.patch.set_facecolor(CREMA)
    ax.set_facecolor("#FBF6E9")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(ORO)
    ax.tick_params(colors=TINTA, labelsize=8.5)
    ax.grid(axis="x", color="#E6D3A1", lw=0.6, alpha=0.7)
    ax.set_axisbelow(True)
    return fig, ax


def _vacio(msg):
    fig, ax = _fig()
    ax.axis("off")
    ax.text(0.5, 0.5, msg, ha="center", va="center", color=TINTA, fontsize=10)
    return fig


def fig_precision(df_eval):
    if df_eval is None or not len(df_eval):
        return _vacio("Sin evaluacion del planificador en esta fuente")
    s = df_eval.groupby("categoria")["acierto"].mean().sort_values()
    fig, ax = _fig()
    barras = ax.barh(s.index, s.values, color=[AZUL if v >= 0.9 else AMBAR if v >= 0.7 else ROJO for v in s.values], height=0.6)
    ax.set_xlim(0, 1.12)
    for b, v in zip(barras, s.values):
        ax.text(v + 0.015, b.get_y() + b.get_height() / 2, f"{v:.0%}", va="center", fontsize=9, color=TINTA)
    ax.set_title("Precision del planificador por categoria de entrada", loc="left", fontsize=10, color=AZUL, fontweight="bold")
    fig.tight_layout()
    return fig


def fig_latencia_etapa(ev):
    et = m.latencia_por_etapa(ev) if len(ev) else pd.DataFrame()
    if not len(et):
        return _vacio("Sin datos de latencia")
    et = et.sort_values("media_s")
    fig, ax = _fig()
    barras = ax.barh(et["etapa"], et["media_s"], color=AZUL, height=0.6)
    barras[-1].set_color(ORO)       # la mas lenta = cuello de botella
    for b, v in zip(barras, et["media_s"]):
        ax.text(v, b.get_y() + b.get_height() / 2, f" {v:.2f} s", va="center", fontsize=8.5, color=TINTA)
    ax.set_xlim(0, et["media_s"].max() * 1.2)
    ax.set_title("Latencia media por etapa (dorado = cuello de botella)", loc="left", fontsize=10, color=AZUL, fontweight="bold")
    fig.tight_layout()
    return fig


def fig_latencia_estrategia(ev):
    est = m.latencia_por_estrategia(ev) if len(ev) else pd.DataFrame()
    if not len(est):
        return _vacio("Aun no hay respuestas completas registradas")
    fig, ax = _fig()
    y = range(len(est))
    ax.barh([i + 0.18 for i in y], est["media_s"], height=0.34, color=AZUL, label="media")
    ax.barh([i - 0.18 for i in y], est["p95_s"], height=0.34, color=ORO, label="p95")
    ax.set_yticks(list(y)); ax.set_yticklabels(est["estrategia"])
    ax.legend(frameon=False, fontsize=8.5, loc="lower right")
    ax.set_title("Latencia total por estrategia (s)", loc="left", fontsize=10, color=AZUL, fontweight="bold")
    fig.tight_layout()
    return fig


def fig_serie(ev):
    s = m.serie_latencia(ev) if len(ev) else pd.DataFrame()
    if not len(s):
        return _vacio("Sin respuestas en el tiempo")
    fig, ax = _fig(w=12.4, h=2.8)
    ax.grid(axis="y", color="#E6D3A1", lw=0.6, alpha=0.7)
    ax.plot(range(len(s)), s["duracion_s"].values, color=AZUL, lw=1.6, marker="o", ms=3.5)
    ax.set_xlabel("Numero de respuesta", fontsize=8.5, color=TINTA)
    ax.set_ylabel("segundos", fontsize=8.5, color=TINTA)
    ax.set_title("Latencia de cada respuesta", loc="left", fontsize=10, color=AZUL, fontweight="bold")
    fig.tight_layout()
    return fig


def fig_tokens(ev):
    t = m.tokens_por_estrategia(ev) if len(ev) else pd.DataFrame()
    if not len(t) or (t["tokens_entrada"].sum() + t["tokens_salida"].sum()) == 0:
        return _vacio("Sin consumo de tokens registrado")
    fig, ax = _fig()
    y = range(len(t))
    ax.barh(list(y), t["tokens_entrada"], color=AZUL, height=0.5, label="entrada")
    ax.barh(list(y), t["tokens_salida"], left=t["tokens_entrada"], color=ORO, height=0.5, label="salida")
    ax.set_yticks(list(y)); ax.set_yticklabels(t["estrategia"])
    ax.legend(frameon=False, fontsize=8.5)
    ax.set_title("Tokens por estrategia", loc="left", fontsize=10, color=AZUL, fontweight="bold")
    fig.tight_layout()
    return fig


def tabla_confusion(df_eval):
    if df_eval is None or not len(df_eval):
        return pd.DataFrame()
    return pd.crosstab(df_eval["esperada"], df_eval["elegida"]).reset_index().rename(columns={"esperada": "esperada \\ elegida"})


def tabla_fallos(df_eval):
    if df_eval is None or not len(df_eval):
        return pd.DataFrame()
    return df_eval[~df_eval["acierto"]][["texto", "esperada", "elegida", "fallback"]].drop_duplicates().reset_index(drop=True)


def tabla_errores(ev):
    return m.errores(ev) if len(ev) else pd.DataFrame(columns=["origen", "tipo", "n"])


def tabla_etapas(ev):
    return m.latencia_por_etapa(ev) if len(ev) else pd.DataFrame()


def tabla_lentas(ev):
    return m.mas_lentas(ev) if len(ev) else pd.DataFrame()


def tabla_fallbacks(ev):
    """Cada fallback con su causa (si se registro). Sirve para defender el fallback."""
    if not len(ev):
        return pd.DataFrame()
    p = ev[(ev["evento"] == "planificador") & (ev["fallback"].fillna(False).astype(bool))].copy()
    if not len(p):
        return pd.DataFrame(columns=["ts", "trace_id", "estrategia_elegida", "causa_fallback"])
    if "causa_fallback" not in p:
        p["causa_fallback"] = "no registrada en esta fuente"
    p["causa_fallback"] = p["causa_fallback"].fillna("no registrada")
    return p[["ts", "trace_id", "estrategia_elegida", "causa_fallback"]].reset_index(drop=True)


def html_seguridad(ev, resumen):
    items = []
    if resumen:
        items.append(("Guardrails evaluados (EP3)", f"{resumen.get('guardrails_correctos', '-')}/{resumen.get('guardrails_total', '-')} correctos"))
    if len(ev):
        bl = ev[ev["evento"] == "bloqueo_seguridad"]
        items.append(("Solicitudes bloqueadas", str(len(bl))))
        if len(bl) and "motivo" in bl:
            for motivo, n in bl["motivo"].value_counts().items():
                items.append((f"Motivo: {motivo}", str(int(n))))
        sol = ev[ev["evento"] == "solicitud"]
        if "pii_enmascarada" in sol:
            items.append(("Datos personales enmascarados en logs", str(int(sol["pii_enmascarada"].fillna(0).sum()))))
    if not items:
        return "<div class='vacio'>Sin eventos de seguridad.</div>"
    return "<div class='kpi-grid'>" + "".join(
        f"<div class='kpi'><div class='kpi-v'>{v}</div><div class='kpi-n'>{n}</div></div>" for n, v in items) + "</div>"


def ids_trazas(ev):
    if not len(ev):
        return []
    r = ev[ev["evento"] == "respuesta"].sort_values("ts", ascending=False)
    return list(dict.fromkeys(r["trace_id"].tolist()))[:60]


def traza(ev, trace_id):
    if not len(ev) or not trace_id:
        return pd.DataFrame()
    t = m.traza(ev, trace_id).copy()
    cols = [c for c in ("ts", "evento", "etapa", "estrategia_elegida", "modelo", "proveedor", "duracion_s", "ok",
                        "motivo", "error") if c in t]
    t["ts"] = t["ts"].dt.strftime("%H:%M:%S.%f").str[:-3]
    return t[cols].reset_index(drop=True)


def generar_pdf_informe(fuente):
    """Genera el informe de observabilidad en PDF (Arial) y devuelve su ruta."""
    from . import informes
    ev, df_eval, resumen = cargar(fuente)
    smart = [[n, h, mt, pl, e] for n, h, mt, pl, e, _ in kpi_smart(ev, df_eval)]
    gen = [[str(a), str(b)] for a, b in kpis_generales(ev)]
    cal = ([[c, f"{v:.0%}"] for c, v in df_eval.groupby("categoria")["acierto"].mean().items()]
           if df_eval is not None and len(df_eval) else [])
    et = tabla_etapas(ev)
    lat = [[r.etapa, str(int(r.n)), f"{r.media_s:.3f}", f"{r.max_s:.3f}"] for r in et.itertuples()] if len(et) else []
    er = tabla_errores(ev)
    errs = [[r.origen, r.tipo, str(int(r.n))] for r in er.itertuples()] if len(er) else []
    seg = []
    if resumen:
        seg.append(["Guardrails evaluados correctos", f"{resumen.get('guardrails_correctos')}/{resumen.get('guardrails_total')}"])
    if len(ev):
        seg.append(["Solicitudes bloqueadas", str(int((ev['evento'] == 'bloqueo_seguridad').sum()))])
    tmp = []
    for nombre, fn, arg in (("lat", fig_latencia_etapa, ev), ("prec", fig_precision, df_eval)):
        f = fn(arg)
        ruta = str(SALIDAS / f"_g_{nombre}.png")
        f.savefig(ruta, dpi=140, facecolor=f.get_facecolor())
        plt.close(f)
        tmp.append(ruta)
    salida = str(SALIDAS / f"informe_observabilidad_{datetime.now():%Y%m%d_%H%M%S}.pdf")
    informes.generar_informe_observabilidad(salida, fuente, smart, gen, cal, lat, errs, seg, graficos=tmp)
    for t in tmp:
        try:
            os.remove(t)
        except OSError:
            pass
    return salida
