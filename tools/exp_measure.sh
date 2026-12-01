#!/usr/bin/env bash
# 12-02 경험치 재산정 측정 (mode=rework): bash tools/exp_measure.sh <label> <스테이지들> <판수> <씨앗(3 = 공식)> <고르기들> ["set 덮어쓰기"]
#   결과 Earth_Defence/Logs/Bal/rework_<label>.json — lvT = 레벨 2 · 5 · 10 · 15 · 17 · 18 · 19 · 20 · 23 에 오른 평균 시각, n20 = 20레벨에 오른 판 수
#   set 예: Test_God:1 (기지 안 죽음) · Test_Mode:1 (엘리트 군단) · Test_Mode:2 (무한 8분)
cd "$(dirname "$0")/.."
mkdir -p Earth_Defence/Logs/Bal
printf "label=%s\nmode=rework\nprobe=%s\nprobeN=%s\nseed=%s\npols=%s\nset=%s\n" "$1" "$2" "$3" "$4" "$5" "$6" > Earth_Defence/Logs/Bal/args.txt
BATCH_TIMEOUT=6500 BATCH_LINES=5 bash tools/unity_batch.sh EarthDef.EditorTools.PlayTest.RunBal --play > /dev/null 2>&1
echo "$1 exit=$?"
