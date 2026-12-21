#!/usr/bin/env bash
# Simpan file hasil ke cabang "hasil" (di folder <nama>/), supaya Muse dan Xb bisa melihatnya tanpa mengunduh artifact.
# Pakai (di workflow): bash alat/simpan_hasil.sh <folder_berisi_file> <nama_video> "<pesan commit>"
set -euo pipefail
sumber=$(realpath "$1"); nama="$2"; pesan="$3"
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
kerja=$(mktemp -d)
for coba in 1 2 3 4 5 6; do
  rm -rf "$kerja"; mkdir -p "$kerja"
  if git fetch -q origin hasil 2>/dev/null; then
    git worktree add -q -f "$kerja" FETCH_HEAD
  else
    git worktree add -q -f --detach "$kerja"
    (cd "$kerja" && git checkout -q --orphan hasil-baru && git rm -rq --cached . && git clean -fdqx)
    printf '# Hasil\n\nPratinjau still, sampul dan video hasil workflow, satu folder per video.\n' > "$kerja/README.md"
  fi
  mkdir -p "$kerja/$nama"
  cp -r "$sumber"/. "$kerja/$nama/"
  (cd "$kerja" && git add -A && { git commit -q -m "$pesan" || { echo "tidak ada yang baru"; exit 0; }; } && git push -q origin HEAD:refs/heads/hasil) && break
  git worktree remove -f "$kerja" || true
  sleep $(( coba * 7 ))
done
git worktree remove -f "$kerja" 2>/dev/null || true
echo "tersimpan di cabang hasil: $nama/"
