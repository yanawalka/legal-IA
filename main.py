import logging
import os
import tempfile
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile
from markitdown import MarkItDown

from cleaner import clean_text

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

app = FastAPI(title="Document Processor")
md = MarkItDown()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/process")
async def process(file: UploadFile):
    filename = file.filename or "upload"
    log.info("Recibido archivo: %s (content-type: %s)", filename, file.content_type)

    contents = await file.read()
    log.info("Tamaño: %d bytes", len(contents))

    if not contents:
        raise HTTPException(status_code=400, detail="Empty file")

    suffix = Path(filename).suffix or ".bin"
    log.info("Extensión detectada: %s", suffix)

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(contents)
        tmp_path = tmp.name
    log.info("Archivo temporal: %s", tmp_path)

    try:
        log.info("Iniciando conversión con markitdown...")
        result = md.convert(tmp_path)
        raw_len = len(result.text_content or "")
        log.info("Conversión exitosa. Caracteres extraídos: %d", raw_len)

        text = clean_text(result.text_content or "")
        log.info("Texto limpio. Caracteres después de limpieza: %d", len(text))
    except Exception as exc:
        log.error("Error en conversión: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc))
    finally:
        os.unlink(tmp_path)
        log.info("Archivo temporal eliminado")

    if len(text) < 50:
        log.warning("Texto insuficiente (%d chars)", len(text))
        raise HTTPException(status_code=422, detail="El archivo no contiene texto suficiente para procesar.")

    log.info("Procesamiento completo. Enviando respuesta.")
    return {"text": text}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=int(os.getenv("PORT", 8000)), reload=True)
