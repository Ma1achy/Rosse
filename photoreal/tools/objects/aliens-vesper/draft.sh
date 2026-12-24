# Drafts of several studies, one after another (the tracer uses every core): sh draft.sh SHEET "names" [options]
s="$1"; n="$2"; shift 2; for q in $n; do node run.ts out study n=$q as=d-$q size=960x600 spp=8 "$@" 2>&1 | grep -v Warning | cut -c1-140; done; python3 tile.py out/$s.png $(for q in $n; do echo out/d-$q.png; done)
