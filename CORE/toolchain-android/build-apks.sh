#!/usr/bin/env bash
# CIRVALT MODULE
# ID: CV-P01-NETWORK-ef37bae1-8dca-4892-ae84-31605bf92f3f
# DOMAIN: NETWORK
# PURPOSE: android/build-apks.sh
# CIRVALT MODULE: CV-NETWORK-SECTION-e0f1b40c-a624-4fac-b6eb-6014e4ca8434 | Responsabilidade: android/build-apks.sh. Mantenha esta lógica neste módulo e conecte outros domínios por contratos explícitos.
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ANDROID="$ROOT/CORE/toolchain-android"
if command -v gradle >/dev/null 2>&1; then
  GRADLE=(gradle)
elif [[ -x "$ANDROID/gradlew" ]]; then
  GRADLE=("$ANDROID/gradlew")
else
  echo "Gradle não encontrado. Abra este repositório no GitHub Codespaces." >&2
  exit 1
fi
cd "$ANDROID"
"${GRADLE[@]}" --no-daemon :app:assembleMobileDebug :app:assembleAdminDebug
mkdir -p "$ROOT/IMPACT/evidence/apks"
cp app/build/outputs/apk/mobile/debug/app-mobile-debug.apk "$ROOT/apks/CIRVALT-ONE-mobile-debug.apk"
cp app/build/outputs/apk/admin/debug/app-admin-debug.apk "$ROOT/apks/CIRVALT-ONE-admin-debug.apk"
(cd "$ROOT/IMPACT/evidence/apks" && sha256sum CIRVALT-ONE-mobile-debug.apk CIRVALT-ONE-admin-debug.apk | tee SHA256SUMS)
echo "APK debug copiados para $ROOT/apks/"
