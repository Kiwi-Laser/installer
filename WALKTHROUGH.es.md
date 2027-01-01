[English](WALKTHROUGH.md) · **Español** · [中文](WALKTHROUGH.zh-CN.md) · [Русский](WALKTHROUGH.ru.md)

# Kiwilaser Installer: paso a paso, para Windows

Cómo instalar el firmware personalizado (CFW) Kiwilaser en una caja Pandora Box DX, Saga DX o CX con Windows: guía paso a paso con imágenes.

Esta guía es para personas que no están acostumbradas a usar el ordenador. Tómese su tiempo. Cada paso dice qué verá, en qué debe hacer clic y qué no debe hacer.

**La tarjeta original solo se lee. Nunca se modifica.** Guárdela bien: es la que vino con su caja.

**Nota sobre el idioma:** el programa instalador muestra sus botones y pantallas en inglés. En esta guía los nombres de los botones se escriben en inglés, en negrita, para que coincidan exactamente con lo que ve en pantalla. Los botones del propio Windows aparecen en el idioma de su Windows.

Kiwilaser está en **alfa**. Hacer una tarjeta ya ha funcionado en un PC real con Windows. Crear recomps en Windows (vea el paso 9) todavía no se ha confirmado en un PC real con Windows.

---

## Lo que necesita

- Un PC con Windows 10 o Windows 11.
- La **tarjeta SD original** de su caja Pandora, y una segunda tarjeta SD o una memoria USB con espacio suficiente para sus juegos. Es posible que se borre, así que use una que no contenga nada que necesite.
- Un lector de tarjetas para el PC, si el PC no tiene ranura para tarjetas SD.
- Una buena conexión a internet para la descarga.

---

## Paso 1: Descargar e iniciar el instalador

1. Abra la [página de descargas del instalador](https://github.com/Kiwi-Laser/installer/releases/latest).
2. Haga clic en **Kiwilaser-Installer-Windows.zip**. Pesa unos 650 MB.
3. Cuando termine la descarga, busque el archivo. Normalmente está en la carpeta **Descargas**.
4. Haga **clic derecho** sobre el archivo zip y elija **Extraer todo...** (Extract All). Haga clic en **Extraer** (Extract).

   Use la carpeta completa que se crea. No ejecute el programa desde dentro del archivo zip.
5. Abra la carpeta nueva y **haga doble clic en "Kiwilaser Installer"**.

**Si Windows dice "Windows protegió su PC" (Windows protected your PC):** es normal. El instalador es nuevo y no lo firma una empresa, así que Windows todavía no lo conoce. Haga clic en **Más información** (More info) y luego en **Ejecutar de todas formas** (Run anyway).

---

## Paso 2: La primera pantalla

![La primera pantalla del instalador](screenshots/guide-01-first-page.png)

La primera pantalla tiene seis botones grandes y dos botones pequeños abajo a la izquierda. (La imagen es un poco más antigua: **Preview videos** todavía no aparece en ella.)

| Botón | Para qué sirve |
|---|---|
| **Make a new kiwilaser card** (Crear una tarjeta kiwilaser nueva) | Crea una tarjeta nueva para su caja, a partir de su tarjeta original. Use este primero. |
| **Store** (Tienda) | Añade ports y recomps, y trae versiones nuevas, para una tarjeta que ya tiene. Vea el paso 9. |
| **Add games to a kiwilaser card** (Añadir juegos a una tarjeta kiwilaser) | Copia más juegos de su tarjeta original a una tarjeta que ya creó. |
| **Build the newest RetroArch** (Compilar el RetroArch más nuevo) | Compila en este PC la versión más nueva de RetroArch. Tarda un rato. |
| **Repair a kiwilaser card** (Reparar una tarjeta kiwilaser) | Para una tarjeta que vuelve a iniciar el menú antiguo de la caja. |
| **Normal monitor or CRT TV** (Monitor normal o TV CRT) | Cambia una tarjeta terminada entre la versión normal y la versión CRT (TV). |
| **Report a problem** (Informar de un problema), abajo a la izquierda | Crea un archivo para nosotros si algo sale mal. Vea el paso 12. |
| **Preview videos** (Vídeos de vista previa), abajo a la izquierda | Abre la guía para añadir vídeos de vista previa con Skraper. Vea el paso 10. |

Abajo dice: **"Your original card is only read, never changed."** (Su tarjeta original solo se lee, nunca se modifica.)

Para una primera tarjeta, haga clic en **Make a new kiwilaser card**.

---

## Paso 3: Elegir las dos tarjetas

![Elegir las dos tarjetas](screenshots/guide-02-choose-cards.png)

Esta pantalla tiene tres partes.

**a) "Has your original card already been patched by Pandory?"** (¿Su tarjeta original ya fue modificada por Pandory?)
- Elija **No, it is as it came with the box** (No, está como vino con la caja) si su tarjeta es la de la caja, sin cambios. La mayoría de las personas elige esto.
- Elija **Yes** (Sí) solo si alguien ya puso un programa de Pandory en su tarjeta. Entonces el instalador toma los archivos originales de la carpeta llamada `pandory_backups` que está en esa tarjeta. Si esa carpeta no está en la tarjeta, el instalador se lo dice y no continúa.

