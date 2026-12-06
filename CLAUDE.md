# Favent Solutions — web corporativa

Empresa de desarrollo de software, webs, apps y productos NFC y QR. **Favent** (favent.app, el canal de ventas B2B) es uno de sus productos propios.

## Este repositorio
- GitHub: `rodrignzlzz/FaventSolutions` (público), rama `main`. Publicado con **GitHub Pages** (rama `main`, carpeta raíz): cada push a `main` se publica en **https://www.faventsolutions.com** (`faventsolutions.com` redirige a `www`).
- **No borrar ni modificar el archivo `CNAME`** (contiene `www.faventsolutions.com`).
- Dominio en **Namecheap** (DNS de Namecheap): cuatro registros A de `@` a GitHub Pages (185.199.108–111.153), CNAME `www` → `rodrignzlzz.github.io.` y TXT `_github-pages-challenge-rodrignzlzz` (verificación del dominio en la cuenta de GitHub). El correo es **Namecheap Private Email** (MX, SPF, autodiscover, autoconfig, en «Mail Settings»): no tocar esos registros.
- Web estática de varias páginas, **generada con `python _src/build.py`** (sin dependencias). El resultado se guarda en el repositorio, porque GitHub Pages sirve los archivos tal cual. Ver «Cómo se construye».
- Vista local: `python -m http.server 5180` en esta carpeta (configurado en `.claude/launch.json`).
- Contacto: **WhatsApp +34 633 952 154** (`https://wa.me/34633952154`) e `info@favent.es`.

## Cómo se construye (6 dic 2026)
- **No editar a mano** los `index.html` de la raíz ni de `webs/`, `sectores/`, `nautica/`, `restaurantes/`, `alojamientos/`, `transporte-de-vehiculos/`, `proyectos/` y `piezas/`, ni `sitemap.xml`: los escribe `_src/build.py`. Cambiar la fuente y volver a generar.
- Fuentes:
  - `_src/catalogo.json`: los textos de webs, sectores, productos, packs y «más sectores». Viene del encargo del 6 dic 2026; no reescribirlo de memoria.
  - `_src/partes/*.html`: secciones escritas a mano (recorrido del restaurante, piezas, Favent, proceso, preguntas, contacto…).
  - `_src/build.py`: plantillas, cabecera, pie, menú, etiquetas y lista de proyectos (`PROJ`).
  - `assets/site.css` y `assets/site.js`: estilos y script comunes. El generador les pone un sello `?v=` para que el navegador no use una copia vieja.
- Rutas siempre desde la raíz (`/assets/…`, `/img/…`, `/fonts/…`).
- `_src/` no se publica (GitHub Pages ignora las carpetas que empiezan por `_`), pero **el repositorio es público**: no guardar en él nada que no se pueda enseñar.
- Capturas de los proyectos en `img/cap/*.webp` (escritorio 1200×750, móvil 520×1125). PDF en `pdf/` (ver «PDF»).

## Formulario de contacto por sector (6 dic 2026)
- Pedido por el dueño: sin tener que escribir. Primero un **desplegable con el sector** (los cuatro con catálogo, los 30 de «más sectores» y «Otro sector»); al elegirlo aparecen, en tarjetas y botones, **lo que se puede pedir en ese sector**: «Por dónde empezar» (servicio completo y los packs del sector), «Software para …» (sus productos, con un cuadradito de latón en los que ya funcionan), «Tu web» y «Piezas con QR y NFC». El comentario es opcional.
- Los datos salen de `_src/catalogo.json` y de `_src/pdf_nichos.json` (pasos de los PDF por nicho: buceo, rent a car, excursiones, beach clubs, peluquerías, talleres y gestoras, que sustituyen a los de `mas_sectores`). `form_data()` en `_src/build.py` los mete en la portada como JSON (`#f-data`) y escribe las opciones del desplegable. Las listas comunes (`F_START`, `F_WEB`, `F_PIEZAS`, `F_OTRO`) están en `build.py`.
- `/?sector=<id>#contacto` abre el formulario con el sector elegido (el botón «Pedir propuesta» de las páginas de sector lo usa).
- Se envía con **Web3Forms** a `info@favent.es` (clave pública en `assets/site.js`, la misma cuenta que favent.app). Si el envío falla, aparece el mismo mensaje ya escrito para mandarlo por WhatsApp o por email. Campo trampa `botcheck` contra robots.
- Al publicar la política de privacidad, mencionar Web3Forms como encargado del tratamiento.

