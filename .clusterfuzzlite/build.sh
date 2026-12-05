#!/bin/bash -eu
# ClusterFuzzLite build script.
#
# Installs the runtime dependencies, then copies every Atheris harness into
# $OUT with a .options file beside it. ClusterFuzzLite invokes each
# $OUT/fuzz_* executable; the harness itself calls atheris.Fuzz().

# ClusterFuzzLite's Python base builder already ships Atheris and the standard
# library, which is all this harness needs — no pip install is required here.
# The harness imports `app.moderation_ext`; ship the package beside the
# binaries so the fuzzer resolves it regardless of working directory.
cp -r "$SRC/app" "$OUT/app"

for harness in "$SRC"/fuzz/fuzz_*.py; do
  name=$(basename "${harness%.py}")
  cp "$harness" "$OUT/$name"
  cat > "$OUT/$name.options" <<'OPTIONS'
[libfuzzer]
max_len = 8192
timeout = 25
OPTIONS
done
