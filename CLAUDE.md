# Favent Solutions — web corporativa

Empresa de desarrollo de software, webs, apps y productos NFC y QR. **Favent** (favent.app, el canal de ventas B2B) es uno de sus productos propios.

## Este repositorio
- GitHub: `rodrignzlzz/FaventSolutions` (público), rama `main`. Publicado con **GitHub Pages** (rama `main`, carpeta raíz): cada push a `main` se publica en **https://www.faventsolutions.com** (`faventsolutions.com` redirige a `www`).
- **No borrar ni modificar el archivo `CNAME`** (contiene `www.faventsolutions.com`).
- Dominio en **Namecheap** (DNS de Namecheap): cuatro registros A de `@` a GitHub Pages (185.199.108–111.153), CNAME `www` → `rodrignzlzz.github.io.` y TXT `_github-pages-challenge-rodrignzlzz` (verificación del dominio en la cuenta de GitHub). El correo es **Namecheap Private Email** (MX, SPF, autodiscover, autoconfig, en «Mail Settings»): no tocar esos registros.
- Web estática: un único `index.html` con CSS y JS en línea, sin build ni dependencias. Fuentes en `fonts/`. `robots.txt` y `sitemap.xml` en la raíz (actualizar `sitemap.xml` al añadir páginas).
- Vista local: `python -m http.server 5180` en esta carpeta (configurado en `.claude/launch.json`).
- El formulario de contacto abre un email ya escrito a `info@favent.es` (constante `CONTACT` en el script). Para enviarlo sin abrir el correo, conectar un servicio externo (Web3Forms, Formspree…).

## Diseño: identidad «Señal» (4 dic 2026)
Parte de la base nocturna de favent.app (`favent-web-main/DESIGN.md`, identidad E), pero con identidad propia para diferenciarse de Favent:
- **Azul señal `#2F81FF`** (`--sig`; en texto pequeño `#7CB8FF`, `--sig-soft`) en lugar del rosa: punto de los titulares, etiquetas, marcas de las listas, línea de los pasos, círculo de los botones `.bk` y botón principal del inicio (`.btn-sig`). **Cian `#22D3EE`** (`--cyan`) solo como segunda luz del resplandor.
- **El módulo cuadrado** (como el de un QR) es el motivo propio: los puntos son cuadraditos con brillo azul (`.dot`, `.eb::before`, listas, logotipo) y los pasos son cuadrados redondeados. Favent usa el punto redondo; aquí no.
- **Símbolo**: «el módulo que emite», un cuadradito azul con dos ondas (NFC) dentro de una baldosa oscura (`favicon.svg`, `<symbol id="mk">` y SVG en línea en `.sl-mark`). **Logotipo**: símbolo + «favent▪solutions» en Michroma, «solutions» en `#A7B1C2` (`.sl`).
- **Campo de módulos** en el inicio (`#mods`, canvas): rejilla de cuadraditos que se encienden en azul. Se para con el botón de pausa y con `prefers-reduced-motion`.
- El **rosa `#FF4F9A`** (`--fv-pink`) solo aparece dentro de la tarjeta del producto Favent (`.feat-prod`), porque es su marca. `.logo-w` es la palabra «favent.» de Favent, no la de Solutions.
- Todo en carbón `#0B0F17`; texto `#E9EEF6` / `#A7B1C2` / `#8592A6`. Menú flotante en píldora, cabeceras centradas con etiqueta en píldora, tarjetas `#0F141E` en rejilla.
- Funnel Display (titulares y texto), Geist Mono (etiquetas, datos), Michroma (logotipos).
- Las pantallas dibujadas son claras («pantallas encendidas») y llevan «Vista de ejemplo».
- Movimiento: pantalla de carga con el símbolo, titulares palabra a palabra, texto de botones que rueda, botón que se rellena en azul (`.bk`), entradas al bajar (`.rv`). Todo quieto con `prefers-reduced-motion`.

## Honestidad del contenido
- No inventar clientes, logos, cifras, reseñas ni testimonios. Los datos de las pantallas son de ejemplo y van marcados.
- Los QR dibujados son decorativos (no se pueden escanear).

## Pendientes
1. Email de contacto: `info@favent.es` (confirmado el 4 dic 2026). Valorar uno del dominio propio (p. ej. `info@faventsolutions.com`, ya hay Private Email).
2. Páginas legales (aviso legal, privacidad, cookies) y enlazarlas desde el pie.
3. Imagen social (`og:image`) e iconos PNG para Apple/Android a partir de `favicon.svg`.
4. Fotos reales de productos NFC/QR cuando existan.
