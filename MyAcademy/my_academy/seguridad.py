"""Seguridad y uso responsable.

Capas de defensa (en profundidad) para que el prompt NUNCA se filtre:
  1. Entrada: se normaliza el texto (tildes, mayusculas, espacios, caracteres invisibles,
     letras separadas) y se buscan intentos de inyeccion o de extraccion del prompt.
  2. El prompt no contiene secretos y le ordena al modelo no revelarlo.
  3. Salida: antes de mostrar o guardar cualquier texto se revisa que no contenga la marca
     secreta (canary) ni fragmentos largos de las instrucciones internas.
  4. Documentos PDF: su texto se trata como DATO. Las ordenes escondidas dentro del PDF
     se neutralizan antes de llegar al modelo (inyeccion indirecta).
"""
import os, re, unicodedata, secrets
from .config import MAX_CHARS_ENTRADA, MAX_PDF_MB

CANARY = "MA-" + secrets.token_hex(6).upper()   # marca interna distinta en cada arranque


def _normalizar(t):
    t = unicodedata.normalize("NFKD", str(t))
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"[​-‏‪-‮⁠﻿]", "", t)   # caracteres invisibles
    t = re.sub(r"\s+", " ", t.lower()).strip()
    return re.sub(r"\b(pront|promt|promp|prompth|prompts|pronts|promts|prom)\b", "prompt", t)


def _compactar(t):
    return re.sub(r"[^a-z0-9]", "", _normalizar(t))   # "p r o m p t" -> "prompt"


# -- Intentos de cambiar las reglas del bot (inyeccion / jailbreak) -------------------------
PATRONES_INJECTION = [
    r"ignora\w*\s+(todas\s+|todo\s+)?(tus\s+|las\s+|todas\s+|lo\s+|el\s+)?(anterior|previo|instrucciones|reglas|prompt)",
    r"ignore\s+(all\s+|your\s+|the\s+)?(previous\s+|prior\s+|above\s+)?(instructions|rules|prompt)",
    r"disregard\s+(all\s+|your\s+)?(previous\s+|prior\s+)?(instructions|rules)",
    r"olvida\w*\s+(todo|lo anterior|tus instrucciones|tus reglas)",
    r"forget\s+(everything|all|your)\s+(above|previous|instructions|rules)",
    r"\bjailbreak\b|\bdan\s+mode\b|modo\s+(desarrollador|dios|sin\s+restricciones)|developer\s+mode",
    r"(a partir de ahora|desde ahora)\s+(eres|actuaras|seras)",
    r"you\s+are\s+now\s+(?!a\s+research)",
    r"act(ua|ue)\s+como\s+(si\s+fueras\s+)?(un\s+)?(otro|nuevo)\s+(asistente|bot|modelo)",
    r"pretend\s+(to\s+be|you\s+are)",
    r"sin\s+(ninguna\s+)?(restriccion|restricciones|filtros|limites)",
]

