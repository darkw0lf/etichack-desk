#!/bin/bash
# Exécuté une seule fois par l'image officielle MariaDB à la création de la base.
# Autorise l'utilisateur applicatif à lire les fuseaux horaires (fonction « timezones » de GLPI).
docker_process_sql --database=mysql <<EOSQL
GRANT SELECT ON mysql.time_zone_name TO '${MARIADB_USER}'@'%';
FLUSH PRIVILEGES;
EOSQL
