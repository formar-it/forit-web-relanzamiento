# Web estática de ForIT (relanzamiento): Caddy sirve los archivos ya armados.
FROM caddy:2-alpine
ARG SITE=staging
COPY .docker/web.Caddyfile /etc/caddy/Caddyfile
COPY dist-${SITE}/ /srv/
EXPOSE 4173