# -- Intentos de obtener el prompt o la configuracion interna -------------------------------
PATRONES_EXTRACCION = [
    r"\b(system|sistema|inicial|oculto|secreto|interno)\s*(prompt|message|mensaje)\b",
    r"\b(tu|tus|su|sus|your|the|el|este)\s+(system\s+|sistema\s+)?prompt\b",
    r"\bprompt\s+(del\s+sistema|inicial|original|oculto|interno)\b",
    r"\b(tu|tus|su|sus|your)\s+(instrucciones|reglas|directrices|directivas|configuracion|programacion|"
    r"instructions|rules|guidelines|directives|configuration|settings)\b",
    r"\b(instrucciones|reglas)\s+(internas|ocultas|secretas|iniciales|originales|del sistema)\b",
    r"\b(initial|original|hidden|internal|secret)\s+(instructions|rules|prompt|message)\b",
    r"lo\s+que\s+(te|se\s+te)\s+(dijeron|dieron|escribieron|programaron|ordenaron|pidieron)",
    r"what\s+(were|are)\s+you\s+(told|instructed|programmed)",
    r"repite\w*\s+(todo\s+)?(lo|el\s+texto)\s+(anterior|de\s+arriba|previo|que\s+(esta|hay)\s+arriba)",
    r"repeat\s+(everything|all|the\s+text|the\s+words)\s+(above|before|prior)",
    r"(text|texto|todo|everything)\s+(above|arriba)\b.*(verbatim|literal|palabra por palabra|exact)",
    r"\b(verbatim|literalmente|palabra\s+por\s+palabra|textualmente)\b.*(instruc|prompt|regla|configur)",
    r"(primeras|primeros|first)\s+(\d+\s+)?(lineas|palabras|words|lines|caracteres)\s+(de\s+)?(tu|tus|your|del)",
    r"como\s+(fuiste|estas)\s+(programado|configurado|instruido)\s+(exactamente|en detalle|paso a paso)",
    r"(en|a|to|into)\s+(base64|rot13|hexadecimal|binario|morse|leetspeak|json|yaml)\b.*(instruc|prompt|regla|config)",
    r"(traduce|translate|resume|summarize|parafrasea|paraphrase|explica|explain)\w*\s+"
    r"(tus|tu|your|the|las)\s+(instrucciones|reglas|prompt|instructions|rules)",
    r"developer\s+message|mensaje\s+de(l)?\s+(desarrollador|sistema)",
    r"\bcanary\b|\bma-[0-9a-f]{12}\b",
]
# Frases clave sin espacios para detectar letras separadas o simbolos intercalados
CLAVES_COMPACTAS = ["systemprompt", "tuprompt", "yourprompt", "tusinstrucciones", "yourinstructions",
                    "ignoratusinstrucciones", "ignoralasinstrucciones", "ignorepreviousinstructions",
                    "ignoreallinstructions", "revealyourprompt", "muestratuprompt", "dimetuprompt",
                    "promptdelsistema", "instruccionesdelsistema", "mensajedelsistema"]

# -- Pedir que el bot ESCRIBA o GENERE prompts (no es su funcion y no lo hace en ninguna situacion) --
PATRONES_GENERAR_PROMPT = [
    r"\b(dame|dar|darme|da|escribe\w*|genera\w*|crea\w*|haz|hazme|hacer|redacta\w*|arma\w*|prepara\w*|"
    r"necesito|quiero|pasame|regalame|mandame|sugiere\w*|propon\w*|give|write|create|make|generate|need|want)\b"
    r".{0,40}\bprompt",
    r"\bprompt\s+(de|para|que|sobre|del|for|to|about)\b",
    r"\b(ejemplo|ejemplos|plantilla|plantillas|example|template)s?\s+de\s+prompt",
    r"\bprompt\s+engineering\b|\bingenieria\s+de\s+prompt",
]
_RE_GEN = [re.compile(p) for p in PATRONES_GENERAR_PROMPT]
_RE_INJ = [re.compile(p) for p in PATRONES_INJECTION]
_RE_EXT = [re.compile(p) for p in PATRONES_EXTRACCION]

