#!/usr/bin/env bash
set -euo pipefail

# CIRVALT ONE preview: local static server exposed by a temporary Cloudflare
# Quick Tunnel. The URL changes on each run and exists only while this process
# stays open. No Cloudflare account or credentials are used.

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SITE_DIR="$ROOT_DIR"
PORT="${CIRVALT_ONE_PORT:-8787}"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Erro: python3 é necessário." >&2
  exit 1
fi
if ! command -v cloudflared >/dev/null 2>&1; then
  echo "Erro: cloudflared não está instalado. Instale o binário oficial do Cloudflare e rode novamente." >&2
  exit 1
fi
if [[ ! -f "$SITE_DIR/index.html" ]]; then
  echo "Erro: index.html não foi encontrado ao lado do script." >&2
  exit 1
fi

cleanup() {
  [[ -z "${SERVER_PID:-}" ]] || kill "$SERVER_PID" 2>/dev/null || true
  [[ -z "${TUNNEL_PID:-}" ]] || kill "$TUNNEL_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$SITE_DIR" &
SERVER_PID=$!
cloudflared tunnel --no-autoupdate --protocol http2 --url "http://127.0.0.1:$PORT" 2>&1 &
TUNNEL_PID=$!

echo "CIRVALT ONE está iniciando. Aguarde o endereço https://*.trycloudflare.com abaixo."
echo "Mantenha este terminal aberto; Ctrl+C encerra a hospedagem temporária."
wait "$TUNNEL_PID"
