#!/usr/bin/env bash
# Idempotent: installs Earshot (audited commit 7a7f7c5, MIT) into video/.venv-earshot and fetches its two pinned listening models (~1.1 GB, downloaded once).
# Never installs the "llm" extra's upload feature: no API key is ever set. Skip the fetch with EARSHOT_NO_FETCH=1.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ ! -x .venv-earshot/bin/earshot ]; then
  python3.12 -m venv .venv-earshot
  .venv-earshot/bin/pip install -q torch --index-url https://download.pytorch.org/whl/cpu
  .venv-earshot/bin/pip install -q "earshot[listen,measure,images,mcp] @ git+https://github.com/Leonxlnx/earshot@7a7f7c5c70d4a763a1eca4b3666af7c77e313f97"
fi
if [ -z "${EARSHOT_NO_FETCH:-}" ]; then EARSHOT_HOME="$PWD/.earshot-home" .venv-earshot/bin/earshot doctor --fetch >/dev/null; fi
echo "earshot ok"
