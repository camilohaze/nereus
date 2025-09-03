#!/usr/bin/env bash
set -e
CMD=$1; SCN=${2:-services/sim_orchestrator_ros2/scenarios/examples/run_001.yaml}
PORT=${PORT:-9650}
case "$CMD" in
  start) curl -s -X POST localhost:$PORT/start -H 'content-type: application/json' -d "{"scenario":"$SCN"}" ;;
  stop)  curl -s -X POST localhost:$PORT/stop ;;
  status) curl -s -X GET localhost:$PORT/health ;;
  *) echo "usage: $0 {start|stop|status} [scenario.yaml]" ; exit 1;;
esac
