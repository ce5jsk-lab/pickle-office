#!/bin/bash
# Usage: run-pob.sh <build.xml>
# Prints AverageDamage / TotalDPS / ProjectileCount etc. from headless PoB.
set -e
XML="$(readlink -f "$1")"
cd "$(dirname "$0")/PathOfBuilding-PoE2/src"
timeout 180 ~/workspace/pob/tools/luajit/bin/luajit ../../probe.lua "$XML" < /dev/null 2>&1 \
  | grep -E '^(AverageDamage|TotalDPS|CombinedDPS|Speed|PowerCharges|PowerChargesMax|ProjectileCount|ManaCost|mainSkill name|GEM|mainSocketGroup)\b|RemovablePowerCharges='
