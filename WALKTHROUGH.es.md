[English](WALKTHROUGH.md) · **Español** · [中文](WALKTHROUGH.zh-CN.md) · [Русский](WALKTHROUGH.ru.md)

# Kiwilaser Installer: paso a paso, para Windows

Cómo instalar el firmware personalizado (CFW) Kiwilaser en una caja Pandora Box DX, Saga DX o CX con Windows: guía paso a paso con imágenes.

Esta guía es para personas que no están acostumbradas a usar computadoras. Tómese su tiempo. Cada paso dice qué verá, en qué debe hacer clic y qué no debe hacer.

**La tarjeta original solo se lee. Nunca se modifica.** Guárdela bien: es la que vino con su caja.

**Nota sobre el idioma:** el programa instalador muestra sus botones y pantallas en inglés. En esta guía los nombres de los botones se escriben en inglés, en negrita, para que coincidan exactamente con lo que ve en pantalla.

Kiwilaser está en **alfa**. Hacer una tarjeta ya ha funcionado en un PC real con Windows. Crear recomps en Windows (vea el paso 9) todavía no se ha confirmado en un PC real con Windows.

---

## Lo que necesita

- Un PC con Windows 10 o Windows 11.
- La **tarjeta SD original** de su caja Pandora, y una segunda tarjeta vacía o una memoria USB. Una memoria USB se borra al crear la tarjeta, así que use una que no necesite.
- Un lector de tarjetas para el PC, si el PC no tiene ranura para tarjetas SD.
- Una buena conexión a internet para la descarga.

---

## Paso 1: Descargar e iniciar el instalador

1. Abra la [página de descargas del instalador](https://github.com/Kiwi-Laser/installer/releases/latest).
2. Haga clic en **Kiwilaser-Installer-Windows.zip**. Pesa unos 650 MB.
3. Cuando termine la descarga, busque el archivo. Normalmente está en la carpeta **Descargas**.
4. Haga **clic derecho** sobre el archivo zip y elija **Extract All...** (Extraer todo). Haga clic en **Extract** (Extraer).

   Use la carpeta completa que se crea. No ejecute el programa desde dentro del archivo zip.
5. Abra la carpeta nueva y **haga doble clic en "Kiwilaser Installer"**.

**Si Windows dice "Windows protected your PC" (Windows protegió su PC):** es normal. El instalador es nuevo y no lo firma una empresa, así que Windows todavía no lo conoce. Haga clic en **More info** (Más información) y luego en **Run anyway** (Ejecutar de todas formas).

---

## Paso 2: La primera pantalla

![La primera pantalla del instalador](screenshots/guide-01-first-page.png)

La primera pantalla tiene seis botones grandes y dos botones pequeños abajo a la izquierda.

| Botón | Para qué sirve |
|---|---|
| **Make a new kiwilaser card** (Crear una tarjeta kiwilaser nueva) | Crea una tarjeta nueva para su caja, a partir de su tarjeta original. Use este primero. |
| **Store** (Tienda) | Añade puertos y juegos, y consigue versiones nuevas, para una tarjeta que ya tiene. Vea el paso 9. |
| **Add games to a kiwilaser card** (Añadir juegos a una tarjeta kiwilaser) | Copia más juegos de su tarjeta original a una tarjeta que ya creó. |
| **Build the newest RetroArch** (Compilar el RetroArch más nuevo) | Compila en este PC la versión más nueva de RetroArch. Tarda un rato. |
| **Repair a kiwilaser card** (Reparar una tarjeta kiwilaser) | Para una tarjeta que vuelve a iniciar el menú antiguo de la caja. |
| **Normal monitor or CRT TV** (Monitor normal o TV CRT) | Cambia una tarjeta terminada entre la versión normal y la versión CRT (TV). |
| **Report a problem** (Informar de un problema), abajo a la izquierda | Crea un archivo para nosotros si algo sale mal. Vea el paso 12. |
| **Preview videos** (abajo a la izquierda) | Abre la guía para añadir vídeos de vista previa con Skraper. Vea el paso 10. |

Abajo siempre dice: **"Your original card is only read, never changed."** (Su tarjeta original solo se lee, nunca se modifica.)

Para una primera tarjeta, haga clic en **Make a new kiwilaser card**.

---

## Paso 3: Elegir las dos tarjetas

![Elegir las dos tarjetas](screenshots/guide-02-choose-cards.png)

Esta pantalla tiene tres partes.

**a) "Has your original card already been patched by Pandory?"** (¿Ya le ha puesto Pandory un parche a su tarjeta original?)
- Elija **No, it is as it came with the box** (No, está como vino con la caja) si su tarjeta es la de la caja, sin cambios. La mayoría de las personas elige esto.
- Elija **Yes** (Sí) solo si alguien ya puso un programa de Pandory en su tarjeta. Entonces el instalador toma los archivos originales de la carpeta llamada `pandory_backups` que está en esa tarjeta. Si esa carpeta no está en la tarjeta, el instalador se lo dice y no continúa.

