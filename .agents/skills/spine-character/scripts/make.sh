#!/bin/sh
# Run from OpenSpine. The shell dispatches and stages files only.
set -eu
export CWANG=0
usage() {
    echo 'sh .agents/skills/spine-character/scripts/make.sh MODE NEW_DIR [SOURCE [EFFECT_OR_ART_DIR]]' >&2
    echo 'MODE = human | human-auto | animal | monster | creature | ui | vfx | scene | gacha | battle | gallery' >&2
    exit 2
}
[ "$#" -ge 2 ] && [ "$#" -le 4 ] || usage
[ -r tools/Motion.wang ] && [ -r wang.lock ] || usage
mode=$1
dest=$2
case "$dest" in ''|-*) usage ;; esac
[ ! -e "$dest" ] && [ ! -L "$dest" ] || { echo 'Pick a new output directory.' >&2; exit 2; }
case "$mode" in
    human|human-auto)
        [ "$#" -le 3 ] || usage
        if [ "$mode" = human-auto ]; then
            exec sh tools/BuildBattle.sh "${3-examples/Vesper/Portrait.png}" "$dest" --auto
        fi
        exec sh tools/BuildBattle.sh "${3-docs/VesperMaster.png}" "$dest" ;;
    gallery) [ "$#" -eq 2 ] || usage ;;
    animal|monster|creature)
        case "${3-}" in
            *.motion) [ "$mode" != creature ] || usage ;;
            *)
                art=Fox fx=Ember
                if [ "$mode" = monster ]; then art=Wyrm fx=Nova; fi
                if [ "$mode" = creature ] && [ "$#" -lt 3 ]; then usage; fi
                exec sh tools/Atelier.sh auto "${3-examples/Atelier/$art.png}" "$dest" "${4-examples/Atelier/$fx.opfx}" ;;
        esac ;;
    vfx|ui|scene|gacha|battle) ;;
    *) usage ;;
esac
mkdir -p build
tmp=$(mktemp -d build/make-motion.XXXXXXXX)
cleanup() { rm -r -- "$tmp"; }
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
out=$tmp/out
mkdir "$out"
case "$mode" in
    vfx)
        case "${3-}" in
            *.motion) ;;
            *)
                [ "$#" -le 3 ] || usage
                src=${3-examples/Atelier/Nova.opfx}
                sh tools/FxEditor.sh gif "$src" "$out/Preview.gif"
                cp -- "$src" "$out/Particles.opfx"
                mkdir -p -- "$(dirname "$dest")"
                mkdir -- "$dest"
                mv -- "$out"/* "$dest/"
                exit ;;
        esac ;;
esac
case "$mode" in
    gacha|battle)
        if [ "$mode" = gacha ]; then
            src=${3-examples/Starfall/Reveal.json}
            art=${4-examples/Vesper}
        else
            src=${3-examples/Starfall/Live.json}
            art=${4-"$out/Actor"}
            if [ "$#" -lt 4 ]; then sh tools/BuildBattle.sh docs/VesperMaster.png "$art"; fi
        fi
        sh tools/Stage.sh "$src" "$art" "$out/Preview.gif"
        cp -- "$src" "$out/Scene.json" ;;
    *)
        compiler=${OPENSPINE_WANG:-wang}
        "$compiler" build tools/Motion.wang -o "$tmp/tool"
        "$compiler" build tools/MobileRigAudit.wang -o "$tmp/audit"
        render_motion() {
            if [ "$#" -eq 3 ]; then
                "$tmp/tool/openspine" "$1" "$2" --art "$3"
            else
                "$tmp/tool/openspine" "$1" "$2"
            fi
            "$tmp/audit/openspine" "$2/Motion.spx" >> "$2/Audit.txt"
            cp -- "$1" "$2/Source.motion"
        }
        if [ "$mode" = gallery ]; then
            for id in animal monster ui vfx scene; do
                mkdir "$out/$id"
                render_motion "examples/Motion/$id.motion" "$out/$id"
            done
        else
            src=${3-"examples/Motion/$mode.motion"}
            if [ "$#" -eq 4 ]; then render_motion "$src" "$out" "$4"
            else render_motion "$src" "$out"; fi
        fi ;;
esac
mkdir -p -- "$(dirname "$dest")"
mkdir -- "$dest"
mv -- "$out"/* "$dest/"
