#!/usr/bin/env bash
set -u

# Read-only preflight for Zircon test tasks. It never starts processes, opens DBs,
# prints environment values, or creates files. Override paths with environment vars.
root=${ZIRCON_ROOT:-/workspace/zircon-qa-worktrees/m00-route-20261220}
hold=${ZIRCON_HOLD:-/workspace/zircon-qa-artifacts/goal-longrun/recovery-20261221-1406/HOLD}
hold2=${ZIRCON_HOLD_2:-/workspace/zircon-qa-control/HOLD}
auth=${ZIRCON_AUTHORIZATION_FILE:-/workspace/zircon-qa-control/TEST_AUTHORIZATION}
port=${ZIRCON_LOOPBACK_PORT:-17000}
require_live=${ZIRCON_REQUIRE_LIVE_PORT:-0}
status=ready

check() {
  local label=$1 result=$2 detail=$3
  printf "%-12s %-7s %s\n" "$label" "$result" "$detail"
  [[ $result == PASS ]] || status=blocked
}

if [[ -e "$hold" || -e "$hold2" ]]; then
  check HOLD BLOCKED "暂停标记存在"
else
  check HOLD PASS "未发现暂停标记"
fi
if [[ -f "$auth" && -r "$auth" ]]; then
  check AUTH PASS "授权文件存在且可读（内容不输出）"
else
  check AUTH BLOCKED "缺少当前工作机授权文件"
fi
if [[ -d "$root" && -r "$root" ]]; then
  check SOURCE PASS "隔离源码基线目录可读"
else
  check SOURCE BLOCKED "隔离源码基线目录不可读或不存在"
fi

for path in \
  "${ZIRCON_SYSTEM_DB_1:-$root/System.db}" \
  "${ZIRCON_SYSTEM_DB_2:-/workspace/zircon/System.db}" \
  "${ZIRCON_SYSTEM_DB_3:-/workspace/mir2ei/Database/System.db}" \
  "${ZIRCON_SYSTEM_DB_4:-/workspace/mir2ei/Data/System.db}"; do
  if [[ -f "$path" && -r "$path" ]]; then
    check DB PASS "System.db 路径可读: $path"
  else
    check DB BLOCKED "System.db 路径不可读或不存在: $path"
  fi
done

if [[ "$port" =~ ^[0-9]+$ && "$port" -ge 1024 && "$port" -le 65535 ]]; then
  if [[ "$require_live" == "1" ]]; then
    if (exec 3<>"/dev/tcp/127.0.0.1/$port") 2>/dev/null; then
      exec 3>&- 3<&-
      check LOOPBACK PASS "127.0.0.1:$port 可连接"
    else
      check LOOPBACK BLOCKED "127.0.0.1:$port 不可连接"
    fi
  else
    check LOOPBACK PASS "已配置隔离 loopback 端口 127.0.0.1:$port"
  fi
else
  check LOOPBACK BLOCKED "未提供有效的 loopback 端口配置"
fi

printf "verdict=%s\n" "$status"
[[ $status == ready ]]
