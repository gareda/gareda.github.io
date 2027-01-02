# gareda.github.io

Porfolio estático en español. GitHub Pages sirve `index.html` desde la raíz. El resto de la web está en `src/`: datos en `src/data/`, páginas en `src/pages/`, fichas individuales en `src/pages/projects/`, estilos en `src/css/`, fuentes en `src/fonts/` e imágenes en `src/images/`. Los proyectos se muestran siempre sin filtro. El desplazamiento suave por anclas (`src/scroll.js`) usa JavaScript; sin él, los enlaces internos siguen funcionando de forma nativa.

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

- **Perfil** (`profile.json`): las propiedades del JSON están en inglés: `firstName`, `lastName`, `introduction`, `specialties`, `experience` y `socialLinks`. Cada elemento de `specialties` usa `role`; cada elemento de `experience`, `period`, `organization`, `position` y `description`. En `experience.description`, escribir `\n` para mostrar un salto de línea. Editar sus valores en español cuando corresponda. Para cambiar la foto, sustituir `src/images/photo.jpg` por un JPEG cuadrado.
- **Proyecto** (`projects.json`): usar las propiedades inglesas `isExample`, `id`, `name`, `summary`, `sector`, `responsibility` y `details`. Opcionales: `size`, `scope`, `classification` y `technologies` (lista de textos). El sector se muestra como metadato del proyecto. El detalle debe explicar problema, intervención y resultado verificable. Omitir clientes y métricas sin permiso.
- **Certificación** (`certifications.json`): indicar `isExample`, `name`, `issuer` e `image`; opcionales `date`, `status`, `expirationDate` y `url`. Guardar la insignia en `src/images/certifications/` y escribir solo el nombre en `image`, por ejemplo `azure-administrator.png` (PNG, JPEG, WebP o SVG; extensión en minúsculas, sin espacios). El generador comprueba que exista. Las cuatro insignias reales proceden de Credly; reservar `example.svg` para ficción. Usar una URL pública HTTPS de acreditación o `[URL_DE_ACREDITACIÓN]`. Si se omite, se muestra el marcador sin enlace. Comprobar en el emisor antes de afirmar vigencia.
- **Evento** (`events.json`): indicar `isExample`, `name` y `session`. Añadir cuando proceda `location`, `date`, `role`, `with` (p. ej. «Con [NOMBRE]», con consentimiento) y `url` HTTPS. Omitir `url` si falta.

`isExample` es booleano y obligatorio en las tres listas. Mantener `true` para ficción; usar `false` únicamente para información real confirmada. Antes de publicar, buscar marcadores con `git grep -nE '\[[A-Z_Ó]+\]|"isExample": true' -- src/data` una vez añadidos los archivos a Git. Retirar ejemplos si ya no se necesitan.

**Configuración** en `src/data/config.json`: `siteUrl` es la base pública HTTPS sin barra final para las vistas previas. Con `projectDetails: true` cada tarjeta de proyectos del inicio enlaza a `src/pages/projects/<id>.html`. Con `false`, regenerar para crear artículos sin enlace ni llamada a la acción y eliminar los detalles generados obsoletos. Revisar y versionar también las bajas. Esto no oculta el JSON. Proyectos, certificaciones y eventos se muestran en secciones de `index.html`; `src/pages/projects.html`, `src/pages/certifications.html` y `src/pages/events.html` se conservan como accesos de compatibilidad. Los HTML con la marca del generador están reservados a `scripts/build.py`. Los scripts y las pruebas Python están en `scripts/`.

El cambio de nombres de carpetas y fichas modifica las URL públicas de listados y detalles. Actualizar cualquier enlace externo que apunte a las rutas anteriores; no se generan redirecciones.

## Ciclo de cambios (SDLC)

1. **Planificar** en una rama corta: objetivo, páginas afectadas, datos autorizados, resultado esperado y posibles cambios de URL.
2. **Implementar**. Separar cambios editoriales de cambios de plantilla. Mantener los nombres de las cuatro rutas y los identificadores publicados. Para cambiar campos o configuración, actualizar en el mismo cambio lector, datos, pruebas y documentación. Conservar el valor del interruptor salvo decisión explícita.
3. **Revisar** en una solicitud de cambios. Inspeccionar `git status --short` y `git diff --cached`; comprobar que no se pierden perfiles, acreditaciones, etiquetas de ficción ni páginas ajenas. Pedir revisión explícita de cambios de diseño, configuración o datos personales. Se recomienda proteger `main` contra envíos directos.
4. **Probar**. Ejecutar build, pruebas y `git diff --cached --check`. Comparar capturas antes/después a 360, 768 y 1366 px; revisar zoom al 200 %, foco visible, Tab/Enter, salto al contenido, que todos los proyectos se muestren y que el regreso al listado funcione, tarjetas sin enlace, textos alternativos y contraste (4,5:1 para texto normal). Abrir los destinos externos en navegador. Bloquear la publicación ante regresiones o dudas de privacidad.
5. **Publicar**. En GitHub, comprobar *Settings → Pages → Deploy from a branch → main → / (root)*. Integrar la rama revisada con fuentes y HTML generado. GitHub Pages sirve los archivos ya construidos. Revisar el despliegue en Actions y abrir las cuatro rutas y un detalle si procede en https://gareda.github.io/. Si falla, revertir el cambio completo con `git revert` mediante otra solicitud y volver a verificar.
6. **Mantener**. Cada trimestre revisar acreditaciones, enlaces, datos pendientes y ejemplos. Al retirar una URL pública revisar referencias entrantes. Añadir una prueba por cada regresión corregida.

## Skills por prioridad

OpenCode descubre los `SKILL.md` de `.opencode/skills/`. Se pueden solicitar por nombre en el chat:

1. **`editar-porfolio`**: «Usa editar-porfolio para añadir este evento con los datos adjuntos». Protege el esquema y distingue ficción, datos pendientes y datos reales.
2. **`revisar-porfolio`**: «Usa revisar-porfolio antes de integrar la rama». Agrupa pruebas, accesibilidad, revisión visual y preparación de publicación. No publica por sí sola.
3. **Publicación en GitHub Pages**: seguir el paso 5 con autorización. Por ahora es una comprobación manual; no necesita otra skill ni credenciales adicionales en el proyecto.
