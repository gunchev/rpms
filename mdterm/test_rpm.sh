#!/usr/bin/env bash
# Check a built mdterm RPM without installing it.
set -euo pipefail

rpm_file=$1
here=$(dirname "$(readlink -f "$0")")
unpacked=$(mktemp -d)
trap 'rm -rf "${unpacked}"' EXIT

rpm2cpio "${rpm_file}" | cpio -idm --quiet -D "${unpacked}"

# The License tag is built from licenses.txt. The build itself records what was
# really compiled in, so a difference means the tag is wrong.
echo "Checking licences"
if ! sed 's/: [^:]*$//' "${unpacked}/usr/share/licenses/mdterm/LICENSE.dependencies" | LC_ALL=C sort -u |
    diff "${here}/licenses.txt" -; then
    echo "Error: the licences changed (< licenses.txt, > this build)." >&2
    echo "Update licenses.txt, run 'make spec', and build again." >&2
    exit 1
fi

echo "Checking that it runs"
version=$(rpm -qp --qf '%{version}' "${rpm_file}")
test "$("${unpacked}/usr/bin/mdterm" --version)" = "mdterm ${version}"
printf '# Title\n' > "${unpacked}/test.md"
"${unpacked}/usr/bin/mdterm" --export html "${unpacked}/test.md" > "${unpacked}/test.html"
grep -q '>Title<' "${unpacked}/test.html"

echo "Running rpmlint"
rpmlint "${rpm_file}" "${here}/rust-mdterm.spec"
echo "OK: ${rpm_file##*/}"
