# Draws views in the background, two at a time: sh go.sh "names" [options]. Log in out/go.log
n="$1"; shift; for q in $n; do echo $q; done | xargs -P 2 -I{} sh -c 'node run.ts out {} '"$*"' 2>&1 | grep -v "^ *at " | tail -3 | cut -c1-280 >> out/go.log'; echo "done: $n" >> out/go.log
