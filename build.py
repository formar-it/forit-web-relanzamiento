#!/usr/bin/env python3
"""Arma el sitio estático de forit.ar a partir de los diseños del lienzo.
Uso: python3 build.py [staging|produccion]
"""
import json, os, re, shutil, sys, html
from datetime import date

MODE = sys.argv[1] if len(sys.argv) > 1 else "staging"
BASE = "https://forit.ar" if MODE == "produccion" else "https://nuevo.forit.ar"
CANON = "https://forit.ar"   # la URL canónica siempre apunta a la definitiva
ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
OUT = os.path.join(ROOT, "dist-" + MODE)
BLOB = json.load(open(os.path.join(ROOT, "blobmap.json")))
CAL = "https://cal.com/forit-software/30min"
WA = "https://wa.me/5491169072681"
WA_TXT = WA + "?text=Hola%2C%20quiero%20consultar%20por%20un%20desarrollo"

# página de diseño -> (ruta, título Google, descripción Google, nombre corto para migas)
PAGES = {
 "Main": ("/", "Software a medida en Buenos Aires, Argentina y Latinoamérica | ForIT",
   "Software Factory en Buenos Aires: apps, sistemas de gestión y automatización con IA para pymes de Argentina y Latinoamérica. Agendá una reunión.", "Inicio"),
 "Servicio": ("/servicios/", "Servicios IT para empresas en Buenos Aires | ForIT",
   "Software a medida, IA para empresas, outsourcing, staffing IT y hosting para pymes de Argentina y Latinoamérica. Agendá una reunión.", "Servicios"),
 "IAEmpresas": ("/ia-para-empresas/", "IA para empresas en Buenos Aires: automatización de procesos | ForIT",
   "Automatizamos carga de datos, atención al cliente con bots, controles y reportes con inteligencia artificial. Empezamos chico y sin riesgos.", "IA para empresas"),
 "DesarrolloSoftware": ("/desarrollo-de-software/", "Desarrollo de software a medida en Buenos Aires | ForIT",
   "Apps y sistemas de gestión hechos a la medida de tu empresa: el producto y los datos son tuyos, sin licencias. Desde Buenos Aires, Argentina para el mundo.", "Desarrollo de software"),
 "OutsourcingIT": ("/outsourcing-it/", "Outsourcing IT: tu equipo de desarrollo | ForIT",
   "Alquilá un equipo de desarrollo por horas mensuales (tech lead, PM y developers) que gestiona tu proyecto de punta a punta.", "Outsourcing IT"),
 "StaffingIT": ("/staffing-it/", "Staffing IT en Buenos Aires: talento ready-to-work | ForIT",
   "Sumá a tu empresa talento IT entrenado en proyectos reales, listo para trabajar. Desde Buenos Aires, Argentina para el mundo.", "Staffing IT"),
 "Hosting": ("/hosting/", "Hosting para tu software | ForIT Buenos Aires",
   "Alojamos el software que desarrollamos: un solo proveedor para el desarrollo, el alojamiento y las actualizaciones.", "Hosting"),
 "Caso": ("/casos/amia/", "Caso AMIA: software de selección de personal a medida | ForIT",
   "Software de reclutamiento (ATS) a medida para el servicio de empleo de AMIA: candidatos, vacantes, pagos y reportes en un solo sistema.", "AMIA"),
 "CasoLaLiga": ("/casos/la-liga/", "Caso La Liga: app para gestionar torneos de fútbol | ForIT",
   "App mobile para una liga de fútbol infantil: fixture, resultados en vivo, fichajes y pagos de cuotas de 150 clubes en una sola app.", "La Liga"),
 "CasoElClick": ("/casos/el-click/", "Caso El Click: tienda online a medida sin comisiones | ForIT",
   "Plataforma de venta de bolsones agroecológicos, autoadministrable y sin costos extras por venta, con pedidos y entrega semanal.", "El Click"),
 "CasoMontessori": ("/casos/montessori-sunrise/", "Caso Montessori Sunrise: app de gestión escolar | ForIT",
   "App de gestión escolar: observación de cada niño, actividades de los guías, comunicación con las familias y cobro de cuotas.", "Montessori Sunrise"),
 "CasoQualityTravel": ("/casos/quality-travel/", "Caso Quality Travel: plataforma de reservas de viajes | ForIT",
   "Plataforma dinámica y autoadministrable de venta de tours, itinerarios y circuitos para operadores turísticos.", "Quality Travel"),
 "CasoEstacionR": ("/casos/estacion-r/", "Caso Estación R: plataforma de cursos online | ForIT",
   "Plataforma para vender, administrar y dictar cursos online sincrónicos y asincrónicos, con pagos integrados.", "Estación R"),
 "CasoZLE": ("/casos/zle-store/", "Caso ZLE Store: plataforma de venta mayorista a medida | ForIT",
   "Tienda online mayorista a medida: pedidos, remitos, stock en varios locales y depósitos, usuarios y permisos, y app para el depósito.", "ZLE Store"),
 "Nosotros": ("/nosotros/", "Nosotros: software factory en Buenos Aires | ForIT",
   "Somos una software factory de Buenos Aires que desde 2022 construye apps, sistemas de gestión y automatizaciones para pymes y organizaciones.", "Nosotros"),
 "Contacto": ("/contacto/", "Contacto | ForIT Software Factory",
   "Agendá una reunión de 30 minutos, escribinos por WhatsApp o dejanos tu consulta. Te armamos una propuesta a medida.", "Contacto"),
}
CASOS_IDX = ("/casos/", "Casos de éxito: software a medida funcionando | ForIT",
   "Apps, tiendas online y sistemas de gestión que ForIT construyó para pymes y organizaciones de distintos rubros.", "Casos de éxito")
