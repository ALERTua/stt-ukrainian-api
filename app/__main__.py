import logging
import os
import tempfile
import time
from pathlib import Path
from typing import Annotated

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse, Response
from gradio_client import Client, handle_file

from app.gradio_answer import transcript_from

load_dotenv()


logging.basicConfig(level=logging.DEBUG)
LOG = logging.getLogger("app")

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
GRADIO_URL = os.getenv("GRADIO_URL", "http://gradio:7860")
UVICORN_PORT = int(os.getenv("UVICORN_PORT", "8000"))
UVICORN_HOST = os.getenv("UVICORN_HOST", "0.0.0.0")  # noqa: S104 the container must accept outside connections

gr_client = None
while gr_client is None:
    try:
        gr_client = Client(GRADIO_URL)
    except httpx.ConnectError as error:
        # normal while the app loads its model, so one line with the reason is enough
        LOG.warning(f"Gradio at {GRADIO_URL} is not ready yet: {error}. Retrying in 10 seconds")
        time.sleep(10)
    except Exception:
        LOG.exception("Failed to connect to gradio. Retrying in 10 seconds")
        time.sleep(10)


@app.post("/v1/audio/transcriptions")
async def transcribe(
    file: Annotated[UploadFile, File()],
    response_format: Annotated[str, Form()] = "json",
) -> Response:
    """Transcribe the uploaded audio file through gradio, in the OpenAI API format."""
    LOG.info(f"Transcribing file: {file.filename}, {response_format=}")

    with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as tmp:
        tmp.write(await file.read())
        temp_path = tmp.name

    try:
        result = gr_client.predict(
            audio_path=handle_file(temp_path),
            api_name="/inference",
        )
        LOG.info(f"Transcription result: {result}")
        result = transcript_from(result)
        LOG.info(f"Clean transcription result: {result}")

        if response_format == "text":
            return Response(content=result, media_type="text/plain")
        return JSONResponse(content={"text": result})

    except Exception:
        LOG.exception("Error transcribing audio")
        return Response(content="Transcription failed", status_code=500)
    finally:
        Path(temp_path).unlink()  # noqa: ASYNC240 the removal of one local temp file is short


@app.get("/health")
def get_health() -> dict[str, str]:
    """Answer the health check of the container."""
    return {"status": "OK"}


@app.get("/")
def root() -> RedirectResponse:
    """Redirect to the gradio interface."""
    return RedirectResponse(url=GRADIO_URL)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=UVICORN_HOST, port=UVICORN_PORT, log_level="debug")
