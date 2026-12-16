#!/bin/bash
# Stabilise un rush : ./stabiliser.sh entree.mp4 sortie.mp4
pre="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30"
ffmpeg -v error -y -i "$1" -vf "$pre,vidstabdetect=shakiness=10:accuracy=15:stepsize=4:result=$2.trf" -f null -
ffmpeg -v error -y -i "$1" -vf "$pre,vidstabtransform=input=$2.trf:smoothing=90:optzoom=1:interpol=bicubic,unsharp=5:5:0.6" -an -c:v libx264 -crf 14 -preset fast -pix_fmt yuv420p "$2"
