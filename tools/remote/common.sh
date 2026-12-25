set -uo pipefail
R=$(pwd); mkdir -p out ../w/old ../w/new; W=$(cd ../w && pwd); export PYTHONDONTWRITEBYTECODE=1
python3 -m pip install -q numpy pillow scipy
git fetch -q --depth 1 origin cloud/jets-2 && git worktree add -q ../jets FETCH_HEAD; J=$(cd ../jets/photoreal/tools/objects/jets-2 && pwd)
picture() { git fetch -q --depth 1 origin cloud/jets-2-images && git show "FETCH_HEAD:linear/$1.npz" > "$W/old/$1.npz"; }
solve() { local n=$1; shift; (cd "$J" && python3 run.py "$1" "$2" "$3" "$W/$n.npz" "${@:4}") | tail -2; }