## Detalles técnicos (6 dic 2026)
- Cada página lleva `og:image` (`img/og-image.jpg`, 1200×630, captura del inicio con el logotipo), `twitter:card`, icono de Apple (`img/apple-touch-icon.png`) y `site.webmanifest` (iconos `img/icon-192.png` e `img/icon-512.png`, sacados de `favicon.svg`). Si cambian, subir el `?v=` en `page()` de `_src/build.py`.
- La portada lleva datos estructurados (`ORG`, `ProfessionalService`, zona Mallorca). `404.html` es la página de «no encontrada» (sin indexar).
- Todos los enlaces de WhatsApp llevan el mensaje ya escrito con la página desde la que se escribe (`wa_link()`; `page()` los cambia solos).
- Títulos de sector cortos para Google: «Software para … | Favent Solutions».
- La portada ya no repite los proyectos (salen en «Webs» y en `/proyectos/`).

## Diseño: identidad «Señal» (rediseño del 5 dic 2026, paleta «Latón» del 6 dic 2026)
Parte de la base nocturna de favent.app, pero con identidad propia. Sistema definido en los tokens de `:root` de `assets/site.css`; no añadir valores sueltos.
- **Color: paleta «Latón»** (elegida por el dueño el 6 dic 2026 entre cuatro, porque el azul le parecía chillón; **no volver al azul `#2F81FF`**). Carbón neutro `#0F1114` (`--canvas`) y un solo acento, **latón `#C9A76B`** (`--sig`; al pasar el ratón `#D9BC88`; en texto pequeño `#DCC394`, `--sig-soft`). Texto `#EEEBE5` / `#CFCBC3` / `#A9A49A` / `#8C877D`. Sobre el latón, el texto va oscuro (`--sig-deep` `#1A1509`). En las pantallas claras el acento es `--s-accent` `#86662B` sobre `--s-tint` `#F3ECDD`. El **rosa `#FF4F9A`** (`--fv-pink`) solo aparece en la tarjeta del producto Favent (`.feat-prod`); `.logo-w` es la palabra «favent.» de Favent, no la de Solutions.
- **Sin resplandores ni degradados decorativos**: nada de halos, auras, texto con degradado ni vidrio de adorno. Profundidad con bordes finos (`--line`, `--line-2`, `--line-3`); sombra (`--shadow`) solo en lo que flota (menú, barra del móvil, pantallas dibujadas). El desenfoque de fondo solo en el menú y la barra del móvil, porque el contenido pasa por debajo.
- **Forma: el cuadrado redondeado** (el módulo de un QR), no la píldora: radios `--r-1` 6, `--r-2` 10, `--r-3` 14, `--r-4` 20. Los puntos de los titulares, las marcas de las listas y los pasos son cuadraditos. Favent usa el punto redondo; aquí no.
- **Símbolo**: «el módulo que emite» (`favicon.svg`, `<symbol id="mk">` y SVG en línea en `.sl-mark`), en latón sobre carbón. **Logotipo**: símbolo + «favent▪solutions» en Michroma, «solutions» en gris (`.sl`).
- **La placa del inicio** (`#piece`, `.piece-dev > .pq`, medida en `cqw`): una placa con QR y NFC dibujada en grande, sola a la derecha del titular. Es el único elemento llamativo de la página. Debajo, cuatro botones (`.mats`) cambian el material: **madera, metal, aluminio y PVC** (`data-mat`, variables `--pf`, `--pe`, `--pg`). Al entrar, el QR se dibuja módulo a módulo y pasa un brillo por la placa (solo `transform`); se para con el botón de pausa y con `prefers-reduced-motion`. Lleva «Ilustración de ejemplo» y el QR es decorativo. El antiguo campo de módulos (`#mods`, canvas) se quitó.
- **Composición**: todo alineado a la izquierda. Cabeceras de sección en dos columnas (titular a la izquierda, texto a la derecha, `.head`); preguntas y contacto en dos columnas con el titular fijo (`.split`). Sin etiquetas encima de los titulares, sin cadenas con «·», sin MAYÚSCULAS de adorno. Tarjetas (`.card`) solo cuando contienen una pantalla o una ilustración; el resto, filas con línea superior (`.plain`).
- **Tipografía**: Funnel Display (titulares y texto), Michroma (logotipos), Geist Mono solo para datos (cifras, URL y números de paso). Escala: `--t-cap` 12,5 · `--t-sm` 14 · `--t-ui` 15 · `--t-body` 17 (16 en móvil) · `--t-h3` 20 · `--t-h2` · `--t-h1`.
- **Botones**: `.btn` (48 px, radio 14) con `.btn-sig` (principal), `.btn-light` y `.btn-ghost`; `.btn-sm` 44 px. Todos responden al pulsar con `scale(.97)`.
- **Movimiento** (`--d-1` 120 ms pulsación, `--d-2` 180 ms estados, `--d-3` 280 ms desplazamientos; `--ease-out`): solo `transform` y `opacity`, nunca `transition: all`, hover solo con ratón (`@media (hover:hover) and (pointer:fine)`). Un único momento de entrada: el titular del inicio palabra a palabra y el escenario. El resto no entra con animación. Se mantienen: el bucle del recorrido del inicio (explica el producto), la frase que se enciende con el scroll, la línea de los pasos y las barras de las pantallas de ejemplo. Sin pantalla de carga. Todo quieto con `prefers-reduced-motion`.
- **Accesibilidad**: zonas de toque de 44 px, foco visible (`:focus-visible`), errores del formulario junto a cada campo con `aria-invalid`, `scroll-margin-top` en las secciones, `color-scheme: dark`.
- Las pantallas dibujadas son claras («pantallas encendidas») y llevan «Vista de ejemplo».
- **Piezas del catálogo** (en `assets/site.css`, bloque «Páginas del catálogo»): `.phero` y `.crumb` (cabecera de página interior), `.tag` y `.tag-ok` (etiquetas), `.cap-d`, `.cap-m` y `.duo` (marcos de las capturas), `.srows` (filas de acceso a sectores), `.wp`, `.ba` y `.tcv` (pieza de web: antes, ahora y tiempo, control y ventas), `details.prod` (producto que se abre al tocar), `.pack`, `.way` (pasos de «más sectores»), `.proj` (proyectos), `.dls` (descargas) y `.cta-in` (franja de contacto).
- Referencias de diseño usadas (skills instaladas en `~/.claude/skills` y `~/.claude/commands`): `frontend-design`, `ui-ux-pro-max`, `impeccable`, `web-interface-guidelines` y `emil-design-eng`.

