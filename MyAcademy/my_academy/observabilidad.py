"""Observabilidad y trazabilidad (EP3): eventos JSON Lines con trace_id por mensaje."""
import os, json, time, uuid, threading, contextvars, functools
from datetime import datetime
import psutil
from .config import LOG_DIR, PRECIO_USD_POR_1M_ENTRADA, PRECIO_USD_POR_1M_SALIDA

LOG_FILE = str(LOG_DIR / "agent_trace.jsonl")
_LOCK = threading.Lock()
_CTX = contextvars.ContextVar("ctx", default=None)
_PROC = psutil.Process(os.getpid())


def nuevo_trace():
    ctx = {"trace_id": uuid.uuid4().hex[:8], "estrategia": None, "fallback": False}
    _CTX.set(ctx)
    return ctx


def contexto():
    return _CTX.get()


def registrar(evento, **campos):
    """Escribe un evento. Nunca debe romper al agente."""
    ctx = _CTX.get() or {}
    fila = {"ts": datetime.now().isoformat(timespec="milliseconds"),
            "trace_id": ctx.get("trace_id", "-"), "evento": evento,
            "estrategia": ctx.get("estrategia"), **campos}
    try:
        with _LOCK, open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(fila, ensure_ascii=False) + "\n")
    except Exception as e:
        print("[observabilidad] no se pudo registrar:", type(e).__name__)


def observar(etapa):
    """Decorador: mide la duracion de una etapa y registra si termino bien o con error."""
    def deco(fn):
        @functools.wraps(fn)
        def envoltura(*a, **k):
            t0 = time.time()
            try:
                r = fn(*a, **k)
                registrar("etapa", etapa=etapa, duracion_s=round(time.time() - t0, 4), ok=True)
                return r
            except Exception as e:
                registrar("etapa", etapa=etapa, duracion_s=round(time.time() - t0, 4),
                          ok=False, error=type(e).__name__)
                raise
        return envoltura
    return deco


def costo_estimado_usd(t_in, t_out):
    return (t_in * PRECIO_USD_POR_1M_ENTRADA + t_out * PRECIO_USD_POR_1M_SALIDA) / 1_000_000


def memoria_mb():
    return round(_PROC.memory_info().rss / 1e6, 1)


def cpu_pct():
    return _PROC.cpu_percent(interval=None)
