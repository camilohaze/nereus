#!/usr/bin/env bash
set -e
CMD=$1; SCN=${2:-services/sim_orchestrator_bridge/scenarios/examples/run_001.yaml}
case "$CMD" in
  start) curl -s -X POST localhost:9550/start -H 'content-type: application/json' -d "{"scenario":"$SCN"}" ;;
  stop)  curl -s -X POST localhost:9550/stop ;;
  status) curl -s localhost:9550/status ;;
  *) echo "usage: $0 {start|stop|status} [scenario.yaml]" ; exit 1;;
esac
