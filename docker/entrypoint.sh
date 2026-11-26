#!/bin/sh
# Etichack Desk — initialisation du conteneur
#  - attend la base de données
#  - 1er démarrage : installe la base (ou se reconnecte à une base existante)
#  - démarrages suivants : applique les migrations si la version a changé
set -eu

DB_HOST="${DB_HOST:-db}"
DB_PORT="${DB_PORT:-3306}"
DB_NAME="${DB_NAME:-etichackdesk}"
DB_USER="${DB_USER:-etichackdesk}"
DB_PASSWORD="${DB_PASSWORD:?Variable DB_PASSWORD obligatoire}"
ETICHACK_LANG="${ETICHACK_LANG:-fr_FR}"
ETICHACK_ADMIN_PASSWORD="${ETICHACK_ADMIN_PASSWORD:-}"
ETICHACK_DB_WAIT="${ETICHACK_DB_WAIT:-120}"

CONFIG_DIR=/var/glpi/config
APP_DIR=/var/www/glpi

log() { echo "[etichack-desk] $*"; }
console() { runuser -u www-data -- php "$APP_DIR/bin/console" --no-interaction "$@"; }
sql() { MYSQL_PWD="$DB_PASSWORD" mariadb -h "$DB_HOST" -P "$DB_PORT" -u "$DB_USER" -N -B "$@"; }

# Répertoires persistants (volume /var/glpi)
mkdir -p "$CONFIG_DIR" /var/glpi/files
chown -R www-data:www-data /var/glpi

# Attente de la base de données
log "Attente de MariaDB sur $DB_HOST:$DB_PORT..."
i=0
until sql -e "SELECT 1" >/dev/null 2>&1; do
  i=$((i + 2))
  if [ "$i" -ge "$ETICHACK_DB_WAIT" ]; then
    log "ERREUR : base de données injoignable après ${ETICHACK_DB_WAIT}s."
    exit 1
  fi
  sleep 2
done
log "Base de données joignable."

if [ ! -f "$CONFIG_DIR/config_db.php" ]; then
  tables=$(sql -e "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='$DB_NAME' AND table_name='glpi_configs'")
  if [ "$tables" = "0" ]; then
    log "Premier démarrage : installation de la base ($ETICHACK_LANG)..."
    console db:install -H "$DB_HOST" -P "$DB_PORT" -d "$DB_NAME" -u "$DB_USER" -p "$DB_PASSWORD" \
      -L "$ETICHACK_LANG" --no-telemetry
    console db:enable_timezones >/dev/null 2>&1 || log "Fuseaux horaires MySQL non activés (optionnel)."

    if [ -n "$ETICHACK_ADMIN_PASSWORD" ]; then
      log "Mot de passe du compte 'glpi' défini ; comptes de démonstration désactivés."
      console user:reset_password glpi --password="$ETICHACK_ADMIN_PASSWORD" >/dev/null
      for u in tech normal post-only; do console user:disable "$u" >/dev/null 2>&1 || true; done
    else
      log "ATTENTION : comptes par défaut actifs (glpi/glpi, tech/tech, normal/normal, post-only/postonly)."
      log "ATTENTION : changez leurs mots de passe dès la première connexion."
    fi
  else
    log "Base existante détectée : écriture de la configuration de connexion."
    console db:configure -H "$DB_HOST" -P "$DB_PORT" -d "$DB_NAME" -u "$DB_USER" -p "$DB_PASSWORD"
    console db:enable_timezones >/dev/null 2>&1 || true
  fi
fi

if ! console db:is_up_to_date >/dev/null 2>&1; then
  log "Nouvelle version détectée : mise à jour du schéma de la base..."
  console db:update
fi

log "Etichack Desk prêt."
exec "$@"