SERVICE_PAGES = {"IAEmpresas", "DesarrolloSoftware", "OutsourcingIT", "StaffingIT", "Hosting"}

ORG = {
  "@context": "https://schema.org", "@type": ["Organization", "ProfessionalService"],
  "@id": CANON + "/#org", "name": "ForIT Software Factory", "url": CANON + "/",
  "logo": CANON + "/img/forit-logo.svg", "slogan": "Conectamos Futuros",
  "description": "Desarrollo de software a medida, servicios IT y automatización de procesos con IA.",
  "telephone": "+5491169072681", "email": "forit@fundacionformar.ar",
  "areaServed": ["Buenos Aires", "AR", "Latinoamérica"],
  "address": {"@type": "PostalAddress", "addressLocality": "Buenos Aires", "addressCountry": "AR"},
  "sameAs": ["https://www.linkedin.com/company/forit-software-factory/"]}

def url_of(name):
    return PAGES[name][0]

def fix_links(s):
    s = s.replace('href="Main.dc.html#casos" style="font-size:18px; font-weight:800; color:#6A46E0">Ver todos los casos',
                  'href="/casos/" style="font-size:18px; font-weight:800; color:#6A46E0">Ver todos los casos')
    s = s.replace('<a href="Caso.dc.html" style="font-size:18px; font-weight:800; color:#6A46E0">Ver todos los casos',
                  '<a href="/casos/" style="font-size:18px; font-weight:800; color:#6A46E0">Ver todos los casos')
    def rep(m):
        name, anchor = m.group(1), m.group(2) or ""
        return 'href="%s%s"' % (url_of(name), anchor)
    s = re.sub(r'href="([A-Za-z]+)\.dc\.html(#[^"]*)?"', rep, s)
    s = re.sub(r'/_blob/([0-9a-f]{32})', lambda m: "/img/" + BLOB[m.group(1)], s)
    # links externos: agenda y WhatsApp en pestaña nueva
    s = re.sub(r'<a ([^>]*?)href="(https://calendar\.app\.google/[^"]+|https://cal\.com/[^"]+|https://wa\.me/[^"]+|https://www\.linkedin\.com/[^"]+)"',
               r'<a \1href="\2" target="_blank" rel="noopener"', s)
    # botón flotante de WhatsApp con mensaje precargado
    s = s.replace('<a class="wa" href="%s"' % WA, '<a class="wa" href="%s"' % WA_TXT)
    return s