**b) La tarjeta ORIGINAL de su caja (solo se lee).**
- Su tarjeta aparece en esta lista, con su nombre y su tamaño. Haga clic una vez para seleccionarla (se pone azul).
- Si su tarjeta no aparece, use el botón **My original card is a folder on this PC...** (Mi tarjeta original es una carpeta de este PC) y elija la carpeta donde está la copia de la tarjeta.

**c) La tarjeta NUEVA para kiwilaser.**
- Ponga la segunda tarjeta en el PC y haga clic en ella en esta lista.
- **"empty, ready to use"** (vacía, lista para usar): la tarjeta está vacía y tiene el formato correcto (FAT32). Se usa tal como está.
- **"will be ERASED first"** (antes se BORRARÁ): el instalador formatea esta tarjeta o memoria. **Se perderá todo lo que contenga.**
- **"ORIGINAL CARD?"** (¿tarjeta original?): parece la tarjeta que vino con su caja. No la elija aquí.
- **Revise el nombre y el tamaño antes de seguir.**

Cuando estén seleccionadas la tarjeta original y la nueva, haga clic en **Next** (Siguiente), abajo a la derecha.

**Nunca elija su tarjeta original como tarjeta nueva.** Revise el nombre y el tamaño de la tarjeta que eligió.

---

## Paso 4: Monitor normal o TV CRT

Esta pantalla pregunta: **"Do you have a CRT machine?"** (¿Tiene una pantalla CRT, es decir, de tubo?)

- **No, a computer monitor (VGA) or an HDMI screen** (No, un monitor de ordenador (VGA) o una pantalla HDMI). Elija esta opción para un televisor normal, un monitor o una pantalla con cable HDMI. Es la respuesta habitual.
- **Yes, a CRT TV or a 15 kHz arcade monitor** (Sí, un televisor CRT o un monitor de arcade de 15 kHz). Es un televisor de tubo antiguo o un monitor de arcade. Estas versiones están en **alfa, no probadas en un CRT real**. Antes, ponga la caja en 384x224 con el botón de su parte trasera. Nunca use una tarjeta CRT en un monitor de ordenador.

Haga clic en **Next**.

---

## Paso 5: ¿Qué juegos se deben copiar?

![Qué juegos se deben copiar](screenshots/guide-04-games.png)

Sus juegos vienen de su tarjeta original. Esta pantalla los muestra por sistema (por ejemplo **Arcade** o **NES / Famicom**).

- Haga clic en una línea para activarla o desactivarla. Una marca significa que se copiará.
- La línea **"Also the preview videos of these games"** (También los vídeos de vista previa de estos juegos) copia también los vídeos. Desactívela para ahorrar espacio.
- Abajo ve **"Chosen: ... files, ... MB"** (Elegidos: ... archivos, ... MB). Compruebe que la tarjeta tenga espacio suficiente.

