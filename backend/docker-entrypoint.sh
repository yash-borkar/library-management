#!/bin/sh
set -e
if [ -n "$DATABASE_URL" ]; then
  case "$DATABASE_URL" in
    mongodb+srv:*)
      echo "Skipping replica-set bootstrap (managed MongoDB / mongodb+srv)"
      ;;
    *)
      if [ "${SKIP_REPLICA_INIT:-}" = "true" ]; then
        echo "Skipping replica-set bootstrap (SKIP_REPLICA_INIT=true)"
      else
        node scripts/init-replica.mjs
      fi
      ;;
  esac
  npx prisma db push --accept-data-loss --skip-generate
  npx prisma db seed || true
fi
exec node dist/index.js
