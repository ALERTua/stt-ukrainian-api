[![Stand With Ukraine](https://raw.githubusercontent.com/vshymanskyy/StandWithUkraine/main/banner-direct-single.svg)](https://stand-with-ukraine.pp.ua)
[![Made in Ukraine](https://img.shields.io/badge/made_in-Ukraine-ffd700.svg?labelColor=0057b7)](https://stand-with-ukraine.pp.ua)
[![Stand With Ukraine](https://raw.githubusercontent.com/vshymanskyy/StandWithUkraine/main/badges/StandWithUkraine.svg)](https://stand-with-ukraine.pp.ua)
[![Russian Warship Go Fuck Yourself](https://raw.githubusercontent.com/vshymanskyy/StandWithUkraine/main/badges/RussianWarship.svg)](https://stand-with-ukraine.pp.ua)

# THIS PROJECT MOVED TO [HA-UKRAINIAN-STT](https://github.com/ALERTua/ha-ukrainian-stt)

> [!WARNING]
> THIS PROJECT IS ARCHIVED AND GETS NO MORE UPDATES. USE [HA-UKRAINIAN-STT](https://github.com/ALERTua/ha-ukrainian-stt) INSTEAD. READ THE [MIGRATION GUIDE](https://github.com/ALERTua/ha-ukrainian-stt/blob/main/docs/migrating-from-the-two-containers.md).
>
> The new server runs the same w2v-bert-v6 model. It replaces this container and the container of stt_ukrainian_docker with one container, and it keeps the same OpenAI API on port 8000. It also works with the Wyoming integration of Home Assistant.

Repository: [ALERTua/stt-ukrainian-api](https://github.com/ALERTua/stt-ukrainian-api)

GitHub Docker Registry: https://github.com/ALERTua/stt-ukrainian-api/pkgs/container/stt-ukrainian-api

Docker Hub: https://hub.docker.com/r/alertua/stt-ukrainian-api


## Description

Provides OpenAI STT API endpoints for the Docker image [ALERTua/stt_ukrainian_docker](https://github.com/ALERTua/stt_ukrainian_docker)

I didn't mean to make this as a full-fledged product. It's just a quick and dirty solution to get the model working with Home Assistant until a better option arrives.
By better option I mean a model of at least the same quality but in Wyoming-compatible format for easy Home Assistant usage.


### Docker-compose Environment Variables

- `GRADIO_URL`: URL of the `stt_ukrainian_docker` Gradio app from the `stt-ukrainian-api`'s perspective (default: http://gradio:7860)
- `UVICORN_PORT`: port for the OpenAI STT API (default: 8000)
- `UVICORN_HOST`: listen interface for the OpenAI STT API (default: 0.0.0.0)
- `GRADIO_PORT`: port for Gradio Web UI (default: 7860)
- `GRADIO_SERVER_NAME`: listen interface for the Gradio App (default: 0.0.0.0)
- `PUID`: user ID the API container runs as (default: 1000)
- `PGID`: group ID the API container runs as (default: 1000)
- `UV_OVERRIDE`: path INSIDE the gradio container to a file with package version overrides (e.g. PyTorch builds for older/newer GPUs). Put the file into the data volume (`./stt_ukrainian_data/user_requirements.txt` → `/data/user_requirements.txt`). Optional (default: None)
- `UV_EXTRA_INDEX_URL`: extra package index for the overrides above, e.g. https://download.pytorch.org/whl/cu126. Optional (default: None)
- `UV_CACHE_DIR`: uv download cache directory INSIDE the container. Defaults to `/data/uv_cache` in the gradio image (persistent, lives in the data volume). To share one uv cache between projects, bind a host directory over it in docker-compose.yml instead of changing this variable


### Deployment

The best way is to use the [docker-compose.yml](/docker-compose.yml)
Do not forget to create your `.env` from [.env.example](/.env.example)

Alternatively, you can run the container directly:

```bash
docker run -d \
  --name stt-ukrainian-api \
  -p 8000:8000 \
  -e GRADIO_URL=http://gradio:7860 \
  ghcr.io/alertua/stt-ukrainian-api:latest
```

You can also deploy the Gradio App the way you like and just point this application to it using the `GRADIO_URL` environment variable.


### Resources usage
- tag `latest` uses ~91 MiB of RAM


### Usage in Home Assistant

- Add https://github.com/fabio-garavini/ha-openai-whisper-stt-api integration to your Home Assistant instance.
- Provide it with the url to this container UVICORN forwarded port. Don't forget to end it with `/v1/audio/transcriptions`. E.g. `http://192.168.1.3:8000/v1/audio/transcriptions`
- Fill the model field with any text, as it does not matter.
- Fill the temperature field with any number, as it does not matter.
- Fill the prompt field with any text, as it does not matter.
- You can leave the API key empty, as the endpoint does not check for it.
- Choose your Speech-to-text provider in your `/config/voice-assistants/assistants` HA page.

![image](media/HA.png)


### Endpoints

#### Transcribe Audio

**Endpoint:** `POST /v1/audio/transcriptions`

This endpoint transcribes audio files to text.

**Example Request:**

```bash
#!/bin/bash
curl -X POST "http://127.0.0.1:8000/v1/audio/transcriptions" \
-H "Content-Type: multipart/form-data" \
-F "file=@audio.wav" \
-F "response_format=json"
```
```powershell
# powershell
$form = @{
    file = Get-Item -Path "audio.wav"
    response_format = "json"
}

Invoke-RestMethod -Uri 'http://127.0.0.1:8000/v1/audio/transcriptions' `
    -Method POST `
    -Form $form
```

#### Request Parameters

- **file** (file): The audio file to transcribe.
- **response_format** (string): The format of the response. Supported formats are `json` and `text`. Default is `json`.


Я готовий розширити це readme будь-якою корисною інформацією, лише [скажіть](https://github.com/ALERTua/stt-ukrainian-api/discussions/new/choose), чого вам не вистачає.
