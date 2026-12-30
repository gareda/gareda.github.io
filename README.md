# gareda.github.io

Porfolio estático en español. GitHub Pages sirve `index.html` desde la raíz. El resto de la web está en `src/`: datos en `src/data/`, páginas en `src/pages/`, fichas individuales en `src/pages/projects/`, estilos en `src/css/`, fuentes en `src/fonts/` e imágenes en `src/images/`. Solo el filtro por sector usa JavaScript (`src/filters.js`); sin él se muestran todos los proyectos. No hay animaciones ni bibliotecas de terceros en ejecución.

## Desarrollar y comprobar

Desde la raíz, con Python 3.10 o posterior (en Alpine, paquete `python3`), sin instalar módulos:

```sh
python3 scripts/build.py
python3 -m unittest -v
python3 -m http.server 8000 --bind 127.0.0.1
```

Abrir http://127.0.0.1:8000/ y detener el servidor con Ctrl+C. También se puede abrir `index.html` con Live Server. Al editar JSON o plantillas, volver a ejecutar el build y recargar. Las pruebas comparan el HTML con las fuentes, comprueban navegación, recursos internos, ejemplos, acreditaciones y ambas modalidades de detalle en un directorio temporal. No comprueban la vigencia de los títulos ni la disponibilidad de páginas externas.

## Editar datos

Editar `src/data/*.json` en UTF-8, sin HTML ni comentarios. El orden de las listas es el de presentación. Duplicar una entrada del mismo tipo, separar con coma, editar, generar y comprobar. Incluir el HTML regenerado en el mismo cambio. Nunca guardar secretos, ni siquiera en campos ocultos: todo el repositorio puede ser público.

- **Perfil** (`profile.json`): las propiedades del JSON están en inglés: `firstName`, `lastName`, `introduction`, `biography`, `specialties`, `experience` y `socialLinks`. Cada elemento de `specialties` usa `icon`, `role`, `title` y `description`; cada elemento de `experience`, `period`, `organization`, `position` y `description`. Editar sus valores en español cuando corresponda. Para cambiar la foto, sustituir `src/images/photo.jpg` por un JPEG cuadrado.
- **Proyecto** (`projects.json`): usar las propiedades inglesas `isExample`, `id`, `name`, `summary`, `sector`, `responsibility` y `details`. Opcionales: `size`, `scope`, `classification` y `technologies` (lista de textos). Reutilizar la misma grafía de sector para agrupar filtros. El detalle debe explicar problema, intervención y resultado verificable. Omitir clientes y métricas sin permiso.
- **Certificación** (`certifications.json`): indicar `isExample`, `name`, `issuer` e `image`; opcionales `date`, `status`, `expirationDate` y `url`. Guardar la insignia en `src/images/certifications/` y escribir solo el nombre en `image`, por ejemplo `azure-administrator.png` (PNG, JPEG, WebP o SVG; extensión en minúsculas, sin espacios). El generador comprueba que exista. Las cuatro insignias reales proceden de Credly; reservar `example.svg` para ficción. Usar una URL pública HTTPS de acreditación o `[URL_DE_ACREDITACIÓN]`. Si se omite, se muestra el marcador sin enlace. Comprobar en el emisor antes de afirmar vigencia.
- **Evento** (`events.json`): indicar `isExample`, `name` y `session`. Añadir cuando proceda `location`, `date`, `role`, `with` (p. ej. «Con [NOMBRE]», con consentimiento) y `url` HTTPS. Omitir `url` si falta.

`isExample` es booleano y obligatorio en las tres listas. Mantener `true` para ficción; usar `false` únicamente para información real confirmada. Antes de publicar, buscar marcadores con `git grep -nE '\[[A-Z_Ó]+\]|"isExample": true' -- src/data` una vez añadidos los archivos a Git. Retirar ejemplos si ya no se necesitan.

**Configuración** en `src/data/config.json`: `siteUrl` es la base pública HTTPS sin barra final para las vistas previas. Con `projectDetails: true` cada tarjeta enlaza a `src/pages/projects/<id>.html`. Con `false`, regenerar para crear artículos sin enlace ni llamada a la acción y eliminar los detalles generados obsoletos. Revisar y versionar también las bajas. Esto no oculta el JSON. Las rutas públicas de listados son `src/pages/projects.html`, `src/pages/certifications.html` y `src/pages/events.html`; el inicio sigue en `index.html`. Los HTML con la marca del generador están reservados a `scripts/build.py`. Los scripts y las pruebas Python están en `scripts/`.

El cambio de nombres de carpetas y fichas modifica las URL públicas de listados y detalles. Actualizar cualquier enlace externo que apunte a las rutas anteriores; no se generan redirecciones.

