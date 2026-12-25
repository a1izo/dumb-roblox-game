#!/usr/bin/env bash
# Asks Roblox for the built copy (texture pack) of each surface, the way Studio 0.751 asks, and so makes it build them.
#   bash art/scripts/ask_packs.sh ID [ID ...]      or:  bash art/scripts/ask_packs.sh < ids.txt
# Prints the ids that are not ready. 401/401/401 = built, 406 = being built (run it again in a minute),
# 403 = one of the surface's own pictures is refused: ask for each picture and upload the bad one again.
# docs/agent-memory/stuck-texture-packs.md has the rest.
if [ "$1" = "--one" ]; then
	head='W3siZm9ybWF0Ijoia3R4MiIsIm1ham9yVmVyc2lvbiI6IjgiLCJmaWRlbGl0eSI6'
	codes=""
	for size in IlFFQT0ifV0%3D IkFFQT0ifV0%3D IklFQT0ifV0%3D; do
		codes="$codes/$(curl -s -m 15 -o /dev/null -w '%{http_code}' "https://assetdelivery.roblox.com/v1/asset?id=$2&contentRepresentationPriorityList=$head$size&doNotFallbackToBaselineRepresentation=true")"
	done
	echo "$2 ${codes#/}"
	exit
fi
if [ $# -gt 0 ]; then printf '%s\n' "$@"; else tr -s ' \r\n' '\n'; fi |
	xargs -P 8 -n 1 bash "$0" --one | tee /tmp/packs.$$ | grep -v "401/401/401"
echo "$(grep -c "401/401/401" /tmp/packs.$$) of $(wc -l < /tmp/packs.$$) built"
rm -f /tmp/packs.$$
