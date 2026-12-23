# https://github.com/casey/just
set dotenv-load
set shell := ["powershell.exe", "-NoLogo", "-Command"]

image := "stt_ukrainian_api"
container := "stt_ukrainian_api"
# the container of the gradio app and its network, see the justfile of stt_ukrainian_docker
gradio := "stt_ukrainian_gradio"
network := "stt_ukrainian"
port := env("UVICORN_PORT", "8000")

# Install the dependencies and the development tools into .venv
install:
    uv sync --all-groups

# Update the dependencies in uv.lock to the newest versions and install them
upgrade:
    uv sync --all-groups --upgrade

# Format the code and fix the lint findings that ruff can fix
lint:
    uv run ruff format .; if ($LASTEXITCODE) { exit $LASTEXITCODE }; uv run ruff check --fix .

# Run all pre-commit hooks on all files
pre:
    uv run pre-commit run --all-files

# Update the hook versions in .pre-commit-config.yaml
pre-update:
    uv run pre-commit autoupdate

# Run the tests that need no running app
test *ARGS:
    uv run python -m pytest --ignore=test/test_transcription.py {{ARGS}}

# Send the test recording to the API on UVICORN_PORT and compare the text
test-live:
    uv run python -m pytest test/test_transcription.py

# Start the API without a container. It uses the gradio app on GRADIO
[env("UVICORN_HOST", "127.0.0.1")]
serve GRADIO="http://127.0.0.1:7860":
    $env:GRADIO_URL = '{{GRADIO}}'; $env:UVICORN_PORT = '{{port}}'; uv run python -m app

# Build the image with wslc. Each build takes the newest uv image
build:
    wslc build --pull -t {{image}} .

# Start the API in the background. Start the gradio app first with "just run" in stt_ukrainian_docker
run: _network
    wslc run -d --name {{container}} --network {{network}} \
        -e GRADIO_URL=http://{{gradio}}:7860 -e UVICORN_PORT=8000 -p {{port}}:8000 {{image}}

_network:
    if ((wslc network list --format json | ConvertFrom-Json).Name -notcontains '{{network}}') { wslc network create {{network}} | Out-Null }

# Stop and remove the container
stop:
    wslc rm -f {{container}}

# Build the image and start it again
restart: build stop run

# Follow the log of the running container
logs:
    wslc logs -f {{container}}

# A shell inside the running container
shell:
    wslc exec -it {{container}} sh

# Print the text of the sound file FILE. Example: just transcribe test/test_audio.mp3
transcribe $FILE:
    [Console]::OutputEncoding = [Text.Encoding]::UTF8; \
    curl.exe -sS --fail-with-body -F "file=@$env:FILE" -F response_format=text http://127.0.0.1:{{port}}/v1/audio/transcriptions

# Show available commands
help:
    @just --list
