# Several views one after another: sh batch.sh "names" [options]; the log is out/batch.log
n="$1"; shift; : > out/batch.log; for v in $n; do node run.ts out $v "$@" 2>&1 | tail -1 | cut -c1-260 >> out/batch.log; done; echo done >> out/batch.log
