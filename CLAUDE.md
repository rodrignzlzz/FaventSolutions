# Favent Solutions — web corporativa

Empresa de desarrollo de software, webs, apps y productos NFC y QR. **Favent** (favent.app, el canal de ventas B2B) es uno de sus productos propios.

## Este repositorio
- GitHub: `rodrignzlzz/FaventSolutions` (público), rama `main`. Publicado con **GitHub Pages** (rama `main`, carpeta raíz): cada push a `main` se publica en **https://www.faventsolutions.com** (`faventsolutions.com` redirige a `www`).
- **No borrar ni modificar el archivo `CNAME`** (contiene `www.faventsolutions.com`).
- Dominio en **Namecheap** (DNS de Namecheap): cuatro registros A de `@` a GitHub Pages (185.199.108–111.153), CNAME `www` → `rodrignzlzz.github.io.` y TXT `_github-pages-challenge-rodrignzlzz` (verificación del dominio en la cuenta de GitHub). El correo es **Namecheap Private Email** (MX, SPF, autodiscover, autoconfig, en «Mail Settings»): no tocar esos registros.
- Web estática: un único `index.html` con CSS y JS en línea, sin build ni dependencias. Fuentes en `fonts/`. `robots.txt` y `sitemap.xml` en la raíz (actualizar `sitemap.xml` al añadir páginas).
- Vista local: `python -m http.server 5180` en esta carpeta (configurado en `.claude/launch.json`).
- El formulario de contacto abre un email ya escrito a `info@favent.es` (constante `CONTACT` en el script). Para enviarlo sin abrir el correo, conectar un servicio externo (Web3Forms, Formspree…).

## Diseño: identidad «Señal» (rediseño del 5 dic 2026)
Parte de la base nocturna de favent.app, pero con identidad propia. Sistema definido en los tokens de `:root` de `index.html`; no añadir valores sueltos.
- **Color**: carbón `#0B0F17` y un solo acento, **azul señal `#2F81FF`** (`--sig`; en texto pequeño `#7CB8FF`, `--sig-soft`). Texto `#E9EEF6` / `#C5CCD6` / `#A7B1C2` / `#8592A6`. Sobre el azul, el texto va oscuro (`--canvas-deep`): blanco sobre `#2F81FF` no llega a 4,5:1. El **rosa `#FF4F9A`** (`--fv-pink`) solo aparece en la tarjeta del producto Favent (`.feat-prod`); `.logo-w` es la palabra «favent.» de Favent, no la de Solutions.
- **Sin resplandores ni degradados decorativos**: nada de halos, auras, texto con degradado ni vidrio de adorno. Profundidad con bordes finos (`--line`, `--line-2`, `--line-3`); sombra (`--shadow`) solo en lo que flota (menú, barra del móvil, pantallas dibujadas). El desenfoque de fondo solo en el menú y la barra del móvil, porque el contenido pasa por debajo.
- **Forma: el cuadrado redondeado** (el módulo de un QR), no la píldora: radios `--r-1` 6, `--r-2` 10, `--r-3` 14, `--r-4` 20. Los puntos de los titulares, las marcas de las listas y los pasos son cuadraditos. Favent usa el punto redondo; aquí no.
- **Símbolo**: «el módulo que emite» (`favicon.svg`, `<symbol id="mk">` y SVG en línea en `.sl-mark`). **Logotipo**: símbolo + «favent▪solutions» en Michroma, «solutions» en `#A7B1C2` (`.sl`).
- **Campo de módulos** del inicio (`#mods`, canvas): es el único elemento llamativo de la página. Solo se dibuja mientras se ve; se para con el botón de pausa y con `prefers-reduced-motion`.
- **Composición**: todo alineado a la izquierda. Cabeceras de sección en dos columnas (titular a la izquierda, texto a la derecha, `.head`); preguntas y contacto en dos columnas con el titular fijo (`.split`). Sin etiquetas encima de los titulares, sin cadenas con «·», sin MAYÚSCULAS de adorno. Tarjetas (`.card`) solo cuando contienen una pantalla o una ilustración; el resto, filas con línea superior (`.plain`).
- **Tipografía**: Funnel Display (titulares y texto), Michroma (logotipos), Geist Mono solo para datos (cifras, URL y números de paso). Escala: `--t-cap` 12,5 · `--t-sm` 14 · `--t-ui` 15 · `--t-body` 17 (16 en móvil) · `--t-h3` 20 · `--t-h2` · `--t-h1`.
- **Botones**: `.btn` (48 px, radio 14) con `.btn-sig` (principal), `.btn-light` y `.btn-ghost`; `.btn-sm` 44 px. Todos responden al pulsar con `scale(.97)`.
- **Movimiento** (`--d-1` 120 ms pulsación, `--d-2` 180 ms estados, `--d-3` 280 ms desplazamientos; `--ease-out`): solo `transform` y `opacity`, nunca `transition: all`, hover solo con ratón (`@media (hover:hover) and (pointer:fine)`). Un único momento de entrada: el titular del inicio palabra a palabra y el escenario. El resto no entra con animación. Se mantienen: el bucle del recorrido del inicio (explica el producto), la frase que se enciende con el scroll, la línea de los pasos y las barras de las pantallas de ejemplo. Sin pantalla de carga. Todo quieto con `prefers-reduced-motion`.
- **Accesibilidad**: zonas de toque de 44 px, foco visible (`:focus-visible`), errores del formulario junto a cada campo con `aria-invalid`, `scroll-margin-top` en las secciones, `color-scheme: dark`.
- Las pantallas dibujadas son claras («pantallas encendidas») y llevan «Vista de ejemplo».
- Referencias de diseño usadas (skills instaladas en `~/.claude/skills` y `~/.claude/commands`): `frontend-design`, `ui-ux-pro-max`, `impeccable`, `web-interface-guidelines` y `emil-design-eng`.