MENU_CSS = """
/* ===== MENÚ DE CELULAR ===== */
.mmenu{display:none}
.mmenu:target{display:flex;position:fixed;inset:0;z-index:60;flex-direction:column;gap:6px;padding:88px 24px 32px;background:#0F0A24F7;backdrop-filter:blur(10px);animation:mmIn .25s ease both}
@keyframes mmIn{from{opacity:0;translate:0 -10px}}
.mmenu a{color:#EBECF0;text-decoration:none;font-size:22px;font-weight:800;padding:14px 4px;border-bottom:1px solid #2D1D6B}
.mmenu a.btn-prim{border:0;margin-top:18px;justify-content:center;color:#FFFFFF}
.mmenu .cerrar{position:absolute;top:14px;right:20px;width:44px;height:44px;border-radius:12px;border:1.5px solid #FFFFFF59;display:flex;align-items:center;justify-content:center;font-size:28px;line-height:1;padding:0}
@media (min-width:601px){.mmenu:target{display:none}}
.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
"""
MENU_HTML = """
  <nav id="menu" class="mmenu" aria-label="Menú">
    <a class="cerrar" href="#cerrar" aria-label="Cerrar menú">×</a>
    <a href="/servicios/">Servicios</a>
    <a href="/casos/">Casos de éxito</a>
    <a href="/#como">Cómo trabajamos</a>
    <a href="/nosotros/">Nosotros</a>
    <a href="/contacto/">Contacto</a>
    <a class="btn-prim" href="%s" target="_blank" rel="noopener">Agendá una reunión</a>
  </nav>
""" % CAL

def head(path, title, desc, extra_ld):
    canon = CANON + path
    robots = '<meta name="robots" content="noindex, nofollow">' if MODE != "produccion" else '<meta name="robots" content="index, follow">'
    lds = [ORG] + extra_ld
    ld = "\n".join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in lds)
    return f"""<!doctype html>
<html lang="es-AR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{robots}
<link rel="canonical" href="{canon}">
<link rel="icon" href="/img/forit-isotipo.svg" type="image/svg+xml">
<meta name="theme-color" content="#0F0A24">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_AR">
<meta property="og:site_name" content="ForIT Software Factory">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{CANON}/img/og-forit.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="{CANON}/img/og-forit.png">
{ld}
"""

def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": CANON + p}
                                for i, (n, p) in enumerate(items)]}

def faq_ld(s):
    qs = re.findall(r'<summary[^>]*>(.*?)</summary><p[^>]*>(.*?)</p>', s, re.S)
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": html.unescape(re.sub('<[^>]+>', '', q)),
                            "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub('<[^>]+>', '', a))}} for q, a in qs]}

def convert(src_html, path, title, desc, ld):
    s = src_html
    style = re.search(r'<helmet>(.*?)</helmet>', s, re.S).group(1)
    body = re.search(r'</helmet>\s*(.*?)\s*</x-dc>', s, re.S).group(1)
    style = style.replace('</style>', MENU_CSS + '</style>')
    body = body.replace('</header>', '</header>\n' + MENU_HTML, 1)
    # imágenes: carga diferida salvo logo y portada
    n = [0]
    def lazy(m):
        n[0] += 1
        tag = m.group(0)
        if n[0] <= 2 or 'loading=' in tag:
            return tag
        return tag.replace('<img ', '<img loading="lazy" decoding="async" ', 1)
    body = re.sub(r'<img [^>]*>', lazy, body)
    out = head(path, title, desc, ld) + style.strip() + "\n</head>\n<body>\n" + body + "\n</body>\n</html>\n"
    return fix_links(out)

def write(path, content):
    d = os.path.join(OUT, path.strip("/"))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(content)

