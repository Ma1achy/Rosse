# Copies finished pictures to the pictures branch, checked out at $1
for f in out/final/*.png; do cp $f $1/; done
