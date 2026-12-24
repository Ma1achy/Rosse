# Drafts of places, two at a time: sh shoot.sh "names" [options]; then out/places.png
n="$1"; shift; for q in $n; do echo $q; done | xargs -P2 -I{} sh -c 'node run.ts out {} size=720x450 spp=8 threads=2 reach=90 '"$*"' 2>&1 | grep -v "^ *at " | cut -c1-230 | tail -3'
sleep 0; python3 contact.py out/places.png 2 960 $(for i in $n; do echo out/$i.png=$i; done)