## Estructura de la web (6 dic 2026)
- Páginas: `/` inicio · `/pdf/` (catálogos en PDF) · `/webs/` (las 9 piezas de web, antes y ahora, con su captura) · `/sectores/` (los cuatro sectores con catálogo y los 30 de «más sectores») · `/nautica/`, `/restaurantes/`, `/alojamientos/`, `/transporte-de-vehiculos/` (problemas, por dónde empezar, productos y packs) · `/proyectos/` · `/piezas/` (piezas físicas y qué es digitalizar).
- Menú: Webs, Sectores, Proyectos, Piezas y el botón «Hablemos». Barra del móvil: Webs, Sectores, Proyectos, Contacto. La web se usa **para enseñarla en el móvil durante una visita** y para que el cliente la vea después: comprobar siempre a 375 y 320 px.
- Inicio: titular y placa → recorrido del restaurante (`#stage`) → `#webs` → `#sectores` → `#proyectos` → `#piezas` (fotos de referencia) → `#favent` → `#proceso` → `#faq` → `#contacto`.
- Página de sector: cada producto es una fila que se abre (problema → mejora, y dentro tiempo, control, ventas y el detalle en tres puntos) con su etiqueta. Los packs no llevan precio (el catálogo no trae precios).
- Al añadir una página: función nueva en `_src/build.py`, añadirla a `main()` (que también escribe `sitemap.xml`) y al menú si toca.