def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, "img"), os.path.join(OUT, "img"))
    urls = []
    for name, (path, title, desc, short) in PAGES.items():
        s = open(os.path.join(SRC, name + ".dc.html")).read()
        ld = []
        if path != "/":
            trail = [("Inicio", "/")]
            if name in SERVICE_PAGES or name == "Servicio":
                if name != "Servicio": trail.append(("Servicios", "/servicios/"))
            if path.startswith("/casos/"): trail.append(("Casos de éxito", "/casos/"))
            trail.append((short, path))
            ld.append(crumbs(trail))
        if name in SERVICE_PAGES:
            ld.append({"@context": "https://schema.org", "@type": "Service", "name": short,
                       "description": desc, "provider": {"@id": CANON + "/#org"},
                       "areaServed": ["Buenos Aires", "Argentina", "Latinoamérica"], "url": CANON + path})
        if name == "Main":
            ld.append(faq_ld(s))
        if name == "Contacto":
            s = fix_form(s)
        write(path, convert(s, path, title, desc, ld))
        urls.append(path)
    # índice de casos, armado con la sección de casos de la home
    main_src = open(os.path.join(SRC, "Main.dc.html")).read()
    write(CASOS_IDX[0], convert(casos_index(main_src), CASOS_IDX[0], CASOS_IDX[1], CASOS_IDX[2],
                                [crumbs([("Inicio", "/"), ("Casos de éxito", "/casos/")])]))
    urls.append(CASOS_IDX[0])
    # 404
    s404 = page_404(main_src)
    open(os.path.join(OUT, "404.html"), "w").write(convert(s404, "/404", "Página no encontrada | ForIT", "La página que buscás no existe.", []).replace(
        '<meta name="robots" content="index, follow">', '<meta name="robots" content="noindex">'))
    # robots, sitemap, llms
    if MODE == "produccion":
        bots = "\n".join("User-agent: %s\nAllow: /\n" % b for b in ["GPTBot", "OAI-SearchBot", "ClaudeBot", "PerplexityBot", "Google-Extended"])
        robots = "User-agent: *\nAllow: /\n\n" + bots + "\nSitemap: %s/sitemap.xml\n" % CANON
    else:
        robots = "# Sitio de prueba: no indexar\nUser-agent: *\nDisallow: /\n"
    open(os.path.join(OUT, "robots.txt"), "w").write(robots)
    today = date.today().isoformat()
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append("  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>" % (CANON, u, today))
    sm.append("</urlset>")
    open(os.path.join(OUT, "sitemap.xml"), "w").write("\n".join(sm) + "\n")
    open(os.path.join(OUT, "llms.txt"), "w").write(llms())
    print("OK", MODE, len(urls), "páginas en", OUT)

def fix_form(s):
    # el campo de presupuesto todavía tiene rangos sin definir [0.000]: se oculta hasta tener los valores
    s = re.sub(r'\s*<div class="campo"><label for="f-presu">.*?</div>', '', s, flags=re.S)
    s = s.replace('<form class="vidrio rv"', '<form id="form-contacto" data-endpoint="/api/contacto" class="vidrio rv"')
    s = s.replace('<input id="f-nombre" type="text"', '<input id="f-nombre" name="nombre" required type="text"')
    s = s.replace('<input id="f-empresa" type="text"', '<input id="f-empresa" name="empresa" type="text"')
    s = s.replace('<input id="f-mail" type="email"', '<input id="f-mail" name="mail" required type="email"')
    s = s.replace('<select id="f-servicio">', '<select id="f-servicio" name="servicio">')
    s = s.replace('<textarea id="f-msg" rows="4">', '<textarea id="f-msg" name="mensaje" rows="4">')
    s = s.replace('<button class="btn-prim" type="button">Enviar consulta</button>',
        '<input type="text" name="sitio_web" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px">'
        '<button class="btn-prim" type="submit">Enviar consulta</button>'
        '<p id="form-estado" role="status" style="margin:0; font-size:16px; color:#EBECF0"></p>')
    s = s.replace('</x-dc>', FORM_JS + '</x-dc>')
    return s

FORM_JS = """<script>
(function(){
  var f=document.getElementById('form-contacto'); if(!f) return;
  var st=document.getElementById('form-estado');
  f.addEventListener('submit',function(e){
    e.preventDefault();
    if(f.sitio_web.value) return;
    var d={}; new FormData(f).forEach(function(v,k){d[k]=v});
    st.textContent='Enviando…';
    fetch(f.dataset.endpoint,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)})
      .then(function(r){ if(!r.ok) throw 0;
        f.innerHTML='<h2 style="margin:0; font-size:28px; font-weight:900">¡Gracias! Recibimos tu consulta.</h2><p style="margin:0; font-size:18px">Te respondemos a la brevedad. Si querés, agendá ya una reunión de 30 minutos.</p><a class="btn-prim" href="%s" target="_blank" rel="noopener">Agendá una reunión</a>'; })
      .catch(function(){ st.innerHTML='No pudimos enviar la consulta. Escribinos por <a href="%s" target="_blank" rel="noopener">WhatsApp</a> o a forit@fundacionformar.ar.'; });
  });
})();
</script>
""" % (CAL, WA_TXT)

