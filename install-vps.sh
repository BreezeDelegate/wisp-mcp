#!/usr/bin/env bash
set -euo pipefail

repo="BreezeDelegate/wisp-mcp"
with_openai=0

usage() {
  cat <<USAGE
Usage: install-vps.sh [--with-openai]

Installs the latest Wisp MCP release on a Linux VPS, creates a dedicated
service account, stores Wisp credentials outside the repository, and runs
a live API check.

--with-openai  also install the official OpenAI tunnel-client and helper
USAGE
}

for arg in "$@"; do
  case "$arg" in
    --with-openai) with_openai=1 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $arg" >&2; usage >&2; exit 2 ;;
  esac
done

if [ "$(id -u)" -ne 0 ]; then
  echo "Run this installer as root, normally through sudo." >&2
  exit 1
fi

if ! { : </dev/tty; } 2>/dev/null; then
  echo "An interactive terminal is required for credential entry." >&2
  exit 1
fi

need_packages=()
tools=(curl python3)
[ "$with_openai" -eq 0 ] || tools+=(unzip)
for cmd in "${tools[@]}"; do
  command -v "$cmd" >/dev/null 2>&1 || need_packages+=("$cmd")
done

if [ ${#need_packages[@]} -gt 0 ]; then
  if command -v apt-get >/dev/null 2>&1; then
    apt-get update -qq
    DEBIAN_FRONTEND=noninteractive apt-get install -y -qq python3 python3-venv curl ca-certificates unzip
  else
    echo "Missing required tools: ${need_packages[*]}" >&2
    exit 1
  fi
fi

python3 - <<"PY"
import sys
if sys.version_info < (3, 11):
    raise SystemExit("Python 3.11 or newer is required. Use Debian 12, Ubuntu 24.04+, or another current distribution.")
PY

# Debian ships the venv module without ensurepip until python3-venv is installed.
if ! python3 -c 'import ensurepip' >/dev/null 2>&1; then
  if command -v apt-get >/dev/null 2>&1; then
    apt-get update -qq
    DEBIAN_FRONTEND=noninteractive apt-get install -y -qq python3-venv
  else
    echo "Python venv support is required." >&2
    exit 1
  fi
fi

read -r -p "WISP panel URL (for example https://panel.example.com): " panel </dev/tty
read -r -p "Default server ID (optional): " server_id </dev/tty
read -r -s -p "Wisp Client API token: " api_token </dev/tty
printf "\n" >/dev/tty

if [ -z "$panel" ] || [ -z "$api_token" ]; then
  echo "Panel URL and API token are required." >&2
  exit 1
fi

# The release page redirects to the latest tag. GitHub's API would refuse after 60 requests an hour.
latest_tag() {
  local url
  url=$(curl -fsSLI -o /dev/null -w "%{url_effective}" "https://github.com/$1/releases/latest")
  case "$url" in
    */releases/tag/*) printf "%s\n" "${url##*/}" ;;
    *) echo "Could not resolve the latest release of $1." >&2; return 1 ;;
  esac
}

tag=$(latest_tag "$repo")

