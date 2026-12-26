# bash render.sh OUT STEP "SHOTS"  - resumable; 4 workers with 1 thread each
OUT=$1; STEP=$2; SHOTS=${3:-$(seq -f 'S%02g' 1 20)}; cd "$(dirname "$0")/blender"; mkdir -p $OUT/log; export JKI_PLATE=$(realpath ../plate.png) OMP_NUM_THREADS=1
echo $SHOTS | tr ' ' '\n' | xargs -P4 -I{} sh -c "\"$PY\" film.py {} $OUT $STEP 720 5 >> $OUT/log/{}.log 2>&1 || echo FAIL {}; echo done {}"