Haga clic en **Next**.

---

## Paso 6: ¿Qué emuladores debe tener RetroArch?

![Qué emuladores debe tener RetroArch](screenshots/guide-05-retroarch.png)

RetroArch es el programa con el que funcionan la mayoría de los juegos. Cada emulador dentro de él se llama **core** (núcleo).

- **All ...** (Todos): todos los emuladores. Ya está elegida; déjela así si no está seguro.
- **The usual ...** (Los habituales): solo los emuladores de los sistemas más conocidos. Ocupa menos espacio.
- **Only the ones marked here** (Solo los marcados aquí): elija usted los emuladores, de la lista.
- Los números y tamaños de su pantalla serán distintos de los de la imagen, que muestra una versión de prueba pequeña.
- Las dos casillas de abajo actualizan RetroArch y los emuladores con versiones nuevas. Tardan horas, porque se compilan en este PC. Para una primera tarjeta, déjelas desactivadas.

Haga clic en **Next**.

---

## Paso 7: ¿Es correcto? (la última revisión)

![¿Es correcto?](screenshots/guide-06-check.png)

Esta pantalla muestra todo lo que se va a hacer, antes de escribir nada. Dice **"Nothing has been written yet."** (Todavía no se ha escrito nada.)

Léala:

- **Original card** (Tarjeta original): la tarjeta que solo se lee.
- **New card** (Tarjeta nueva): la tarjeta en la que se escribirá. **Revise el nombre y el tamaño.**
- **Firmware**: muestra qué archivos de firmware se encontraron.
- **Screen** (Pantalla): normal o CRT.
- **Games** (Juegos): cuántos archivos se copiarán.
- **RetroArch**: cuántos emuladores tendrá.
- **Space** (Espacio): cuánto espacio se necesita y cuánto hay en la tarjeta nueva.

**Si hay que borrar la tarjeta nueva, abajo aparece una línea roja.** Escriba en la casilla de al lado el nombre de la tarjeta que figura en la línea roja (en la imagen de arriba es un nombre de prueba). Solo entonces se activa el botón **Write the card** (Escribir la tarjeta).

- Si el nombre no coincide, el botón sigue gris. No se borra nada.
- ¿No hay línea roja? Entonces la tarjeta estaba vacía y no hay que borrar nada. No tiene que escribir nada.
- Si no está seguro de cuál tarjeta es cuál, haga clic en **Back** (Atrás) y revise el paso 3 otra vez.

Cuando esté seguro, haga clic en **Write the card**.

---

## Paso 8: Escribir la tarjeta

![Escribir la tarjeta](screenshots/guide-07-writing.png)

**Si hay que borrar la tarjeta, Windows pregunta antes** si quiere permitir que esta aplicación haga cambios en el dispositivo. La aplicación es **python.exe**, de editor desconocido. Es una parte del instalador, y Windows solo permite formatear una tarjeta a un administrador. Haga clic en **Sí**. Si hace clic en **No**, no se borra nada.

El instalador ahora:

1. formatea la tarjeta nueva, si hay que borrarla,
2. lee la tarjeta original (solo se lee),
3. escribe los archivos nuevos,
4. vuelve a leer cada archivo de la tarjeta nueva para comprobarlo.

Una barra de progreso muestra cuánto se ha hecho, y el cuadro de abajo le dice qué está haciendo. **No saque las tarjetas mientras trabaja.** Tarda unos minutos, según cuántos juegos haya elegido.

Cuando termine verá **"The kiwilaser card is ready."** (La tarjeta kiwilaser está lista.)

![La tarjeta está lista](screenshots/guide-08-done.png)

Después:

