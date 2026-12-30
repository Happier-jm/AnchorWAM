#!/bin/bash
# RoboCasa Kitchen-24 evaluation: S policy servers per GPU, each serving C simulator clients; the trials are split
# into units of UNIT trials and pulled from a shared queue.
#
# Usage:
#   CKPT=<weights.pt> OUT=<dir> bash experiments/robocasa/launch_eval.sh
# Environment: FASTWAM_PY (python of the fastwam env), ROBOCASA_PY (python of the robocasa env),
#              GPUS (default "0 1 2 3 4 5 6 7"), S (servers per GPU, 2), C (clients per server, 5),
#              TRIALS (per task, 50), UNIT (trials per queue unit, 5), PORT0 (21000).
# Afterwards: python experiments/robocasa/summarize.py $OUT
set -u
S=${S:-2}; C=${C:-5}; UNIT=${UNIT:-5}; TRIALS=${TRIALS:-50}; PORT0=${PORT0:-21000}
GPUS=${GPUS:-"0 1 2 3 4 5 6 7"}; FASTWAM_PY=${FASTWAM_PY:-python}; ROBOCASA_PY=${ROBOCASA_PY:-python}
: "${CKPT:?set CKPT}"; : "${OUT:?set OUT}"
TASK_CFG=${TASK_CFG:-robocasa_anchorwam}
TASKS=${TASKS:-"PnPCounterToCab PnPCabToCounter PnPCounterToSink PnPSinkToCounter PnPCounterToMicrowave PnPMicrowaveToCounter PnPCounterToStove PnPStoveToCounter OpenDoubleDoor CloseDoubleDoor OpenSingleDoor CloseSingleDoor OpenDrawer CloseDrawer TurnOnSinkFaucet TurnOffSinkFaucet TurnSinkSpout TurnOnStove TurnOffStove CoffeeSetupMug CoffeeServeMug CoffeePressButton TurnOnMicrowave TurnOffMicrowave"}
HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../.." && pwd)
mkdir -p "$OUT/logs"; Q=$OUT/queue.txt
if [ ! -f "$Q" ]; then for t in $TASKS; do for ((s=0; s<TRIALS; s+=UNIT)); do echo "$t $s"; done; done > "$Q"; fi
pop() { flock "$Q.lock" bash -c "l=\$(head -n1 '$Q'); [ -n \"\$l\" ] && sed -i 1d '$Q'; echo \$l"; }

client_loop() { local g=$1 port=$2 id=$3
  while true; do l=$(pop); [ -z "$l" ] && break; set -- $l
    ( export MUJOCO_GL=egl PYOPENGL_PLATFORM=egl MUJOCO_EGL_DEVICE_ID=$g OMP_NUM_THREADS=1
      $ROBOCASA_PY "$HERE/eval_client.py" --tasks $1 --start $2 --trials $UNIT --port $port --out "$OUT/$1" ) \
      >> "$OUT/logs/client_$id.log" 2>&1 || echo "$1 $2" >> "$OUT/failed_units.txt"
  done; }

server() { local g=$1 k=$2 port=$((PORT0 + 10*$1 + $2)) log="$OUT/logs/server_g$1_$2.log"
  ( export CUDA_VISIBLE_DEVICES=$g PYTHONPATH="$REPO/src:$REPO" OMP_NUM_THREADS=4
    exec $FASTWAM_PY "$HERE/policy_server.py" --policy anchor --task_cfg $TASK_CFG --ckpt "$CKPT" --port $port --device cuda:0 --threaded ) > "$log" 2>&1 &
  local spid=$!
  until grep -q "server listening" "$log"; do kill -0 $spid 2>/dev/null || { echo "server g$g-$k exited, see $log"; return 1; }; sleep 10; done
  local cp=""; for ((c=0; c<C; c++)); do client_loop $g $port g${g}_${k}_${c} & cp="$cp $!"; sleep 1; done; wait $cp
  kill $spid; }

for g in $GPUS; do for ((k=0; k<S; k++)); do server $g $k & sleep 2; done; done
wait; echo "all units finished; failed units (if any) are listed in $OUT/failed_units.txt"