## Ejemplos de web con reservas: Zafiro Boat (6 dic 2026)
- **El ejemplo de web con reservas es la de Zafiro Boat**, que es real y funciona entera (lo pidió el dueño): `https://zafiro-reservas.vercel.app/?lang=es` (constante `ZRES` en `_src/build.py`; se llega desde «Reservar ahora» en zafiroboat.com). Calendario con los días libres, horarios con precio, señal del 50 % con tarjeta (Stripe) y tres idiomas.
- **El dueño mandó quitar los conceptos de diseño (Marea Alta, Pedal Norte) y la demo «Lumen Boats» porque le parecen muy feos. No volver a ponerlos** en la web: ni sus páginas (`/conceptos/`, `/demo-reservas/`), ni sus capturas. Tampoco los PDF del encargo que los traen: se sustituyeron por los nuevos (ver «PDF»).
- Piezas de `/webs/`: la 5 (diseño a medida) enseña la portada de Zafiro; la 6, sus excursiones; la 7 y la 8, su web de reservas (`img/cap/zres-*.webp`: día y horarios, y pago de la señal); la 9 (agenda) va con una pantalla dibujada («Vista de ejemplo»), porque la agenda de Zafiro es privada y tiene datos de sus clientes. El campo `ejemplo` de `_src/catalogo.json` se cambió para que cada etiqueta diga lo que se ve.
- Las capturas `zres-*` se hicieron con Chrome sin ventana, eligiendo día y horario en la página y **sin enviar el formulario**. Es la web de un cliente: no hacer reservas de prueba en ella.

## Reglas del encargo del 6 dic 2026
- **Etiqueta en cada imagen**: «Proyecto real» solo en Sextante Capital (sextantecapital.com), North Luxury Transfers, Zafiro Boat (zafiroboat.com), favent.app y USA Auto Drivers (usaautodrivers.com). «Vista de ejemplo» en las pantallas dibujadas. (El encargo preveía también «Concepto de diseño · negocio ficticio» y «Demo · negocio ficticio»; esas imágenes ya no están en la web.)
- **«Ya funciona»** quiere decir que la pieza está hecha en la app de Favent (o en el proyecto de transporte de vehículos). Lo demás es **«A medida»** y no se presenta como hecho. Hoy: náutica 9 y 6, alojamientos 4 y 8, vehículos 8 y 5 (hechos en el software de USA Auto Drivers), restaurantes 0 y 12.
- **USA Auto Drivers (usaautodrivers.com)**: el software de transporte de vehículos es un proyecto real y **el dueño confirmó el 6 dic 2026 que se puede nombrar y enseñar**. Está en Proyectos (`PROJ`) y la página de transporte enseña sus capturas (`img/cap/usad-*.webp`, de los PDF del encargo). Las capturas llevan datos de prueba (DNI 12345678Z, nombres inventados) y lo dicen en la etiqueta y en el texto del proyecto.
- North Luxury Transfers va sin enlace: el encargo no trae su dirección web.
- **Fotos**: solo propias o con licencia. No usar fotos de North Luxury Transfers ni de Zafiro Boat fuera de sus capturas: son de esos clientes.
- **Vocabulario**: «quien recomienda» y «quien presta el servicio». No usar «comisionista», «prescriptor» ni «proveedor».