### Sincronizar la trayectoria desde LinkedIn

El flujo `.github/workflows/linkedin-experience.yml` procesa y actualiza **solo la rama `v2`**; nunca envía cambios de perfil a `main`. Consulta la API oficial cada día a las **06:23 UTC** y usa los scripts Python de `scripts/`. Para no afectar el sitio de producción, deja GitHub Pages publicando desde `main` / `/(root)` y no cambies su fuente a `v2`. LinkedIn prepara los datos en segundo plano, así que los cambios pueden tardar en aparecer. La sincronización reemplaza `experience` con cargos, empresas y fechas de LinkedIn, en el orden de la API; conserva descripciones editoriales si coinciden empresa, cargo y fecha inicial, y omite descripción y ubicación de LinkedIn. Un error o una respuesta sin puestos detiene la ejecución sin guardar una trayectoria vacía.

La configuración inicial requiere acceso a la portabilidad de LinkedIn para miembros del **Espacio Económico Europeo y Suiza**, una autorización de LinkedIn y un token de GitHub para publicar los cambios.

#### A. Crear la aplicación y autorizar LinkedIn

1. Inicia sesión en LinkedIn y abre [LinkedIn Developers → Create app](https://www.linkedin.com/developers/apps/new). Crea una aplicación nueva; por ejemplo, `Porfolio Daniel`.
2. En **LinkedIn Page**, pega la URL exacta de la página predeterminada de portabilidad:

   ```text
   https://www.linkedin.com/company/member-data-portability-member-default-company
   ```

   Selecciona la sugerencia **Member Data Portability (Member-Only Default Company Page)**. Ese es el nombre que puede mostrar LinkedIn; la documentación oficial usa el nombre **Member Data Portability (Member) Default Company**. No crees una página de empresa propia. Si no aparece la sugerencia, comprueba que pegaste la URL en el campo **LinkedIn Page** del formulario **Create app**, no en la búsqueda general de LinkedIn. La página también se puede abrir directamente con la URL anterior.
3. Completa los demás campos obligatorios, carga el logotipo, acepta las condiciones y crea la aplicación. La página asociada se establece al crear la aplicación. Si ya creaste una aplicación vinculada a otra página, crea otra nueva con la página predeterminada.
4. En la aplicación, abre **Products**. Solicita **Member Data Portability API (Member)** y acepta sus condiciones. Comprueba que aparezca entre los productos añadidos.
5. Abre [OAuth Token Tools](https://www.linkedin.com/developers/tools/oauth), elige **Create token**, selecciona esa aplicación y el permiso `r_dma_portability_self_serve`. Pulsa **Request access token**, inicia sesión si hace falta y acepta el consentimiento (**Allow**). Copia el token generado; no lo compartas ni lo añadas al repositorio. Instrucciones oficiales: [Member Data Portability (Member)](https://learn.microsoft.com/en-us/linkedin/dma/member-data-portability/member-data-portability-member).

#### B. Guardar los secretos de GitHub

En el repositorio, abre **Settings → Secrets and variables → Actions → New repository secret** y crea:

- `LINKEDIN_ACCESS_TOKEN`: el token que acabas de generar en LinkedIn.
- `PAGES_SYNC_TOKEN`: un token de GitHub fine-grained para que Actions pueda enviar los HTML y los datos regenerados.

Para crear `PAGES_SYNC_TOKEN`, abre [GitHub → Fine-grained personal access tokens → Generate new token](https://github.com/settings/personal-access-tokens/new), ponle un nombre y una caducidad, limita **Repository access** a **Only select repositories → gareda.github.io**, y concede **Repository permissions → Contents → Read and write**. Genera el token y guárdalo de inmediato como secreto: GitHub no vuelve a mostrar el valor completo.

#### C. Probar, activar y mantener

1. Integra los scripts y las pruebas en `v2`. Para que GitHub Actions ejecute el horario diario, el archivo de workflow también debe existir en la rama predeterminada del repositorio: GitHub solo activa eventos `schedule` definidos allí. Aunque esa definición esté en `main`, cada ejecución hace checkout de `v2` y solo envía commits a `v2`; nunca modifica el perfil en `main`. Mantén GitHub Pages en **Settings → Pages → Deploy from a branch → `main` → `/(root)`** para que producción no sirva la rama de pruebas.
2. Abre **Actions → Sincronizar trayectoria de LinkedIn → Run workflow** y elige la rama `v2`. `push_v2` viene marcado: el flujo crea un commit con los cambios en `v2` para que puedas descargarlos. Ese push **no actualiza ni sobrescribe `main`**. Después, en tu equipo, trae el commit con `git fetch origin v2` y `git pull --ff-only origin v2` estando en tu rama local `v2`. Si solo quieres probar sin guardar un commit remoto, desmarca `push_v2`; el flujo igual genera y adjunta el artefacto `vista-previa-v2-…`, que dura 3 días y no es un despliegue público. Descomprímelo y revisa el sitio con `python3 -m http.server 8000 --bind 127.0.0.1` desde la carpeta extraída. También puedes revisar localmente los datos sincronizados con `python3 scripts/sync_linkedin.py` y `git diff -- src/data/profile.json`; configura el token solo en tu entorno local y nunca lo guardes en el repositorio.
3. Tanto las ejecuciones manuales con `push_v2` marcado como las programadas envían commits únicamente a `v2`. Con GitHub Pages publicando desde `main`, estos commits no cambian producción. Para publicar posteriormente, revisa y pasa los cambios de `v2` a `main` por el proceso normal de integración. `PAGES_SYNC_TOKEN` necesita permiso `Contents: Read and write` para que el workflow pueda crear el commit en `v2`.
4. Los cargos, empresas y periodos sincronizados se hacen públicos en el porfolio. LinkedIn puede tardar en preparar la información; un resultado sin puestos se considera incompleto y no borra el contenido existente.
5. Los tokens caducan. Si LinkedIn deja de autorizar, genera un token nuevo en OAuth Token Tools y reemplaza el secreto `LINKEDIN_ACCESS_TOKEN`. Si vence o revocas el token de GitHub, crea otro fine-grained y actualiza `PAGES_SYNC_TOKEN`. Para detener las ejecuciones, desactiva el workflow desde **Actions**.

La sincronización automática envía directamente a `v2`; no la habilites si una regla de protección impide estos envíos. No relajes las protecciones de la rama para habilitarla: en ese caso, mantén la prueba manual sin publicar y lleva los cambios por revisión.

## Ciclo de cambios (SDLC)

1. **Planificar** en una rama corta: objetivo, páginas afectadas, datos autorizados, resultado esperado y posibles cambios de URL.
2. **Implementar**. Separar cambios editoriales de cambios de plantilla. Mantener los nombres de las cuatro rutas y los identificadores publicados. Para cambiar campos o configuración, actualizar en el mismo cambio lector, datos, pruebas y documentación. Conservar el valor del interruptor salvo decisión explícita.
3. **Revisar** en una solicitud de cambios. Inspeccionar `git status --short` y `git diff --cached`; comprobar que no se pierden perfiles, acreditaciones, etiquetas de ficción ni páginas ajenas. Pedir revisión explícita de cambios de diseño, configuración o datos personales. Se recomienda proteger `main` contra envíos directos. La sincronización de LinkedIn es opcional: si la protección bloquea sus envíos, usa la prueba manual sin publicar y revisa los cambios por la vía habitual.
4. **Probar**. Ejecutar build, pruebas y `git diff --cached --check`. Comparar capturas antes/después a 360, 768 y 1366 px; revisar zoom al 200 %, foco visible, Tab/Enter, salto al contenido, filtro y vuelta, tarjetas sin enlace, textos alternativos y contraste (4,5:1 para texto normal). Abrir los destinos externos en navegador. Bloquear la publicación ante regresiones o dudas de privacidad.
5. **Publicar**. En GitHub, comprobar *Settings → Pages → Deploy from a branch → main → / (root)*. Integrar la rama revisada con fuentes y HTML generado. GitHub Pages sirve los archivos ya construidos. Revisar el despliegue en Actions y abrir las cuatro rutas y un detalle si procede en https://gareda.github.io/. Si falla, revertir el cambio completo con `git revert` mediante otra solicitud y volver a verificar.
6. **Mantener**. Cada trimestre revisar acreditaciones, enlaces, datos pendientes y ejemplos. Al retirar una URL pública revisar referencias entrantes. Añadir una prueba por cada regresión corregida.

## Skills por prioridad

OpenCode descubre los `SKILL.md` de `.opencode/skills/`. Se pueden solicitar por nombre en el chat:

1. **`editar-porfolio`**: «Usa editar-porfolio para añadir este evento con los datos adjuntos». Protege el esquema y distingue ficción, datos pendientes y datos reales.
2. **`revisar-porfolio`**: «Usa revisar-porfolio antes de integrar la rama». Agrupa pruebas, accesibilidad, revisión visual y preparación de publicación. No publica por sí sola.
3. **Publicación en GitHub Pages**: seguir el paso 5 con autorización. La sincronización de LinkedIn no cambia la configuración de Pages ni omite la revisión de cambios de código.
