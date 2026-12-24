# Quick studies of things by name, three at a time: sh draft.sh "names" [options]
n="$1"; shift; for q in $n; do echo $q; done | xargs -P3 -I{} sh -c 'node run.ts out study n={} as=g-{} size=560x420 spp=10 threads=2 '"$*"' 2>&1 | grep -E "^Error|no part" | grep -v "=>" ; true'
python3 contact.py out/sheet.png 4 520 $(for i in $n; do echo out/g-$i.png=$i; done)