1. En Windows, abra el **Explorador de archivos**, haga clic derecho en la unidad de la tarjeta nueva y haga clic en **Expulsar** (Eject). Espere hasta que Windows diga que ya se puede quitar, y luego saque la tarjeta.
2. **Apague** la caja. Ponga en ella la tarjeta kiwilaser **nueva** y guarde la original en un lugar seguro. Si creó una memoria USB, la ranura SD de la caja debe estar **vacía**: la caja mira ahí primero.
3. Encienda la caja. El primer inicio con muchos juegos puede mostrar una pantalla negra durante un minuto, mientras el menú los lee todos. Es normal.

**Los ports y recomps** todavía no están en la tarjeta. Puede añadirlos ahora o más adelante: vea el paso 9.

---

## Paso 9: Añadir ports y versiones nuevas (Store)

Use Store para una tarjeta que ya creó. Puede hacerlo cuando quiera.

1. Ponga la tarjeta kiwilaser en el PC.
2. Abra el instalador y haga clic en **Store**.
3. Elija la tarjeta en la lista y haga clic en **Next**.
4. La página Store muestra lo que hay en la tienda, con una casilla junto a cada elemento y su versión:
   ![La página Store](screenshots/guide-store-list.png)
   - **Ports**: juegos y programas adaptados para funcionar en la caja (por ejemplo Prince of Persia u OpenTyrian). La mayoría necesita sus propios archivos de juego, y la página dice cuáles.
   - **Recomps**: juegos de arcade que se compilan en este PC a partir de sus propias ROM.
   - **On the card** (En la tarjeta): versiones nuevas del menú, RetroArch, MAME 2010 y otros emuladores.
5. Marque lo que quiera y haga clic en **Copy to the card** (Copiar a la tarjeta).

Si dice **"Everything on this card is up to date"** (Todo lo de esta tarjeta está al día), no hay nada nuevo que añadir.

Sus partidas guardadas y sus ajustes se quedan en la tarjeta. La última actualización se puede deshacer.

**Los recomps necesitan WSL.** La primera vez que compile un recomp, Windows pide permiso para activar "Windows Subsystem for Linux". Es una función de Microsoft para usar programas de Linux en Windows. Haga clic en **Sí** si quiere recomps. Si Windows quiere reiniciar, hágalo y luego vuelva a iniciar el instalador. Los ports no necesitan WSL.

---

## Paso 10: Vídeos de vista previa en el menú (scraping)

*Hágalo cuando la tarjeta ya funcione. Es opcional.*

El menú de inicio puede reproducir un vídeo corto de cada juego. Descargar esos vídeos se llama scraping. Hay dos maneras:

- **En la caja (lo más fácil, desde la versión 2027-01-02):** conecte a la caja un adaptador USB Ethernet con un cable de red y elija **Start > SCRAPER > SCRAPE NOW > START**. La caja descarga sola los nombres, las imágenes y los vídeos.
- **En un PC:** el programa gratuito **Skraper** descarga los vídeos en su tarjeta.

Guía completa con imágenes, para las dos maneras: **[Añadir vídeos de vista previa](SCRAPING.es.md)**

---

## Paso 11: Copie juegos por la red

*Opcional. Necesita el menú EmulationStation v82 o posterior y un adaptador de red en la caja.*

Su PC con Windows puede abrir la tarjeta mientras está en la caja, y usted puede copiar juegos en ella.

Guía completa con imágenes: **[Copie juegos desde su PC con Windows por la red](NETWORK-FOLDER.es.md)**

---

## Paso 12: Si algo sale mal

1. Su tarjeta original está a salvo: el instalador solo la lee. Vuelva a ponerla en la caja y la caja funcionará como antes.
2. Haga clic en **Report a problem** abajo a la izquierda de la ventana.
3. El instalador escribe un archivo llamado **kiwilaser-report.txt** en el escritorio y abre en su navegador la página para informar de problemas.
4. Arrastre ese archivo a la página y escriba qué hizo y qué pasó.

El archivo no contiene su nombre de usuario. No se envía nada por sí solo: usted ve el archivo primero y decide. La página de informes es pública, así que no ponga datos personales en ella.

---

*Algunas imágenes muestran tarjetas de prueba. Los nombres y tamaños en su pantalla serán los de sus propias tarjetas.*
