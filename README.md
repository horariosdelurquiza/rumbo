# Rumbo

Maqueta de una app para moverse por Buenos Aires: tren, subte, colectivo, avión, barco y turismo.

- Los trenes usan los horarios oficiales: Mitre, Sarmiento, Roca, San Martín, Belgrano Sur y Tren de la Costa (Trenes Argentinos), Belgrano Norte (Ferrovías) y Urquiza (cuadro de invierno 2026 de Metrovías). Colectivo, avión, barco y turismo figuran como «Próximamente».
- Para actualizar los horarios de tren: bajar los PDF de cada ramal (los links están en `fuente/herramientas/leer_trenes.py`), correr `python -I fuente/herramientas/leer_trenes.py CARPETA_DE_LOS_PDF` y volver a armar.
- El subte muestra el primer y el último tren de cada línea, del horario oficial de la Ciudad (https://buenosaires.gob.ar/subte/horarios-del-servicio, una imagen que se actualiza cada tanto; la cargada es de octubre de 2026). Para actualizarlo, se pasan los horarios a mano a `SUBTE`, en `fuente/fuente.html`.
- No es una app oficial.
- Al mandar el link por WhatsApp aparece `og.png`, con el título y el texto que están en `fuente/armar.py`. La imagen se arma desde `fuente/imagen-link/armar.html`: con la carpeta servida en la compu, se le saca una foto de 1200 x 630, por ejemplo con `msedge --headless=new --window-size=1200,630 --screenshot=og.png URL_DE_armar.html`.
- La página se arma desde `fuente/`: `python fuente/armar.py` escribe `index.html`.
- Tiene una contraseña de entrada. En `fuente/acceso.json` se guarda solo su huella, nunca la contraseña (este repositorio es público). Para cambiarla: `python fuente/herramientas/codigo_acceso.py NUEVA` y volver a armar. Para sacarla: borrar `fuente/acceso.json` y volver a armar. Es un cartel, no una cerradura: la comprobación se hace en el navegador, así que alguien que sepa mirar el código de la página la puede saltear.