tmp=$(mktemp -d)
venv=/opt/wisp-mcp/venv
new_config=/etc/wisp-mcp/config.env.new
finished=0
cleanup() {
  rm -rf "$tmp" "$new_config"
  # An update that fails must leave the previous version working.
  if [ "$finished" -eq 0 ] && [ -d "$venv.previous" ]; then
    rm -rf "$venv"
    mv "$venv.previous" "$venv"
    echo "The update failed. The previous version and its settings are still in place." >&2
  fi
  # A tunnel that is already running keeps the old files until it restarts.
  if [ "$finished" -eq 1 ] && command -v systemctl >/dev/null 2>&1; then
    systemctl try-restart wisp-mcp-openai-tunnel.service >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT
curl -fsSL "https://github.com/$repo/archive/refs/tags/$tag.tar.gz" -o "$tmp/source.tar.gz"
tar -xzf "$tmp/source.tar.gz" -C "$tmp"
source_dir=$(find "$tmp" -mindepth 1 -maxdepth 1 -type d -name "wisp-mcp-*" | head -n 1)
[ -n "$source_dir" ] || { echo "Release archive is invalid." >&2; exit 1; }

if ! id wisp-mcp >/dev/null 2>&1; then
  useradd --system --home-dir /var/lib/wisp-mcp --create-home --shell /usr/sbin/nologin wisp-mcp
fi

install -d -m 0755 /opt/wisp-mcp
rm -rf "$venv.previous"
if [ -f /etc/wisp-mcp/config.env ] && [ -d "$venv" ]; then
  mv "$venv" "$venv.previous"
else
  # Nothing here ever worked, such as after a first install with a wrong key.
  rm -rf "$venv"
fi
python3 -m venv "$venv"
"$venv/bin/python" -m pip install -q --upgrade pip
"$venv/bin/python" -m pip install -q "$source_dir"
chown -R root:wisp-mcp "$venv"
chmod -R g+rX "$venv"

install -d -m 0750 -o root -g wisp-mcp /etc/wisp-mcp

quote_env() {
  python3 -c "import json,sys; print(json.dumps(sys.stdin.read().rstrip(chr(10))))"
}

panel_q=$(printf "%s" "$panel" | quote_env)
token_q=$(printf "%s" "$api_token" | quote_env)
server_q=$(printf "%s" "$server_id" | quote_env)
cat > "$new_config" <<CFG
WISP_PANEL_URL=$panel_q
WISP_API_TOKEN=$token_q
WISP_SERVER_ID=$server_q
WISP_ALLOW_COMMANDS=false
WISP_ALLOW_FILE_WRITES=false
WISP_ALLOW_POWER=false
WISP_ALLOW_BACKUPS=false
WISP_ALLOW_DATABASES=false
WISP_ALLOW_SERVER_SETTINGS=false
WISP_ALLOW_DESTRUCTIVE=false
CFG
chown root:wisp-mcp "$new_config"
chmod 0640 "$new_config"

cat > /usr/local/bin/wisp-mcp-stdio <<"WRAP"
#!/usr/bin/env bash
set -euo pipefail
export WISP_CONFIG_FILE=/etc/wisp-mcp/config.env
exec /opt/wisp-mcp/venv/bin/wisp-mcp stdio
WRAP
chmod 0755 /usr/local/bin/wisp-mcp-stdio

runuser -u wisp-mcp -- env HOME=/var/lib/wisp-mcp WISP_CONFIG_FILE="$new_config" "$venv/bin/wisp-mcp" doctor
mv "$new_config" /etc/wisp-mcp/config.env
finished=1
rm -rf "$venv.previous"

if [ "$with_openai" -eq 1 ]; then
  arch=$(uname -m)
  case "$arch" in
    x86_64|amd64) asset_arch=amd64 ;;
    aarch64|arm64) asset_arch=arm64 ;;
    *) echo "Unsupported architecture for tunnel-client: $arch" >&2; exit 1 ;;
  esac
  tunnel_tag=$(latest_tag openai/tunnel-client)
  asset="tunnel-client-${tunnel_tag}-linux-${asset_arch}.zip"
  base="https://github.com/openai/tunnel-client/releases/download/${tunnel_tag}"
  curl -fsSL "$base/$asset" -o "$tmp/tunnel.zip"
  curl -fsSL "$base/SHA256SUMS.txt" -o "$tmp/SHA256SUMS.txt"
  expected=$(awk -v f="$asset" "\$2 == f {print \$1}" "$tmp/SHA256SUMS.txt")
  actual=$(sha256sum "$tmp/tunnel.zip" | awk "{print \$1}")
  [ -n "$expected" ] && [ "$expected" = "$actual" ] || { echo "tunnel-client checksum verification failed." >&2; exit 1; }
  unzip -q "$tmp/tunnel.zip" -d "$tmp/tunnel"
  install -m 0755 "$tmp/tunnel/tunnel-client" /usr/local/bin/tunnel-client
  install -m 0755 "$source_dir/scripts/wisp-mcp-openai-setup" /usr/local/sbin/wisp-mcp-openai-setup
  install -m 0644 "$source_dir/systemd/wisp-mcp-openai-tunnel.service" /etc/systemd/system/wisp-mcp-openai-tunnel.service
  systemctl daemon-reload
fi

printf "\nWisp MCP %s is installed and the Wisp API check passed.\n" "$tag"
printf "Configuration: /etc/wisp-mcp/config.env\n"
printf "Local MCP command: /usr/local/bin/wisp-mcp-stdio\n"
if [ "$with_openai" -eq 1 ]; then
  printf "OpenAI tunnel-client is installed. After creating a tunnel and runtime key, run:\n"
  printf "  sudo wisp-mcp-openai-setup\n"
fi
