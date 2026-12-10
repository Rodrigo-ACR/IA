# My Academy

Asistente de investigacion academica (RAG, planificador, memoria, observabilidad) con panel de administrador.

## Ejecutar en tu PC
1. `pip install -r requirements.txt`
2. Abre el archivo `.env` y pega el valor de cada clave (al menos GROQ_API_KEY y GEMINI_API_KEY).
3. `python app.py`  (se abre en http://127.0.0.1:7860)

Sin claves funciona en modo demo (respuestas de ejemplo) para probar la interfaz.

## Google Drive
- En Colab: boton "Conectar Google Drive" y aceptar el permiso.
- En tu PC: crea un cliente OAuth de escritorio en Google Cloud, descarga `credentials.json` a esta carpeta y usa el boton.
Se crea `My Academy/Fichas de Lectura/AAAA-MM` e `Informes de Observabilidad`.

## Seguridad del prompt
Normalizacion de entrada, patrones de extraccion, filtro de salida con marca secreta y comparacion de fragmentos,
y neutralizacion de ordenes escondidas en PDFs. Prueba: boton del panel o `python -m my_academy.pruebas_seguridad`.

## Respaldo de LLM
Groq (2 modelos) -> Mistral -> GitHub Models, segun las claves que tengas. Fallback del planificador: si falla,
usa memoria si hay historial; la causa queda registrada.

## Docker
1. Llena el archivo `.env` con tus claves.
2. `docker compose up --build`
3. Abre http://localhost:7860

Los PDF quedan en `salidas/` y los registros en `logs/` de tu carpeta (no se pierden al apagar el contenedor).
Detener: `docker compose down`.

Nota sobre Google Drive: dentro de Docker el inicio de sesion de escritorio (credentials.json) no puede abrir el
navegador. Para Drive usa Google Colab, o ejecuta `python app.py` directo en tu PC.
