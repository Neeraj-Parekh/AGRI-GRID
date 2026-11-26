#!/usr/bin/env bash
# AGRI-GRID: daemonise a headless Blender serving the MCP bridge on 9876.
#
# This is what makes all 27 MCP tools usable on a box with no GUI: the MCP
# server on the box connects to 127.0.0.1:9876, which is this process.
#
#   start   (default)  launch the bridge if it is not already up
#   stop               kill it
#   restart            stop then start
#   status             is the port answering?
#
# The PID file lives next to the log in ~/agri-grid-3d/blender_mcp_logs/ so a
# second invocation never starts a second Blender on the same port.

set -uo pipefail

AGRI="$HOME/agri-grid-3d"
PIDFILE="$AGRI/blender_mcp_logs/bridge.pid"
LOGFILE="$AGRI/blender_mcp_logs/bridge.log"
BLENDER="$HOME/blender/blender-4.2.9-linux-x64/blender"
BRIDGE_PY="$AGRI/blender_bridge_server.py"
PORT="${BLENDER_MCP_PORT:-9876}"

mkdir -p "$AGRI/blender_mcp_logs"

is_up() { [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE" 2>/dev/null)" 2>/dev/null; }

port_answers() {
  python3 - "$PORT" <<'PY'
import socket, sys
s = socket.socket()
s.settimeout(1.0)
try:
    s.connect(("127.0.0.1", int(sys.argv[1])))
    s.close()
    sys.exit(0)
except OSError:
    sys.exit(1)
PY
}

do_stop() {
  if is_up; then
    local pid; pid="$(cat "$PIDFILE")"
    # kill the whole tree: Blender may have spawned render workers
    pkill -TERM -P "$pid" 2>/dev/null
    kill -TERM "$pid" 2>/dev/null
    for _ in 1 2 3 4 5 6 7 8 9 10; do is_up || break; sleep 1; done
    is_up && { pkill -KILL -P "$pid" 2>/dev/null; kill -KILL "$pid" 2>/dev/null; }
  fi
  rm -f "$PIDFILE"
}

do_start() {
  if is_up && port_answers; then
    echo "bridge already running (pid $(cat "$PIDFILE"))"
    return 0
  fi
  do_stop
  : > "$LOGFILE"

  # setsid + nohup so the bridge outlives this SSH session. Blender's own
  # stdin is /dev/null so it never trips over a closed pipe.
  BLENDER_MCP_PORT="$PORT" setsid nohup "$BLENDER" -b --python "$BRIDGE_PY" \
    --factory-startup </dev/null >>"$LOGFILE" 2>&1 &
  echo $! > "$PIDFILE"
  disown 2>/dev/null || true

  for _ in $(seq 1 40); do
    port_answers && { echo "bridge UP on port $PORT (pid $(cat "$PIDFILE"))"; return 0; }
    sleep 1
  done
  echo "bridge FAILED to come up; last log lines:" >&2
  tail -20 "$LOGFILE" >&2
  return 1
}

case "${1:-start}" in
  start)   do_start ;;
  stop)    do_stop && echo "bridge stopped" ;;
  restart) do_stop; do_start ;;
  status)
    if port_answers; then echo "bridge UP on $PORT (pid $(cat "$PIDFILE" 2>/dev/null))"
    else echo "bridge DOWN"; fi ;;
  *) echo "usage: $0 [start|stop|restart|status]" >&2; exit 2 ;;
esac
