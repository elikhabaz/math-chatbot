#!/bin/sh
set -u

install_from() {
  index_url="$1"
  trusted_host="$2"
  echo "Trying pip index: ${index_url}"
  pip install --no-cache-dir --upgrade pip \
    --index-url "${index_url}" \
    --trusted-host "${trusted_host}" \
    --retries 8 \
    --timeout 120 \
    || return 1
  pip install --no-cache-dir \
    --index-url "${index_url}" \
    --trusted-host "${trusted_host}" \
    --trusted-host files.pythonhosted.org \
    --retries 8 \
    --timeout 120 \
    -r requirements.txt \
    || return 1
  return 0
}

if [ -n "${PIP_INDEX_URL:-}" ]; then
  host="${PIP_TRUSTED_HOST:-$(echo "${PIP_INDEX_URL}" | sed -E 's#https?://([^/]+).*#\1#')}"
  install_from "${PIP_INDEX_URL}" "${host}"
  exit $?
fi

if install_from "https://pypi.org/simple" "pypi.org"; then
  exit 0
fi
if install_from "https://mirror-pypi.runflare.com/simple" "mirror-pypi.runflare.com"; then
  exit 0
fi
if install_from "https://mirrors.aliyun.com/pypi/simple/" "mirrors.aliyun.com"; then
  exit 0
fi
if install_from "https://pypi.tuna.tsinghua.edu.cn/simple" "pypi.tuna.tsinghua.edu.cn"; then
  exit 0
fi

echo "All pip indexes failed. Set PIP_INDEX_URL to a reachable PyPI mirror and rebuild."
exit 1
