#!/bin/sh
# CIRVALT MODULE
# ID: CV-P01-CORE-b8babe0e-9cf3-431a-be9f-925a9dc6cf1e
# DOMAIN: CORE
# PURPOSE: CORE/modules/station/runtime/install-slitaz.sh
# Install the offline CORE service on the CIRVALT P01 SliTaz notebook.
# CIRVALT MODULE: CV-CORE-SECTION-ea92da07-185d-44a9-8bda-914688c98aeb | Responsabilidade: CORE/modules/station/runtime/install-slitaz.sh. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
set -eu
cd "$(dirname "$0")"
REPO_ROOT=$(CDPATH= cd -- "../.." && pwd)
CORE_SOURCE="$REPO_ROOT/CORE/modules/station/runtime"
MQTT_SOURCE="$REPO_ROOT/NETWORK/modules/transports/mqtt/bridge.py"
BRAND_SOURCE="$REPO_ROOT/assets/brand/cirvalt-one-azul.svg"

APP_DIR=/opt/cirvalt-core
DATA_DIR=/var/lib/cirvalt-core
CONFIG=/etc/cirvalt-core.conf
SERVICE=/etc/init.d/cirvalt-core

if [ "$(id -u)" -ne 0 ]; then
    echo "Run this installer as root (on SliTaz, use: doas sh install-slitaz.sh)." >&2
    exit 1
fi
if [ ! -x /usr/bin/python3 ] || [ ! -x /usr/sbin/avahi-daemon ] || [ ! -x /etc/init.d/dbus ]; then
    echo "Missing prerequisite: install python3, avahi and dbus with spk first." >&2
    exit 1
fi
id cirvalt >/dev/null 2>&1 || {
    echo "The SliTaz account 'cirvalt' is required." >&2
    exit 1
}

mkdir -p "$APP_DIR/web" "$APP_DIR/NETWORK/modules/transports/mqtt" "$DATA_DIR" /etc/avahi/services
install -o root -g root -m 0644 "$CORE_SOURCE/server.py" "$APP_DIR/server.py"
install -o root -g root -m 0644 "$MQTT_SOURCE" "$APP_DIR/mqtt_bridge.py"
install -o root -g root -m 0644 "$MQTT_SOURCE" "$APP_DIR/NETWORK/modules/transports/mqtt/bridge.py"
install -o root -g root -m 0644 "$CORE_SOURCE/corectl.py" "$APP_DIR/corectl.py"
install -o root -g root -m 0644 "$CORE_SOURCE/schema.sql" "$APP_DIR/schema.sql"
install -o root -g root -m 0644 "$CORE_SOURCE/web/index.html" "$APP_DIR/web/index.html"
install -o root -g root -m 0644 "$CORE_SOURCE/web/station.html" "$APP_DIR/web/station.html"
install -o root -g root -m 0644 "$BRAND_SOURCE" "$APP_DIR/web/cirvalt-one.svg"
chmod 0755 "$APP_DIR"
chown cirvalt:users "$DATA_DIR"
chmod 0750 "$DATA_DIR"

if [ ! -s "$CONFIG" ]; then
    device_token=$(/usr/bin/python3 -c 'import secrets; print(secrets.token_urlsafe(32))')
    admin_token=$(/usr/bin/python3 -c 'import secrets; print(secrets.token_urlsafe(32))')
    cat > "$CONFIG" <<EOF
CIRVALT_CORE_STATION_ID=one-p01
CIRVALT_CORE_BIND=0.0.0.0
CIRVALT_CORE_PORT=8088
CIRVALT_CORE_DATA_DIR=/var/lib/cirvalt-core
CIRVALT_CORE_DEVICE_TOKEN=$device_token
CIRVALT_CORE_ADMIN_TOKEN=$admin_token
EOF
    chown root:cirvalt "$CONFIG"
    chmod 0640 "$CONFIG"
fi

if ! grep -q '^CIRVALT_CORE_PLATFORM_URL=' "$CONFIG"; then
    printf '%s\n' 'CIRVALT_CORE_PLATFORM_URL=https://cirvalt.pages.dev' >> "$CONFIG"
    chown root:cirvalt "$CONFIG"
    chmod 0640 "$CONFIG"
fi

cat > "$SERVICE" <<'EOF'
#!/bin/sh
. /etc/init.d/rc.functions

NAME=cirvalt-core
DESC="CIRVALT ONE P01 local CORE"
PIDFILE=/var/run/cirvalt-core.pid
LOGFILE=/var/log/cirvalt-core.log

case "$1" in
  start)
    if [ -s "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
      echo "$NAME is already running."
      exit 0
    fi
    rm -f "$PIDFILE"
    touch "$LOGFILE"
    chown cirvalt:users "$LOGFILE"
    su -s /bin/sh -c "cd /opt/cirvalt-core && nohup /usr/bin/python3 /opt/cirvalt-core/server.py </dev/null >>'$LOGFILE' 2>&1 & echo \$!" cirvalt > "$PIDFILE"
    sleep 1
    if [ -s "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
      echo "$NAME started (PID $(cat "$PIDFILE"))."
    else
      echo "$NAME failed to start; inspect $LOGFILE." >&2
      rm -f "$PIDFILE"
      exit 1
    fi
    ;;
  stop)
    if [ -s "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
      kill "$(cat "$PIDFILE")"
      rm -f "$PIDFILE"
      echo "$NAME stopped."
    else
      rm -f "$PIDFILE"
      echo "$NAME is not running."
    fi
    ;;
  restart)
    "$0" stop
    "$0" start
    ;;
  status)
    if [ -s "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
      echo "$NAME is running (PID $(cat "$PIDFILE"))."
    else
      echo "$NAME is stopped."
      exit 1
    fi
    ;;
  *)
    echo "Usage: $0 {start|stop|restart|status}" >&2
    exit 1
    ;;
esac
EOF
chmod 0755 "$SERVICE"

cat > /etc/avahi/services/cirvalt-core.service <<'EOF'
<?xml version="1.0" standalone='no'?>
<!DOCTYPE service-group SYSTEM "avahi-service.dtd">
<service-group>
  <name replace-wildcards="yes">CIRVALT ONE P01 CORE on %h</name>
  <service>
    <type>_cirvalt-core._tcp</type>
    <port>8088</port>
    <txt-record>path=/healthz</txt-record>
    <txt-record>protocol=http</txt-record>
    <txt-record>station=one-p01</txt-record>
  </service>
</service-group>
EOF

if grep -q '^RUN_DAEMONS=' /etc/rcS.conf; then
    sed -i 's|^RUN_DAEMONS=.*|RUN_DAEMONS="firewall dropbear dbus avahi-daemon cirvalt-core"|' /etc/rcS.conf
else
    printf '\nRUN_DAEMONS="firewall dropbear dbus avahi-daemon cirvalt-core"\n' >> /etc/rcS.conf
fi

if [ "$(/usr/bin/id -u cirvalt)" != "1000" ]; then
    echo "Warning: account cirvalt UID differs from the expected initial installation." >&2
fi

echo "CIRVALT CORE installed. Tokens are stored in $CONFIG (not printed)."