**b) La tarjeta ORIGINAL de su caja (solo se lee).**
- Su tarjeta aparece en esta lista, con su nombre y su tamaño. Haga clic una vez para seleccionarla (se pone azul).
- Si su tarjeta no aparece, use el botón **My original card is a folder on this PC...** (Mi tarjeta original es una carpeta de este PC) y elija la carpeta donde está la copia de la tarjeta.

**c) La tarjeta NUEVA para kiwilaser.**
- Ponga la segunda tarjeta en el PC y haga clic en ella en esta lista.
- Dice **"empty, ready to use"** (vacía, lista para usar) si la tarjeta está vacía, o **"will be ERASED first"** (se BORRARÁ antes) si es una memoria USB.
- **Revise el nombre y el tamaño antes de seguir.** Todo lo que haya en la tarjeta nueva se borra cuando se escribe.

Cuando estén seleccionadas la tarjeta original y la nueva, haga clic en **Next** (Siguiente), abajo a la derecha.

**Nunca elija su tarjeta original como tarjeta nueva.** Revise el nombre y el tamaño de la tarjeta que eligió.

---

## Paso 4: Monitor normal o TV CRT

Esta pantalla pregunta: **"Do you have a CRT machine?"** (¿Tiene una máquina CRT?)

- **No, a computer monitor (VGA) or an HDMI screen** (No, un monitor de computadora (VGA) o una pantalla HDMI). Elija esta opción para un televisor normal, un monitor o una pantalla con cable HDMI. Es la respuesta habitual.
- **Yes, a CRT TV or a 15 kHz arcade monitor** (Sí, un televisor CRT o un monitor de arcade de 15 kHz). Es un televisor de tubo antiguo o un monitor de arcade. Estas versiones están en **alfa, no probadas en un CRT real**. Antes, ponga la caja en 384x224 con el botón de su parte trasera. Nunca use una tarjeta CRT en un monitor de computadora.

Haga clic en **Next**.

---

## Paso 5: ¿Qué juegos se deben copiar?

![Qué juegos se deben copiar](screenshots/guide-04-games.png)

Sus juegos vienen de su tarjeta original. Esta pantalla los muestra por sistema (por ejemplo **Arcade** o **NES / Famicom**).

- Haga clic en una línea para activarla o desactivarla. Una marca significa que se copiará.
- La línea **"Also the preview videos of these games"** (También los videos de vista previa de estos juegos) copia también los videos. Desactívela para ahorrar espacio.
- Abajo ve **"Chosen: ... files, ... MB"** (Elegidos: ... archivos, ... MB). Compruebe que la tarjeta tenga espacio suficiente.

Haga clic en **Next**.

---

## Paso 6: ¿Qué emuladores debe tener RetroArch?

![Qué emuladores debe tener RetroArch](screenshots/guide-05-retroarch.png)

RetroArch es el programa que reproduce la mayoría de los juegos. Cada emulador dentro de él se llama **core** (núcleo).

- **All 5 (30 MB)** (Los 5, 30 MB) o **The usual 5** (Los 5 habituales): la opción más sencilla. Elija una de estas si no está seguro.
- **Only the ones marked here** (Solo los marcados aquí): elija usted los emuladores, de la lista.
- Las dos casillas de abajo actualizan RetroArch y los emuladores con versiones nuevas. Tardan horas, porque se compilan en este PC. Para una primera tarjeta, déjelas desactivadas.

Haga clic en **Next**.

---

## Paso 7: ¿Es correcto? (la última revisión)

![¿Es correcto?](screenshots/guide-06-check.png)

Esta pantalla muestra todo lo que se va a hacer, antes de escribir nada. Dice **"Nothing has been written yet."** (Todavía no se ha escrito nada.)

Léala:

- **Original card** (Tarjeta original): la tarjeta que solo se lee.
- **New card** (Tarjeta nueva): la tarjeta que se borrará y en la que se escribirá. **Revise el nombre y el tamaño.**
- **Firmware**: muestra qué archivos de firmware se encontraron.
- **Screen** (Pantalla): normal o CRT.
- **Games** (Juegos): cuántos archivos se copiarán.
- **Space** (Espacio): cuánto espacio se necesita y cuánto hay en la tarjeta nueva.

**Para permitir el borrado, debe escribir el nombre de la tarjeta nueva** en la casilla de abajo, exactamente como aparece en la línea roja. El nombre aparece en la línea roja (en la imagen de arriba es un nombre de prueba). Solo entonces se activa el botón **Write the card** (Escribir la tarjeta).

- Si el nombre no coincide, el botón sigue gris. No se borra nada.
- Si no está seguro de cuál tarjeta es cuál, haga clic en **Back** (Atrás) y revise el paso 3 otra vez.

Cuando esté seguro, escriba el nombre y haga clic en **Write the card**.

---

## Paso 8: Escribir la tarjeta

![Escribir la tarjeta](screenshots/guide-07-writing.png)

El instalador ahora:

1. formatea la tarjeta nueva,
2. lee la tarjeta original (solo se lee),
3. escribe los archivos nuevos,
4. vuelve a leer cada archivo de la tarjeta nueva para comprobarlo.