## Posicionamiento y contenido (5 dic 2026)
- **Lo principal es la digitalización de negocios y el aspecto premium de las piezas físicas ligadas a ella** (tarjetas NFC, placas de reseñas, cartas y catálogos con QR). Software, webs y apps son «lo que hay detrás de cada pieza», no el titular.
- Orden de la página: inicio → `#digitalizacion` (qué es digitalizar) → `#piezas` (piezas premium) → frase → `#servicios` (lo digital detrás, con la lista de tecnologías al final) → `#favent` (producto propio) → `#proceso` → `#faq` → `#contacto`.
- **Inicio: el recorrido de un restaurante de ejemplo** (opción elegida por el dueño el 5 dic 2026 entre cuatro): placa de mesa con QR → carta en el móvil → reserva en la web → panel del dueño, sobre una línea que avanza de escena en escena (`#stage`, `.sc.s1`–`.s4`, bucle de 14 s; en reposo todo está encendido). Cada dispositivo es su propio contenedor (`.dev`) y dentro todo se mide en `cqw`. El negocio se llama «Cala Serena» y es ficticio; las URL de las pantallas son `tumarca.com`.
- **Piezas dibujadas en grande** (`#piezas`): tarjetas de visita NFC (anverso oscuro y reverso claro con QR), placa de reseñas con pegatina, y carta de mesa con etiqueta de producto. Cada vitrina es un `.shelf` (contenedor) y cada pieza un `.pz` medido en `cqw`; llevan «Ilustración de ejemplo» porque no son fotos. Debajo, cuatro filas `.plain.p-4` con lo que tienen en común.
- En `#servicios`, cuatro tarjetas con ejemplo: web con reservas y base de datos (citas), software a medida (panel), landing (apertura) y web corporativa o tienda.
- El dueño quiere una página **más visual y menos conceptual**, con **ejemplos concretos**: software a medida, QR que lleva a la carta, reserva de mesas, webs con base de datos y reservas integradas, landings. Los ejemplos son de negocios ficticios y van marcados como «Vista de ejemplo».
- **Titular y materiales** (confirmados por el dueño el 5 dic 2026): el titular del inicio es «Digitalizamos tu empresa» y las piezas se hacen en **madera, metal, aluminio y PVC**. No nombrar otros materiales ni acabados (metacrilato, grabado láser…) sin que el dueño los confirme.
- **Fotos de referencia** (`.shots`, al principio de `#piezas`): cuatro fotos de banco de imágenes de licencia libre en `img/ref-*.webp` (800×1000, 4:5), con la etiqueta «Fotos de referencia, de Pexels y Unsplash». No son piezas propias ni de otras empresas del sector: los pies describen solo lo que se ve. El dueño las irá cambiando por las suyas (mismo tamaño y nombre, o actualizar `src` y `alt`). Orígenes: `ref-qr-madera` Pexels 34006880; `ref-tarjeta` Pexels 4066291 (cottonbro studio); `ref-soporte` Pexels 7319170 (Angela Roma); `ref-qr-metal` Unsplash `ziUgQq8yAgw` (CHUTTERSNAP), con el texto del local difuminado. No usar fotos de producto de otras empresas ni imágenes sin licencia.
- El dueño pidió publicar los cambios directamente, sin pedir confirmación antes de cada push.

## Honestidad del contenido
- No inventar clientes, logos, cifras, reseñas ni testimonios. Los datos de las pantallas son de ejemplo y van marcados.
- Los QR dibujados son decorativos (no se pueden escanear).

## Pendientes
1. Email de contacto: `info@favent.es` (confirmado el 4 dic 2026). Valorar uno del dominio propio (p. ej. `info@faventsolutions.com`, ya hay Private Email).
2. Páginas legales (aviso legal, privacidad, cookies) y enlazarlas desde el pie.
3. Imagen social (`og:image`) e iconos PNG para Apple/Android a partir de `favicon.svg`.
4. Fotos reales de las piezas propias (madera, metal, aluminio y PVC) para sustituir las de referencia de `img/`; ninguna de las actuales muestra aluminio ni PVC.
