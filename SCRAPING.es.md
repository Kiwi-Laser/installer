[English](SCRAPING.md) · **Español** · [中文](SCRAPING.zh-CN.md) · [Русский](SCRAPING.ru.md)

# Añada vídeos de vista previa a su tarjeta Kiwilaser

El menú de inicio puede reproducir un vídeo corto de cada juego mientras usted navega. Esta guía muestra cómo descargar esos vídeos con **Skraper**, un programa gratuito, directamente en la carpeta `movies` de su tarjeta.

**Necesita:**

- su tarjeta Kiwilaser terminada, con sus juegos (**no** la tarjeta original de la caja)
- un PC con Windows, internet y un lector de tarjetas
- espacio libre en la tarjeta: un vídeo de Skraper ocupa unos 3 MB, así que 1000 juegos necesitan unos 3 GB. El paso 8 los hace mucho más pequeños

En esta guía la tarjeta es la unidad `E:`. **Use la letra de su propia tarjeta.** La ve en el Explorador de Windows.

**Nota sobre el idioma:** Skraper se muestra en inglés en las imágenes. Los nombres de los botones se escriben en inglés, en negrita, para que coincidan con lo que ve en la pantalla.

> [!WARNING]
> **Haga scraping de los juegos que están en la tarjeta, no de una copia en su PC.** Después del scraping, Skraper borra las carpetas que no conoce junto a su carpeta de salida. Si sus juegos están en el PC y la salida es `E:\movies`, puede borrar carpetas de juegos de la tarjeta. Con los juegos y `movies` en la misma tarjeta, como en esta guía, los deja en paz.

## Paso 1: Consiga Skraper