Una barra de progreso muestra cuánto falta, y el cuadro de abajo le dice qué está haciendo. **No saque las tarjetas mientras trabaja.** Tarda unos minutos, según cuántos juegos haya elegido.

Cuando termine verá **"The kiwilaser card is ready."** (La tarjeta kiwilaser está lista.)

![La tarjeta está lista](screenshots/guide-08-done.png)

Después:

1. En Windows, abra el **Explorador de archivos**, haga clic derecho en la unidad de la tarjeta nueva y haga clic en **Eject** (Expulsar). Espere hasta que Windows diga que ya se puede quitar, y luego saque la tarjeta.
2. **¿Hay que volver a poner la tarjeta original en la caja?** No. Ponga la tarjeta kiwilaser **nueva** en la caja. Si va a iniciar la caja desde una memoria USB, saque antes la tarjeta SD original de la caja: la caja lee primero la ranura SD.
3. Encienda la caja. El primer inicio con muchos juegos puede mostrar una pantalla negra durante un minuto, mientras el menú los lee todos. Es normal.

La última línea de esa pantalla dice: "Ports and recomps: **Store** on the first page adds them, now or later." (Puertos y recomps: **Store** en la primera pantalla los añade, ahora o más adelante.)

---

## Paso 9: Store: añadir puertos y versiones nuevas más adelante

Use Store para una tarjeta que ya creó. Puede hacerlo cuando quiera.

1. Ponga la tarjeta kiwilaser en el PC.
2. Abra el instalador y haga clic en **Store**.
3. Elija la tarjeta en la lista y haga clic en **Next**.
4. La página Store muestra lo que hay en la tienda, con una casilla junto a cada elemento y su versión:
   ![La página Store](screenshots/guide-store-list.png)
   - **Ports** (Puertos): juegos y programas que funcionan en la caja (por ejemplo Prince of Persia u OpenTyrian). La mayoría necesita sus propios archivos de juego, y la página dice cuáles.
   - **Recomps**: juegos de arcade que se compilan en este PC a partir de sus propias ROM.
   - **On the card** (En la tarjeta): versiones nuevas del menú, RetroArch, MAME 2010 y otros emuladores.
5. Marque lo que quiera y haga clic en **Copy to the card** (Copiar a la tarjeta).

Si dice **"Everything on this card is up to date"** (Todo lo de esta tarjeta está al día), no hay nada nuevo que añadir.

Sus partidas guardadas y sus ajustes se quedan en la tarjeta. La última actualización se puede deshacer.

**Los recomps necesitan WSL.** La primera vez que compile un recomp, Windows pide permiso para activar "Windows Subsystem for Linux". Es la parte de Linux de Windows, de Microsoft. Haga clic en **Yes** (Sí) si quiere recomps. Si Windows quiere reiniciar, hágalo y luego vuelva a iniciar el instalador. Los puertos no necesitan WSL.

---

## Paso 10: Vídeos de vista previa en el menú (scraping)

*Hágalo cuando la tarjeta ya funcione. Es opcional.*

El menú de inicio puede reproducir un vídeo corto de cada juego. El programa gratuito **Skraper** los descarga (esto se llama scraping) a la carpeta `movies` de su tarjeta Kiwilaser terminada.

**Lo más fácil, desde la versión 2027-01-02:** conecte a la caja un adaptador USB Ethernet y elija **Start > SCRAPER > SCRAPE NOW > START**. La caja descarga sola los nombres, las imágenes y los vídeos.

Guía completa con imágenes: **[Añadir vídeos de vista previa con Skraper](SCRAPING.es.md)**

Versión corta: ponga la tarjeta Kiwilaser en el PC, inicie Skraper, añada las carpetas de juegos, elija vídeos y déjelo trabajar. Un vídeo ocupa unos 3 MB; la guía tiene un paso que los hace mucho más pequeños.

---

## Paso 11: Copie juegos por la red

*Opcional. Necesita el menú EmulationStation v82 o posterior y un adaptador de red en la caja.*

Su PC con Windows puede abrir la tarjeta mientras está en la caja, y usted puede copiar juegos en ella.

Guía completa con imágenes: **[Copie juegos desde su PC con Windows por la red](NETWORK-FOLDER.es.md)**

---

## Paso 12: Si algo sale mal

1. No se preocupe. El instalador solo lee su tarjeta original.
2. Haga clic en **Report a problem** abajo a la izquierda de la ventana.
3. El instalador escribe un archivo llamado **kiwilaser-report.txt** en el escritorio y abre en su navegador la página para informar de problemas.
4. Arrastre ese archivo a la página y escriba qué hizo y qué pasó.

El archivo no contiene su nombre de usuario. No se envía nada por sí solo: usted ve el archivo primero y decide. La página de informes es pública, así que no ponga datos personales en ella.

---

*Algunas imágenes muestran tarjetas de prueba. Los nombres y tamaños en su pantalla serán los de sus propias tarjetas.*
