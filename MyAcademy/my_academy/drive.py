"""Integracion con Google Drive.

Al conectar (y dar permiso), se crea la carpeta "My Academy" y dentro subcarpetas para separar los PDF:
    My Academy/
        Fichas de Lectura/<AAAA-MM>/
        Informes de Observabilidad/

Permiso minimo (drive.file): la app solo ve los archivos y carpetas que ella misma crea.
  - En Google Colab: usa google.colab.auth (aparece la ventana de permiso).
  - En tu PC: necesita el archivo credentials.json (cliente OAuth de escritorio) en la carpeta del proyecto.
"""
import os, json, glob
from datetime import datetime
from .config import RAIZ, SALIDAS

REGISTRO_SUBIDOS = SALIDAS / ".subidos_drive.json"


def _leer_subidos():
    try:
        return json.loads(REGISTRO_SUBIDOS.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _marcar_subido(ruta, enlace):
    d = _leer_subidos()
    d[os.path.basename(ruta)] = enlace
    try:
        REGISTRO_SUBIDOS.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass

SCOPES = ["https://www.googleapis.com/auth/drive.file"]
NOMBRE_RAIZ = "My Academy"
SUB_FICHAS = "Fichas de Lectura"
SUB_INFORMES = "Informes de Observabilidad"
MIME_CARPETA = "application/vnd.google-apps.folder"


def _q(nombre):
    return nombre.replace("\\", "\\\\").replace("'", "\\'")


class DriveMyAcademy:
    def __init__(self):
        self.servicio = None
        self.raiz_id = None
        self._cache = {}
        self.mensaje = "Drive no conectado."

    @property
    def conectado(self):
        return self.servicio is not None

    # -- conexion -----------------------------------------------------------------------
    def conectar(self, permitir_navegador=True):
        """Pide permiso y prepara la carpeta My Academy. Devuelve un texto para mostrar."""
        try:
            self.servicio = self._servicio(permitir_navegador)
            self.raiz_id = self._asegurar_carpeta(NOMBRE_RAIZ)
            self._asegurar_carpeta(SUB_FICHAS, self.raiz_id)
            self._asegurar_carpeta(SUB_INFORMES, self.raiz_id)
            self.mensaje = f"Conectado. Carpeta '{NOMBRE_RAIZ}' lista en tu Google Drive."
            n, fallos = self.subir_pendientes()
            if n:
                self.mensaje += f" Se subieron {n} PDF pendientes."
            if fallos:
                self.mensaje += f" {fallos} no se pudieron subir."
        except Exception as e:
            self.servicio = None
            self.mensaje = f"No se pudo conectar a Drive ({type(e).__name__}): {str(e)[:160]}"
        return self.mensaje

    def conectar_si_hay_token(self):
        """Al iniciar: si ya se dio permiso antes (token.json), se conecta sola, sin abrir el navegador."""
        if (RAIZ / "token.json").exists():
            self.conectar(permitir_navegador=False)
            print("[Drive]", self.mensaje)

    def _servicio(self, permitir_navegador=True):
        from googleapiclient.discovery import build
        try:                                           # Google Colab
            from google.colab import auth
            auth.authenticate_user()
            return build("drive", "v3", cache_discovery=False)
        except ImportError:
            pass
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
        from google_auth_oauthlib.flow import InstalledAppFlow
        token, cred = RAIZ / "token.json", RAIZ / "credentials.json"
        creds = Credentials.from_authorized_user_file(str(token), SCOPES) if token.exists() else None
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not permitir_navegador:
                    raise PermissionError("el permiso guardado vencio; pulsa Conectar Google Drive")
                if not cred.exists():
                    raise FileNotFoundError("falta credentials.json (ver README, seccion Google Drive)")
                if os.path.exists("/.dockerenv"):
                    raise RuntimeError("dentro de Docker no se puede abrir el navegador: conecta una vez con "
                                       "'python app.py' en tu PC (crea token.json) y luego vuelve a Docker")
                creds = InstalledAppFlow.from_client_secrets_file(str(cred), SCOPES).run_local_server(port=0)
            try:
                token.write_text(creds.to_json(), encoding="utf-8")
            except OSError:
                pass
        return build("drive", "v3", credentials=creds, cache_discovery=False)

    # -- carpetas -----------------------------------------------------------------------
    def _asegurar_carpeta(self, nombre, padre=None):
        """Busca la carpeta; si no existe la crea. Devuelve su id (sin duplicar)."""
        clave = (nombre, padre)
        if clave in self._cache:
            return self._cache[clave]
        q = f"name='{_q(nombre)}' and mimeType='{MIME_CARPETA}' and trashed=false"
        q += f" and '{padre}' in parents" if padre else " and 'root' in parents"
        res = self.servicio.files().list(q=q, fields="files(id,name)", pageSize=1, spaces="drive").execute()
        if res.get("files"):
            fid = res["files"][0]["id"]
        else:
            meta = {"name": nombre, "mimeType": MIME_CARPETA}
            if padre:
                meta["parents"] = [padre]
            fid = self.servicio.files().create(body=meta, fields="id").execute()["id"]
        self._cache[clave] = fid
        return fid

    def _subir(self, ruta, carpeta_id):
        from googleapiclient.http import MediaFileUpload
        meta = {"name": os.path.basename(ruta), "parents": [carpeta_id]}
        media = MediaFileUpload(ruta, mimetype="application/pdf", resumable=False)
        r = self.servicio.files().create(body=meta, media_body=media, fields="id,webViewLink").execute()
        return r.get("webViewLink") or f"https://drive.google.com/file/d/{r['id']}/view"

    def subir_ficha(self, ruta):
        fecha = datetime.fromtimestamp(os.path.getmtime(ruta)) if os.path.exists(ruta) else datetime.now()
        mes = self._asegurar_carpeta(fecha.strftime("%Y-%m"), self._asegurar_carpeta(SUB_FICHAS, self.raiz_id))
        enlace = self._subir(ruta, mes)
        _marcar_subido(ruta, enlace)
        return enlace

    def subir_informe(self, ruta):
        enlace = self._subir(ruta, self._asegurar_carpeta(SUB_INFORMES, self.raiz_id))
        _marcar_subido(ruta, enlace)
        return enlace

    def subir_pendientes(self):
        """Sube los PDF de salidas/ que aun no estan en Drive (por ejemplo, los creados sin conexion)."""
        if not self.conectado:
            return 0, 0
        ya = _leer_subidos()
        n = fallos = 0
        for ruta in sorted(glob.glob(str(SALIDAS / "*.pdf"))):
            nombre = os.path.basename(ruta)
            if nombre in ya or nombre.startswith("_"):
                continue
            try:
                (self.subir_informe if nombre.startswith("informe_") else self.subir_ficha)(ruta)
                n += 1
            except Exception as e:
                fallos += 1
                print("[Drive] no se pudo subir", nombre, type(e).__name__)
        return n, fallos

    def enlace_carpeta(self):
        return f"https://drive.google.com/drive/folders/{self.raiz_id}" if self.raiz_id else None


DRIVE = DriveMyAcademy()
