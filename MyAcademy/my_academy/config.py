"""Configuracion central. Las claves se leen del archivo .env (o de los Secrets de Colab).
Nunca se escriben claves en el codigo."""
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LOG_DIR = RAIZ / "logs"
SALIDAS = RAIZ / "salidas"
DATOS_EP3 = RAIZ / "datos_ep3"
ASSETS = RAIZ / "assets"
for _d in (LOG_DIR, SALIDAS):
    _d.mkdir(exist_ok=True)

NOMBRES_CLAVES = ["GEMINI_API_KEY", "GITHUB_TOKEN", "GOOGLE_API_KEY", "GROQ_API_KEY",
                  "LANGSMITH_API_KEY", "LLM_API_KEY", "MISTRAL_API_KEY"]


def _cargar_env():
    ruta = RAIZ / ".env"
    if not ruta.exists():
        return
    try:
        from dotenv import load_dotenv
        load_dotenv(ruta, override=False)
        return
    except ImportError:
        pass
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        k, v = linea.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_cargar_env()


def clave(*nombres):
    """Devuelve la primera clave definida (entorno, .env o Secrets de Colab). None si no hay."""
    for n in nombres:
        v = (os.environ.get(n) or "").strip()
        if v:
            return v
    try:  # Colab
        from google.colab import userdata
        for n in nombres:
            try:
                v = userdata.get(n)
                if v:
                    return v
            except Exception:
                continue
    except Exception:
        pass
    return None


# Cadena de proveedores de LLM: si uno falla (429, 404, caida) se pasa al siguiente.
PROVEEDORES = [
    {"nombre": "groq", "base_url": "https://api.groq.com/openai/v1",
     "claves": ("GROQ_API_KEY", "LLM_API_KEY"),
     "modelos": [os.environ.get("LLM_MODEL", "openai/gpt-oss-120b"),
                 os.environ.get("LLM_MODEL_FALLBACK", "llama-3.3-70b-versatile")]},
    {"nombre": "mistral", "base_url": "https://api.mistral.ai/v1",
     "claves": ("MISTRAL_API_KEY",), "modelos": ["mistral-small-latest"]},
    {"nombre": "github", "base_url": "https://models.inference.ai.azure.com",
     "claves": ("GITHUB_TOKEN",), "modelos": ["gpt-4o-mini"]},
]
EMBEDDING_MODEL = "models/gemini-embedding-001"

MAX_CHARS_ENTRADA = 2000
MAX_PDF_MB = 10
MAX_PAGINAS_PDF = 40
MAX_TURNOS_MEMORIA = 6

PRECIO_USD_POR_1M_ENTRADA = 0.15   # referenciales
PRECIO_USD_POR_1M_SALIDA = 0.60

METAS_KPI = {  # nombre: (meta, mayor_es_mejor, plazo)
    "Precision del planificador": (0.938, True, "11-dic-2026"),
    "Latencia p95 del planificador (s)": (0.50, False, "11-dic-2026"),
    "Tasa de fallback": (0.03, False, "11-dic-2026"),
}
