#!/bin/bash

echo "=== Welcome to the Metrop Deployment Tool ==="

if [ -f .env ]; then
    echo "[Info] Existing .env file found. Loading current values as defaults..."
    export $(grep -v '^#' .env | xargs)
fi

echo "[1/6] Set up plausible"

default_enable=${ENABLE_PLAUSIBLE:-y}
read -p "Do you want to enable plausible? (y/n) [$default_enable] : " input_enable
ENABLE_PLAUSIBLE="${input_enable:-$default_enable}"

plausible_url="${PLAUSIBLE_URL:-}"
if [ "$ENABLE_PLAUSIBLE" = "y" ]; then
    read -p "Give the url of the plausible server (eg: https://stats.mydomain.com) [${plausible_url}] : " input_url
    plausible_url="${input_url:-$plausible_url}"
fi

echo "[2/6] Give the API key"
default_carto="${CARTODB_API_KEY:-}"
read -p "Give the public API key of cartoDB [$default_carto] : " input_carto
CARTODB_API_KEY="${input_carto:-$default_carto}"

echo "[3/6] Set up PostgreSQL Database"
default_db_user="${POSTGRES_USER:-mon_user}"
read -p "PostgreSQL User [$default_db_user] : " input_db_user
POSTGRES_USER="${input_db_user:-$default_db_user}"

default_db_password="${POSTGRES_PASSWORD:-mon_password}"
read -p "PostgreSQL Password [$default_db_password] : " input_db_password
POSTGRES_PASSWORD="${input_db_password:-$default_db_password}"

echo "[4/6] Writing the .env file..."

cat << EOF > .env
ENABLE_PLAUSIBLE=$ENABLE_PLAUSIBLE
PLAUSIBLE_URL=$plausible_url
CARTODB_API_KEY=$CARTODB_API_KEY
POSTGRES_USER=$POSTGRES_USER
POSTGRES_PASSWORD=$POSTGRES_PASSWORD
POSTGRES_DB=$POSTGRES_DB
EOF

echo "[5/6] Creating the network..."
docker network inspect web-network >/dev/null 2>&1 || docker network create web-network

echo "[6/6] Starting..."
docker compose up -d --build

echo "=== Installation complete! ==="