def casos_index(main_src):
    s = main_src
    for tag in ["PORTADA", "CLIENTES", "SERVICIOS", "CÓMO TRABAJAMOS", "TESTIMONIOS", "PREGUNTAS FRECUENTES"]:
        s = re.sub(r'\s*<!-- %s[^>]*-->\s*<section.*?</section>' % re.escape(tag), '\n', s, count=1, flags=re.S)
    s = s.replace('<h2 id="casos-t" class="grad-text"', '<h1 id="casos-t" class="grad-text"', 1)
    s = re.sub(r'(<h1 id="casos-t"[^>]*>.*?)</h2>', r'\1</h1>', s, count=1, flags=re.S)
    s = re.sub(r'\s*<a href="(/casos/|Caso\.dc\.html|Main\.dc\.html#casos)" style="font-size:18px; font-weight:800; color:#6A46E0">Ver todos los casos →</a>', '', s, count=1)
    s = s.replace('href="#casos"', 'href="/casos/"').replace('href="#servicios"', 'href="/servicios/"').replace('href="#como"', 'href="/#como"').replace('href="#preguntas"', 'href="/#preguntas"')
    return s

def page_404(main_src):
    s = main_src
    for tag in ["PORTADA", "CLIENTES", "SERVICIOS", "CÓMO TRABAJAMOS", "CASOS DE ÉXITO", "TESTIMONIOS", "PREGUNTAS FRECUENTES"]:
        s = re.sub(r'\s*<!-- %s[^>]*-->\s*<section.*?</section>' % re.escape(tag), '\n', s, count=1, flags=re.S)
    s = s.replace('<!-- CIERRE -->', '''<!-- 404 -->
  <section style="background:#0F0A24"><div class="wrap" style="padding-top:120px; padding-bottom:40px; display:flex; flex-direction:column; gap:20px">
    <p class="eyebrow">Error 404</p>
    <h1 class="grad-text" style="margin:0; font-size:52px; line-height:1.1; font-weight:900">No encontramos esta página</h1>
    <p style="margin:0; font-size:21px; line-height:1.6; color:#EBECF0">Puede que la dirección haya cambiado. Volvé al <a href="/">inicio</a> o mirá nuestros <a href="/servicios/">servicios</a> y <a href="/casos/">casos de éxito</a>.</p>
  </div></section>
  <!-- CIERRE -->''')
    s = s.replace('href="#casos"', 'href="/casos/"').replace('href="#servicios"', 'href="/servicios/"').replace('href="#como"', 'href="/#como"').replace('href="#preguntas"', 'href="/#preguntas"')
    return s

def llms():
    L = ["# ForIT Software Factory", "",
         "> Software factory de Buenos Aires, Argentina, que trabaja para todo el mundo. Desarrolla software a medida (apps, sistemas de gestión, tiendas online), automatización de procesos con IA, outsourcing y staffing IT, y hosting. Lema: Conectamos Futuros.", "",
         "Contacto: agenda de reuniones %s · WhatsApp +54 9 11 6907-2681 · forit@fundacionformar.ar" % CAL, "",
         "## Servicios"]
    for n in ["Servicio", "DesarrolloSoftware", "IAEmpresas", "OutsourcingIT", "StaffingIT", "Hosting"]:
        p = PAGES[n]; L.append("- [%s](%s%s): %s" % (p[3], CANON, p[0], p[2]))
    L += ["", "## Casos de éxito"]
    for n in ["CasoZLE", "Caso", "CasoLaLiga", "CasoElClick", "CasoMontessori", "CasoQualityTravel", "CasoEstacionR"]:
        p = PAGES[n]; L.append("- [%s](%s%s): %s" % (p[3], CANON, p[0], p[2]))
    L += ["", "## Empresa", "- [Nosotros](%s/nosotros/)" % CANON, "- [Contacto](%s/contacto/)" % CANON,
          "- [Preguntas frecuentes](%s/#preguntas)" % CANON, ""]
    return "\n".join(L)

if __name__ == "__main__":
    main()