## PDF (6 dic 2026)
- El dueño pidió **PDF nuevos y que todos se puedan ver o descargar desde la web**. Los ocho de `pdf/` (`Favent-Solutions-Webs`, `-Nautica`, `-Restaurantes`, `-Alojamientos`, `-Transporte-de-vehiculos`, `-Mas-sectores`, `-Proyectos` y `-Piezas`) los genera **`python _src/pdfs.py`** desde `_src/catalogo.json`, la lista `PROJ` y `_src/partes/` (piezas, digitalización y la frase), con la identidad de la web (carbón y latón). Cada sección de la web tiene su PDF (pedido por el dueño el 6 dic 2026): al añadir una sección, añadir también su PDF. Sustituyen a los nueve PDF del encargo (marca rosa de favent.app), que siguen en la carpeta del encargo, fuera del repositorio.
- Formato: diapositivas de 1280 × 720 px (16:9, igual que los del encargo). Sector: portada, «lo que pasa hoy y por dónde empezar», índice, un producto por página, packs y contacto. Webs: una pieza por página con su captura. Más sectores: tres sectores por página. Proyectos: dos páginas por proyecto (texto con la captura doble, y el resto de capturas). Piezas: la placa en los cuatro materiales, una pieza dibujada por página, lo que tienen en común, las fotos de referencia (con su etiqueta) y «digitalizar es quitarle pasos».
- Cómo funciona: `pdfs.py` escribe páginas HTML temporales en `_src/_print/` (ignorada por git) con `assets/site.css` más sus propios estilos (constante `CSS`), las sirve en local e imprime con Chrome sin ventana. Hacen falta Chrome y Pillow. Las clases propias no deben chocar con las de la web (pasó con `.pn`). Al imprimir, Chrome aplica las reglas de pantalla estrecha de `site.css`: si se reutiliza una rejilla de la web (`.plain`, `.p-4`…), fijar sus columnas en `CSS`. Los QR dibujados los rellena `pdfs.py` con el mismo generador que `assets/site.js`. Se puede generar solo uno: `python _src/pdfs.py piezas` (claves: `webs`, `nautica`, `restaurantes`, `alojamientos`, `vehiculos`, `mas`, `proyectos`, `piezas`); así no cambian los binarios de los demás.
- **Orden**: `python _src/pdfs.py` y después `python _src/build.py`, porque la web lee de cada PDF sus páginas y su tamaño. Regenerar los PDF al cambiar el catálogo, las capturas o los estilos que comparten.
- En la web cada PDF es una fila `.dls` con dos botones: «Ver» (pestaña nueva) y «Descargar» (`download`). Están en la página de cada sector, en `/webs/`, en `/sectores/` (los cinco de sectores, `PDFS_SECT`), en `/proyectos/`, en `/piezas/` y todos juntos en **`/pdf/`** («Catálogos en PDF», enlazada desde el pie). La franja de descargas lleva `id="pdf"`. En el inicio, cada sección lleva el suyo: botón «Ver el PDF» en `#webs`, `#proyectos` y `#piezas` (`pdf_btn`) y el enlace «Ver los catálogos en PDF» en `#sectores`. La lista es `PDFS` en `_src/build.py`.
- Para revisar un PDF de verdad (no el HTML) se pueden pasar sus páginas a PNG con el lector de PDF de Windows (`Windows.Data.Pdf` desde PowerShell).

