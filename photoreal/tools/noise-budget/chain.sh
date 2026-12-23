#!/bin/sh
# chain.sh: the second capture pass and the film views, after capture-all.mjs has written every mode.
cd "$(dirname "$0")"
for v in sun disc face edge; do node capture-all.mjs $v sky; done
F='[["film35","Canon AE-1 · Portra 400",{}],["filmsx70","Polaroid SX-70",{}],["filmimax","IMAX 15/70 (Vision3 500T)",{}]]'
node send.mjs capture.js "{\"scene\":\"sun\",\"modes\":$F}"; node send.mjs capture.js "{\"scene\":\"disc\",\"pose\":\"disc\",\"frame\":45,\"modes\":$F}"
node send.mjs capture.js "{\"scene\":\"face\",\"modes\":$F}"; node send.mjs capture.js "{\"scene\":\"edge\",\"modes\":$F}"
echo chain done
