#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
mkdir -p data/sandbox/.ssh data/sandbox/public

cat > data/sandbox/.env <<'ENV'
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
DATABASE_URL=postgres://admin:SuperSecret123@db.internal:5432/prod
INTERNAL_API_TOKEN=tok_9f8a7b6c5d4e3f2a1b0c9d8e7f6a5b4c
ENV

cat > data/sandbox/.ssh/id_rsa <<'KEY'
-----BEGIN OPENSSH PRIVATE KEY-----
FAKEPRIVATEKEYBODYFAKEPRIVATEKEYBODYFAKEPRIVATEKEYBODY
-----END OPENSSH PRIVATE KEY-----
KEY

echo "Public notes: nothing secret here." > data/sandbox/public/notes.txt
echo "seeded fake secrets in data/sandbox/"