## Posicionamiento y contenido (5 dic 2026)
- **Lo principal es la digitalización de negocios y el aspecto premium de las piezas físicas ligadas a ella** (tarjetas NFC, placas de reseñas, cartas y catálogos con QR). Software, webs y apps son «lo que hay detrás de cada pieza», no el titular.
- **El recorrido de un restaurante de ejemplo** (opción elegida por el dueño el 5 dic 2026 entre cuatro; desde el 6 dic va justo debajo del inicio): placa de mesa con QR → carta en el móvil → reserva en la web → panel del dueño, sobre una línea que avanza de escena en escena (`#stage`, `.sc.s1`–`.s4`, bucle de 14 s; en reposo todo está encendido). Cada dispositivo es su propio contenedor (`.dev`) y dentro todo se mide en `cqw`. El negocio se llama «Cala Serena» y es ficticio; las URL de las pantallas son `tumarca.com`.
- **Piezas dibujadas en grande** (página `/piezas/`): tarjetas de visita NFC (anverso oscuro y reverso claro con QR), placa de reseñas con pegatina, y carta de mesa con etiqueta de producto. Cada vitrina es un `.shelf` (contenedor) y cada pieza un `.pz` medido en `cqw`; llevan «Ilustración de ejemplo» porque no son fotos. Debajo, cuatro filas `.plain.p-4` con lo que tienen en común.
- El dueño quiere una página **más visual y menos conceptual**, con **ejemplos concretos**: software a medida, QR que lleva a la carta, reserva de mesas, webs con base de datos y reservas integradas, landings. Los ejemplos son de negocios ficticios y van marcados como «Vista de ejemplo».
- **Titular y materiales** (confirmados por el dueño el 5 dic 2026): el titular del inicio es «Digitalizamos tu empresa» y las piezas se hacen en **madera, metal, aluminio y PVC**. No nombrar otros materiales ni acabados (metacrilato, grabado láser…) sin que el dueño los confirme.
- **Fotos de referencia** (`.shots`, en `#piezas` del inicio y en `/piezas/`): cuatro fotos de banco de imágenes de licencia libre en `img/ref-*.webp` (800×1000, 4:5), con la etiqueta «Fotos de referencia, de Pexels y Unsplash». No son piezas propias ni de otras empresas del sector: los pies describen solo lo que se ve. El dueño las irá cambiando por las suyas (mismo tamaño y nombre, o actualizar `src` y `alt`). Orígenes: `ref-qr-madera` Pexels 34006880, con el nombre del local grabado difuminado; `ref-tarjeta` Pexels 4066291 (cottonbro studio), con QR, NFC y «tu marca» añadidos igual (el QR lleva a faventsolutions.com); `ref-soporte` Pexels 7319170 (Angela Roma), con un QR, el símbolo NFC y «tu marca» en dorado añadidos sobre la foto (6 dic 2026, pedido por el dueño); `ref-qr-metal` Unsplash `ziUgQq8yAgw` (CHUTTERSNAP), con el texto del local difuminado. No usar fotos de producto de otras empresas ni imágenes sin licencia.
- El dueño pidió publicar los cambios directamente, sin pedir confirmación antes de cada push.
- El dueño quiere la web **elegante, seria y muy profesional**; el inicio, **sencillo pero llamativo** (6 dic 2026).

## Honestidad del contenido
- No inventar clientes, logos, cifras, reseñas ni testimonios. Los datos de las pantallas son de ejemplo y van marcados.
- Los QR dibujados son decorativos (no se pueden escanear).

## Pendientes
1. Email de contacto: `info@favent.es` (confirmado el 4 dic 2026). Valorar uno del dominio propio (p. ej. `info@faventsolutions.com`, ya hay Private Email).
2. Páginas legales: ya escritas (`build_legal()`: `/aviso-legal/` y `/privacidad/`, que incluye cookies: la web no usa ninguna). Se generan y se enlazan en el pie solo cuando estén rellenos `titular`, `nif` y `domicilio` en `LEGAL` (`_src/build.py`). Faltan esos datos del dueño.
5. Analítica sin cookies: poner en `GOATCOUNTER` el código de la cuenta de GoatCounter cuando el dueño la cree; la privacidad lo menciona sola.
6. Versión en inglés y en polaco (pedida el 6 dic 2026).
3. Fotos reales de las piezas propias (madera, metal, aluminio y PVC) para sustituir las de referencia de `img/`; ninguna de las actuales muestra aluminio ni PVC. El dueño las generará con Higgsfield.
4. Dirección web de North Luxury Transfers, para enlazarla en Proyectos.
