---
name: editar-porfolio
description: Actualizar perfil, proyectos, certificaciones o ponencias en los JSON de gareda.github.io y regenerar sus páginas.
---

1. Lee «Editar datos» del README, el JSON afectado y `git status --short`. Conserva ediciones locales y el valor de `projectDetails`.
2. Usa solo datos suministrados o acreditados. Si faltan campos personales, usa marcadores. Para ficción exige `isExample: true`; nunca conviertas un ejemplo en logro por retirar su etiqueta. Omite clientes, compañeros y cifras sin permiso.
3. Respeta los identificadores, sectores y campos ingleses admitidos en `src/data/`. Para certificaciones guarda la insignia en `src/images/certifications/` e indica el nombre del archivo en `image`. No fabriques destinos HTTPS. Si falta la acreditación usa `[URL_DE_ACREDITACIÓN]`.
4. Ejecuta `python3 scripts/build.py` y `python3 -m unittest -v`. Comprueba las altas y bajas de HTML con `git status --short`, revisa las tarjetas y comunica qué falta confirmar. No edites HTML a mano ni publiques.
