#!/bin/bash
# Slim Open WebUI. The license requires the Open WebUI name and logo
# to stay in place. Do not start a private ollama; the system service
# is on 127.0.0.1:11434.
set -euo pipefail

export DATA_DIR="${DATA_DIR:-/var/lib/open-webui}"
export ENV="${ENV:-prod}"
export USE_SLIM_DOCKER="${USE_SLIM_DOCKER:-true}"
export OLLAMA_BASE_URL="${OLLAMA_BASE_URL:-http://127.0.0.1:11434}"
export HOST="${HOST:-127.0.0.1}"
export PORT="${PORT:-8080}"
export MONTY_BIN="${MONTY_BIN:-/usr/libexec/open-webui/monty}"

install -d -m 0700 "$DATA_DIR"
chmod 0700 "$DATA_DIR"
KEY_FILE="${WEBUI_SECRET_KEY_FILE:-$DATA_DIR/.webui_secret_key}"
if [[ -z "${WEBUI_SECRET_KEY:-}" && -z "${WEBUI_JWT_SECRET_KEY:-}" ]]; then
	if [[ ! -s "$KEY_FILE" ]]; then
		python -c 'import secrets; print(secrets.token_urlsafe(32), end="")' > "$KEY_FILE"
		chmod 0600 "$KEY_FILE"
	fi
	WEBUI_SECRET_KEY="$(python -c 'import pathlib,sys; print(pathlib.Path(sys.argv[1]).read_text().strip(), end="")' "$KEY_FILE")"
fi
export WEBUI_SECRET_KEY

cd /usr/lib/open-webui/backend
exec /usr/bin/python -m uvicorn open_webui.main:app \
	--host "$HOST" \
	--port "$PORT" \
	--proxy-headers \
	--forwarded-allow-ips "${FORWARDED_ALLOW_IPS:-127.0.0.1}"