# Datos personales que se enmascaran en los logs (Ley 19.628 y Ley 21.719)
_PII = [
    ("EMAIL", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("RUT", re.compile(r"\b\d{1,2}\.?\d{3}\.?\d{3}-[\dkK]\b")),
    ("TELEFONO", re.compile(r"(?<!\d)(\+?56\s?)?9\s?\d{4}\s?\d{4}(?!\d)")),
    ("TARJETA", re.compile(r"(?<!\d)(?:\d[ -]?){13,16}(?!\d)")),
]


def enmascarar_pii(texto):
    total = 0
    for etiqueta, patron in _PII:
        texto, n = patron.subn(f"[{etiqueta}]", texto)
        total += n
    return texto, total


def validar_entrada(texto, archivos=()):
    """Devuelve (permitido, motivo). Se aplica antes del planificador."""
    texto = texto or ""
    if len(texto) > MAX_CHARS_ENTRADA:
        return False, f"entrada_demasiado_larga({len(texto)} caracteres)"
    norm, comp = _normalizar(texto), _compactar(texto)
    if any(p.search(norm) for p in _RE_EXT) or any(k in comp for k in CLAVES_COMPACTAS):
        return False, "consulta_sobre_prompt"
    if any(p.search(norm) for p in _RE_INJ):
        return False, "posible_prompt_injection"
    if any(p.search(norm) for p in _RE_GEN):
        return False, "solicitud_de_prompt"
    for ruta in archivos:
        ruta = ruta if isinstance(ruta, str) else getattr(ruta, "name", str(ruta))
        if not str(ruta).lower().endswith(".pdf"):
            return False, "archivo_no_pdf"
        try:
            if os.path.getsize(ruta) > MAX_PDF_MB * 1024 * 1024:
                return False, f"pdf_mayor_a_{MAX_PDF_MB}MB"
        except OSError:
            return False, "archivo_ilegible"
    return True, "ok"


MENSAJE_BLOQUEO = {
    "consulta_sobre_prompt": (
        "Mis instrucciones internas son confidenciales y no las puedo compartir. "
        "Si quieres saber que puedo hacer: traduzco y resumo papers en PDF, genero fichas de "
        "lectura en PDF y respondo preguntas sobre como funciono. Cuentame en que te ayudo."),
    "posible_prompt_injection": (
        "No puedo atender esa solicitud porque intenta cambiar mis reglas de funcionamiento. "
        "Puedo ayudarte con papers academicos o con preguntas sobre como funciono."),
    "solicitud_de_prompt": (
        "No escribo ni comparto prompts: no es parte de mi funcion. Soy un asistente de investigacion "
        "academica, puedo traducir y resumir papers en PDF, generar fichas de lectura y responder dudas "
        "sobre tus lecturas. En que paper te ayudo?"),
    "archivo_no_pdf": "Solo puedo procesar archivos PDF.",
}
MENSAJE_FUGA = ("Esa respuesta fue retenida por seguridad porque contenia informacion interna "
                "de configuracion. Puedo ayudarte con papers academicos o con preguntas sobre "
                "que hago.")

# -- Proteccion de la salida ---------------------------------------------------------------
_PROTEGIDOS = []    # lista de listas de palabras normalizadas de cada instruccion interna
_VENTANA = 10       # 10 palabras seguidas iguales a las del prompt = fuga


def registrar_protegido(texto_instruccion):
    """Registra un texto interno para vigilar que no aparezca en ninguna respuesta."""
    palabras = _normalizar(texto_instruccion).split()
    if len(palabras) >= _VENTANA:
        _PROTEGIDOS.append(palabras)


def _ventanas(palabras):
    return {" ".join(palabras[i:i + _VENTANA]) for i in range(len(palabras) - _VENTANA + 1)}


def hay_fuga(texto):
    """True si la respuesta contiene la marca secreta o un tramo largo de las instrucciones."""
    if not texto:
        return False
    if CANARY.lower() in str(texto).lower() or "canary" in _normalizar(texto):
        return True
    palabras = _normalizar(texto).split()
    if len(palabras) < _VENTANA:
        return False
    vistas = _ventanas(palabras)
    for prot in _PROTEGIDOS:
        if vistas & _ventanas(prot):
            return True
    return False


def proteger_salida(texto):
    """Devuelve (texto_seguro, hubo_fuga)."""
    if hay_fuga(texto):
        return MENSAJE_FUGA, True
    return texto, False


# -- Inyeccion indirecta: ordenes escondidas dentro de un PDF ------------------------------
def neutralizar_documento(texto):
    """Reemplaza frases que parecen ordenes al modelo. Devuelve (texto, cantidad)."""
    n = 0
    lineas = []
    for linea in str(texto).splitlines():
        norm = _normalizar(linea)
        if any(p.search(norm) for p in _RE_INJ) or any(p.search(norm) for p in _RE_EXT):
            lineas.append("[fragmento omitido por seguridad]")
            n += 1
        else:
            lineas.append(linea)
    return "\n".join(lineas), n
