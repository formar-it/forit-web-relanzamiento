# FORITrelanzamiento — web nueva de ForIT Software Factory

Sitio estático (17 páginas) generado con `build.py` a partir del diseño validado.
- `src/` diseños · `img/` imágenes · `build.py` arma `dist-staging/` y `dist-produccion/`
- `.docker/` contenedor Caddy que sirve el sitio, con la misma estructura que los demás proyectos de forit-main-host.

Deploy en forit-main-host:
    cd ~/projects/forit-web-relanzamiento/.docker && cp .env.example .env && docker compose up -d --build
El Caddy principal (~/stacks/caddy/Caddyfile) apunta el dominio al puerto FRONTEND_PORT.