1. Cree una cuenta gratuita en [screenscraper.fr](https://www.screenscraper.fr). Los vídeos vienen de ahí.
2. Descargue Skraper de [skraper.net](https://www.skraper.net) y descomprímalo en su PC.
3. Ponga su tarjeta Kiwilaser en el PC.
4. Inicie **SkraperUI**. Escriba su nombre y contraseña de ScreenScraper, haga clic en **Validate** y luego en **Next**.
5. Espere mientras carga. Puede tardar unos minutos.

## Paso 2: Elija Generic Emulation

![Elija Generic Emulation](screenshots/scraping-01-front-end.png)

1. Haga clic en **Generic Emulation**. No elija Recalbox: quiere imágenes adicionales y escribe listas de juegos que Kiwilaser no necesita.
2. Haga clic en **Next**.

## Paso 3: Elija su tarjeta

![Elija la tarjeta y escanéela](screenshots/scraping-02-scan.png)

1. Escriba la letra de su tarjeta, por ejemplo `E:\`.
2. Marque **Inspect sub-folders**.
3. Haga clic en **Scan**. Skraper encuentra por sí solo cada sistema de `roms_kiwilaser`, como Game Boy y PlayStation. No hace falta añadirlos otra vez. Las demás carpetas, como `roms`, se añaden en el paso 6.
4. Haga clic en **Next**, y otra vez en **Next** en la página siguiente. Se abre la ventana principal.

## Paso 4: Solo vídeos

![Quite la imagen y cambie el manual](screenshots/scraping-03-media-before.png)

1. Haga clic en **All systems** a la izquierda y luego en la pestaña **Media**.
2. Haga clic en **4 Images Mix**.
3. Haga clic en el botón **menos**. Solo queda **Manual**.
4. Haga clic una vez en la **flecha izquierda** junto a **Media type**. **Manual** cambia a **Normalized video**.

## Paso 5: Guarde en la carpeta `movies`

![Carpeta de salida y casillas](screenshots/scraping-04-media-after.png)

1. **Output folder:** borre lo que haya y escriba `E:\movies`.
2. **Optimize media storage** **no** debe estar marcada. Si lo está, Skraper añade un código largo al nombre de cada archivo y el menú no encuentra el vídeo.
3. **Cleanup output folder** tampoco debe estar marcada.

## Paso 6: Añada las demás carpetas de juegos

Skraper no encuentra estas carpetas por sí solo. Añada aquellas en las que tenga juegos:

| Carpeta en la tarjeta | Sistema en Skraper |
|---|---|
| `roms` (juegos arcade) | MAME |
| `mame2010`, `roms_fba2012`, `roms_mame2003` | MAME |
| `roms_fc` | NES |
| `roms_sfc` | Super Nintendo |
| `roms_md` | Genesis (la Mega Drive) |
| `romsp` | PlayStation |

![Añadir un sistema](screenshots/scraping-05-add-system.png)

1. Haga clic en el botón **más** abajo a la izquierda.
2. Desactive **Show Categories**, para que la lista vaya de la A a la Z.
3. Haga clic en el sistema, por ejemplo **MAME**.
4. Haga clic en **OK**.

![Elija su carpeta](screenshots/scraping-06-roms-folder.png)

1. Haga clic en la pestaña **Games & Front-End**.
2. **Games/Roms folder:** escriba la carpeta, por ejemplo `E:\roms`.

Repita esto para cada carpeta. Los ajustes de los pasos 4 y 5 también se aplican a ellas.

## Paso 7: Inicie

**¿Primera vez? Pruebe primero con un sistema pequeño.** Haga clic en él a la izquierda en lugar de en **All systems**, y mire el resultado en su caja.

![Inicio](screenshots/scraping-07-start.png)

1. Haga clic en **All systems**.
2. Haga clic en el botón de **reproducir**.

Con muchos juegos esto tarda un rato. ScreenScraper también tiene un límite diario. Si lo alcanza, continúe al día siguiente.

![Terminado](screenshots/scraping-08-finished.png)

**Saved Media** muestra cuántos vídeos se guardaron. Haga clic en la **marca de verificación** abajo a la derecha para volver.

Ahora abra `movies` en la tarjeta. Cada vídeo debe tener el mismo nombre que su juego:

| Juego | Vídeo |
|---|---|
| `roms/kof97.zip` | `movies/kof97.mp4` |
| `roms/sf2.zip` | `movies/sf2.mp4` |

Skraper también deja un archivo pequeño acabado en `.dat` en cada carpeta de juegos. Puede borrarlo.

## Paso 8 (opcional): Haga los vídeos más pequeños (320x240)

**Este paso es opcional. Puede saltarlo e ir al paso 9.** Hágalo solo si quiere ahorrar espacio en la tarjeta.

Los vídeos son solo una vista previa, así que una imagen de 320x240 basta. Ocupa mucho menos espacio en la tarjeta que los vídeos que descarga Skraper (unos 640x480). **Skraper no tiene ningún ajuste para el tamaño de un vídeo**, así que este paso los reduce después de la descarga. Es opcional: sáltelo si le sobra espacio en la tarjeta.

1. Instale **FFmpeg**, un programa gratuito. Abra el **Símbolo del sistema** (pulse la tecla Windows, escriba `cmd` y pulse Intro) y escriba:

```
winget install Gyan.FFmpeg
```

2. Cierre el Símbolo del sistema y abra uno nuevo. Compruebe que funciona: escriba `ffmpeg -version`. Aparecen unas líneas con la versión.
3. Cree la carpeta para los vídeos pequeños. Escriba (con la letra de su tarjeta):

```
mkdir E:\movies320
```

4. Escriba esto en **una sola línea** y pulse Intro. Hace una copia de 320x240 de cada vídeo de `E:\movies`, sin sonido (el menú los reproduce en silencio de todos modos). Las imágenes que no son 4:3 reciben barras negras, no se estiran:

```
for %f in (E:\movies\*.mp4) do ffmpeg -n -loglevel error -i "%f" -an -vf "scale=320:240:force_original_aspect_ratio=decrease,pad=320:240:(ow-iw)/2:(oh-ih)/2,format=yuv420p" -c:v libx264 -crf 28 -preset veryfast -movflags +faststart "E:\movies320\%~nxf"
```

5. Espere hasta que vuelva el cursor. Con muchos juegos tarda mucho: deje el PC encendido. Si lo interrumpe, ejecute la misma línea otra vez: los vídeos ya hechos se saltan.
6. Abra `E:\movies320`, reproduzca un vídeo y compruébelo. Si se ve bien, **borre la carpeta `E:\movies` (solo tiene los vídeos de Skraper)** y **cambie el nombre de `E:\movies320` a `movies`**.

No deje `movies320` en la tarjeta cuando vuelva a iniciar Skraper: borra las carpetas que no conoce junto a su carpeta de salida (vea la advertencia al principio).

Haga esto después de todas sus ejecuciones de Skraper. Si más tarde hace scraping de más juegos, Skraper vuelve a poner en `movies` los vídeos nuevos a tamaño completo; redúzcalos de la misma manera.

## Paso 9: Deje que el menú reproduzca los vídeos de `roms_kiwilaser`

Los vídeos ya están en su tarjeta. Ya no necesita Skraper.

Para la mayoría de las carpetas ya está: el menú reproduce por sí solo los vídeos de `roms`, `roms_fc`, `roms_sfc`, `roms_md`, `romsp`, `mame2010`, `roms_fba2012` y `roms_mame2003`, y los de la lista **Ports**, como SDLPoP. **Si solo tiene juegos ahí, vaya al paso 10.**

Para los sistemas de emulador de `roms_kiwilaser`, como Game Boy, el menú tiene los vídeos **desactivados**, aunque el vídeo esté en la tarjeta. Los activa una vez por sistema. Así se hace, con Game Boy Advance como ejemplo:

1. En la tarjeta, haga una copia de `kiwilaser\es\systems.txt`, para poder volver atrás.
2. Abra `systems.txt` con un editor de texto como Notepad++.
3. Busque la línea del sistema. Empieza con el nombre corto del sistema, aquí `gba`.
4. Al final de esa línea, escriba un espacio y luego `videos=yes`:

```
gba  ; Game Boy Advance ; roms_kiwilaser/gba ; .gba .zip ; retroarch mgba gpsp vba_next ; platform=gba theme=gba videos=yes
```

5. Haga lo mismo con cada otro sistema que quiera, por ejemplo `gb` (Game Boy) y `gbc` (Game Boy Color). Cada uno tiene su propia línea.
6. Guarde el archivo.

Una actualización puede reemplazar este archivo. Si los vídeos desaparecen después de una actualización, repita este paso.

## Paso 10: Mírelo en la caja

Expulse la tarjeta en Windows, póngala en la caja y encienda. Abra un sistema y quédese un momento en un juego. El vídeo empieza solo, sin sonido.

## Si no funciona

| Qué ve | Qué hacer |
|---|---|
| Ningún vídeo | ¿La carpeta se llama `movies` y está en la raíz de la tarjeta? |
| Sin vídeos en un sistema | ¿Está en `roms_kiwilaser`? Haga el paso 9 |
| Los archivos tienen un código largo en el nombre, como `kof97 3F2A….mp4` | **Optimize media storage** estaba marcada. Desmárquela, borre esos archivos y empiece de nuevo |
| Un vídeo no es de 320x240 | Se añadió después del paso 8. Ejecute otra vez la línea del paso 8 para los nuevos |
| Sin vídeo para un juego | Puede que ScreenScraper no tenga uno, o no conozca el nombre de su archivo |
| Sin vídeo para un juego en una subcarpeta | Skraper crea la misma subcarpeta en `movies`. Saque el vídeo de ahí, directamente a `movies` |
| Los juegos de consola en `roms` no tienen vídeo | El sistema MAME solo busca juegos arcade |
| El vídeo equivocado | Dos juegos de sistemas distintos tienen el mismo nombre de archivo y comparten un vídeo |
| El vídeo antiguo de la caja ha desaparecido | El nuevo `.mp4` se usa antes que el antiguo `.avi`. Borre el `.mp4` para recuperar el antiguo |
| Juegos de `roms` "no encontrados" | Archivos como `had.zip`, `rade.zip` y `neogeo.zip` no son juegos. **No los borre ni les cambie el nombre** |

¿Sigue atascado? Pregunte en [Discord](https://discord.gg/cmaTfVmf9S).

## Cuando haga una tarjeta nueva más adelante

El instalador también puede copiar sus vídeos. Deje activada la opción **Also the preview videos of these games**.

## Gracias

A [Skraper](https://www.skraper.net) y [ScreenScraper](https://www.screenscraper.fr), y a Russ de Retro Game Corps, cuyo vídeo sobre Skraper fue el punto de partida de esta guía.
