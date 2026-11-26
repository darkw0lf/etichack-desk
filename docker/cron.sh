#!/bin/sh
# Etichack Desk — exécution des tâches automatiques (équivalent de la crontab GLPI)
# Lancé par le service « cron » du docker-compose, avec la même image que l'application.
set -eu

APP_DIR=/var/www/glpi
INTERVAL="${ETICHACK_CRON_INTERVAL:-60}"

echo "[etichack-desk-cron] Attente de l'initialisation par le conteneur applicatif..."
until [ -f /var/glpi/config/config_db.php ] \
  && runuser -u www-data -- php "$APP_DIR/bin/console" --no-interaction db:is_up_to_date >/dev/null 2>&1; do
  sleep 10
done

echo "[etichack-desk-cron] Démarré (toutes les ${INTERVAL}s)."
while true; do
  runuser -u www-data -- php "$APP_DIR/front/cron.php" || echo "[etichack-desk-cron] cron.php a échoué (code $?)"
  sleep "$INTERVAL"
done
