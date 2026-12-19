#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
project="$PWD/Cyradil.uproject"
engine="${UE_ROOT:-/Users/Shared/Epic Games/UE_5.9}/Engine"
editor="$engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
batch="$engine/Build/BatchFiles"
if [[ ! -x "$editor" ]]; then
    echo "Install Unreal Engine 5.9 or set UE_ROOT to its directory." >&2
    exit 1
fi
"$batch/Mac/Build.sh" CyradilEditor Mac Development -Project="$project" -WaitMutex -NoHotReloadFromIDE
if [[ ! -s Content/Art/M_Voxel.uasset || ! -s Content/Art/M_VoxelGlow.uasset ]]; then
    "$editor" "$project" -run=pythonscript -script="$PWD/Tools/material.py" -AllowCommandletRendering -unattended -nop4 -nosplash
    test -s Content/Art/M_Voxel.uasset && test -s Content/Art/M_VoxelGlow.uasset
fi
if [[ ! -s Content/Art/M_River.uasset || Tools/river.usf -nt Content/Art/M_River.uasset || Tools/river.py -nt Content/Art/M_River.uasset ]]; then
    "$editor" "$project" -run=pythonscript -script="$PWD/Tools/river.py" -AllowCommandletRendering -unattended -nop4 -nosplash
    test -s Content/Art/M_River.uasset
fi
for material in M_Spell M_SpellLight M_SpellSolid; do
    asset="Content/Art/$material.uasset"
    if [[ ! -s "$asset" || Tools/spell.py -nt "$asset" || Tools/spell.usf -nt "$asset" || Tools/spell_light.usf -nt "$asset" || Tools/spell_solid.usf -nt "$asset" || Tools/spell_common.usf -nt "$asset" ]]; then
        "$editor" "$project" -run=pythonscript -script="$PWD/Tools/spell.py" -AllowCommandletRendering -unattended -nop4 -nosplash
        test -s Content/Art/M_Spell.uasset && test -s Content/Art/M_SpellLight.uasset && test -s Content/Art/M_SpellSolid.uasset
        break
    fi
done
case "${1:-play}" in
    build) ;;
    editor) exec "$editor" "$project" ;;
    play) shift || true; exec "$editor" "$project" -game -windowed -ResX=1440 -ResY=900 -nosplash "$@" ;;
    package) exec "$batch/RunUAT.sh" BuildCookRun -project="$project" -noP4 -platform=Mac -clientconfig=Development -build -cook -stage -pak -package -archive -archivedirectory="$PWD/Builds" -unattended ;;
    *) echo "Use build, play, editor or package" >&2; exit 2 ;;
esac
