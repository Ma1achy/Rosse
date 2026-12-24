# Spacecraft

Grows craft from tasks and draws them. The document is `photoreal/docs/objects/spacecraft.md`.

    pip install numpy pillow scipy
    python3 write_records.py            # the 57 records and their index
    cargo build --release && cargo test --release
    ./target/release/craft table        # what came out
    ./target/release/craft cost         # faces by size on screen
    ./target/release/craft traffic      # how many fly
    ./round.sh "coast moon" "w=960 h=540 spp=6"     # named views of shots.txt into out/
    ./finals.sh DIR "coast moon"        # the same at full size, labelled
    ./clip.sh launch launch 192 2 0.0416667 "id=three-to-the-moon w=960 h=540 spp=3 calm=2" ev=1.0
    ./target/release/craft flat out/flat && python3 outlines.py out/outlines.png
    ./target/release/craft kin out/kin && python3 kinsheet.py out/kin out

Any number of a record can be changed on the way: `set.need.load=5000`. Light core, mesh strokes, globe, station parts and record reader are those of `../space-builders`, taken by path; `mats.rs` and `skin.rs` began as copies and carry what ships need on top.
