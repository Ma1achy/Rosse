# One light: reference and trials

Design, results, faults: `../../docs/one-light.md`. Sources: `one-light-sources.md` there. Pictures: branch `cloud/one-light-images`. Rust without crates; Python 3 with NumPy and Pillow for pictures.

| File | What | Exact or approximate |
|---|---|---|
| `src/base.rs` | maths, chance from (address, number), harmonics to degree 2 | exact |
| `src/scene.rs` | matter, hard things, lights, tree of lamps, exact and coarse rays | the coarse walk is approximate |
| `src/scenes.rs` | twelve places as functions of the clock | - |
| `src/truth.rs` | path tracer, four parts, travel time | without bias but for the grid of distances |
| `src/eye.rs` | line of sight, the same for all | exact to one fine cell |
| `src/store.rs` | even cells, boxes that halve, today's galaxy rings | approximate |
| `src/beam.rs` | view of a strong light; share in cells | approximate |
| `src/solve.rs` | gathered rays, swept planes, cascades, fixed cuts | approximate |
| `src/rivals.rs` | every rival; **`mixture` and `refresh` are the choice** | approximate |
| `src/score.rs` | errors by part, detail, leaks | - |

```sh
cargo test --release                                  # tracer against formulas; the choice on every scene: some minutes
cargo build --release
./bench.sh truth && ./bench.sh score                  # an hour and a half on four cores; out/score.tsv
python3 table.py grid mid row=all < out/score.tsv     # or bias, worst, detail, leak, Mreads, rd/px ...; row=strong, weak, rest
target/release/one-light score scene=wood how=choice+nc=4+rays=16    # nc rays rounds sky cut open split guard even short wide
target/release/one-light film scene=wood t=0.5 dt=0.0417 n=48 w=640 how=plan,choice
./final.sh                                            # clips and sheets; about two hours
```
`.cargo/config.toml` builds for this machine's processor; delete it for a portable program.
