# Etichack Desk (fork de GLPI 12) — image Apache + PHP 8.3
FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive \
    TZ=Europe/Paris

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      apache2 libapache2-mod-php8.3 \
      php8.3-cli php8.3-mysql php8.3-curl php8.3-gd php8.3-intl php8.3-mbstring \
      php8.3-bcmath php8.3-xml php8.3-zip php8.3-bz2 php8.3-ldap php8.3-opcache php-apcu \
      mariadb-client curl ca-certificates tzdata \
 && rm -rf /var/lib/apt/lists/*

# Apache : racine sur public/, réécriture vers index.php, en-têtes de sécurité
COPY docker/apache-etichack-desk.conf /etc/apache2/sites-available/000-default.conf
COPY docker/php-etichack-desk.ini /etc/php/8.3/apache2/conf.d/90-etichack-desk.ini
COPY docker/php-etichack-desk.ini /etc/php/8.3/cli/conf.d/90-etichack-desk.ini
RUN a2enmod rewrite headers \
 && echo 'ServerName localhost' > /etc/apache2/conf-available/servername.conf && a2enconf servername \
 && sed -ri 's/^ServerTokens .*/ServerTokens Prod/; s/^ServerSignature .*/ServerSignature Off/' /etc/apache2/conf-available/security.conf \
 && ln -sf /dev/stdout /var/log/apache2/access.log \
 && ln -sf /dev/stderr /var/log/apache2/error.log

# Code applicatif : propriété de root, en lecture seule pour www-data.
# Seul /var/glpi (configuration + données) est inscriptible et persisté.
COPY . /var/www/glpi
RUN printf "<?php\ndefine('GLPI_CONFIG_DIR', '/var/glpi/config');\ndefine('GLPI_VAR_DIR', '/var/glpi/files');\ndefine('GLPI_LOG_DIR', '/var/glpi/files/_log');\n" \
      > /var/www/glpi/config/local_define.php \
 && rm -rf /var/www/glpi/files/_* \
 && chown -R root:root /var/www/glpi \
 && chmod -R a+rX,go-w /var/www/glpi \
 && mkdir -p /var/glpi && chown www-data:www-data /var/glpi

COPY docker/entrypoint.sh /usr/local/bin/etichack-desk-entrypoint
COPY docker/cron.sh /usr/local/bin/etichack-desk-cron
RUN chmod 755 /usr/local/bin/etichack-desk-entrypoint /usr/local/bin/etichack-desk-cron

WORKDIR /var/www/glpi
VOLUME ["/var/glpi"]
EXPOSE 80

HEALTHCHECK --interval=30s --timeout=5s --start-period=120s --retries=3 \
  CMD curl -fsS -o /dev/null http://127.0.0.1/ || exit 1

ENTRYPOINT ["etichack-desk-entrypoint"]
CMD ["apache2ctl", "-D", "FOREGROUND"]
