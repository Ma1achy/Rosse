# Drafts of several studies: sh draft.sh "names" [options]
n="$1"; shift; for q in $n; do node run.ts out study n=$q as=d-$q size=1200x750 spp=10 "$@" 2>&1 | cut -c1-200; done
