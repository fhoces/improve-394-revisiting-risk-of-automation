#!/bin/sh
# Runs the code from a clean copy and compares the outputs with those on file. From the top folder: sh test/clean_run.sh
set -e
T=$(mktemp -d); cp -R code "$T/code"
python3 -I "$T/code/run_all.py" inputs "$T/out" > /dev/null
python3 -I "$T/code/after_the_miss.py" inputs "$T/out" > /dev/null
for f in checks.txt runs.tsv table2.tsv table3.tsv occupations.tsv after_checks.txt after_weights.tsv after_medians.tsv; do cmp "$T/out/$f" "out/$f" && echo "$f the same"; done
