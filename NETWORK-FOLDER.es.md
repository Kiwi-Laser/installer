[English](NETWORK-FOLDER.md) · **Español** · [中文](NETWORK-FOLDER.zh-CN.md) · [Русский](NETWORK-FOLDER.ru.md)

# Copie juegos desde su PC con Windows por la red

La caja puede compartir su tarjeta con su PC. La tarjeta se abre entonces en Windows como una memoria USB, y puede copiar juegos sin sacarla de la caja.

**Necesita:**

- Windows 10 u 11
- el menú **EmulationStation v82** o posterior en la tarjeta. Para actualizar: ponga la tarjeta en su PC, abra el instalador de Kiwilaser, elija **Store** e instale **EmulationStation, the menu**. También sirve para tarjetas con Pandory
- un adaptador USB Ethernet con cable de red en la caja (lo mejor) o un adaptador USB Wi-Fi compatible
- la caja y el PC en la **misma red doméstica** (el mismo router)

> [!NOTE]
> Probado en una Pandora Saga DX 5000 real con un PC con Linux. Nadie lo ha probado todavía en un PC real con Windows. Cuéntenos en [Discord](https://discord.gg/cmaTfVmf9S) si le funciona.

## Paso 1: Comparta la tarjeta en la caja

![El menú de inicio con NETWORK FOLDER](screenshots/network-folder-01-menu.png)

1. En la lista de juegos pulse **Start**. Se abre el menú principal.
2. Encienda la red:
   - **Cable:** elija **START NETWORK (USB ETHERNET)** y espere unos 20 segundos.
   - **Wi-Fi:** elija **WI-FI (USB STICK)** y conéctese a su red.
3. En el menú principal elija **NETWORK FOLDER** y luego **SHARE THE CARD**.

![SHARE THE CARD](screenshots/network-folder-02-share.png)

La caja muestra ahora una dirección, un nombre (**NAME**) y una contraseña (**PASSWORD**). **Déjelo en la pantalla.**

![Dirección, nombre y contraseña](screenshots/network-folder-03-address.png)

Las imágenes son un ejemplo. Use siempre la dirección y la contraseña de **su propia** pantalla.

## Paso 2: Abra la tarjeta en Windows

1. Pulse la **tecla Windows + E**. Se abre el Explorador de archivos.
2. Haga clic en la barra de direcciones de arriba, borre lo que haya y escriba la dirección que la caja muestra después de **WINDOWS:**. Por ejemplo:

   ```
   \\192.168.1.20\card
   ```

   Empieza con **dos** barras invertidas.
3. Pulse **Intro**. Windows pide un nombre y una contraseña.
4. Si Windows propone su propio nombre, haga clic en **Más opciones** y luego en **Usar otra cuenta**.
5. Escriba el **nombre** (`arcade`) y la **contraseña** que muestra la caja. Si quiere, marque **Recordar mis credenciales**.

La tarjeta se abre y usted ve sus carpetas.

## Paso 3: Copie sus juegos

1. Copie cada juego en la carpeta de su sistema. [¿Qué carpeta para cada sistema?](https://github.com/Kiwi-Laser/.github/blob/main/profile/README.es.md#how-to-add-games-to-a-pandora-box)
2. Espere hasta que Windows haya terminado de copiar.
3. En la caja elija **Start > QUIT > RESTART EMULATIONSTATION**. Los juegos nuevos aparecen en la lista.

> [!WARNING]
> - **No inicie un juego ni apague la caja mientras copia.** La tarjeta deja de compartirse en cuanto empieza un juego.
> - Desde el PC también puede cambiar y borrar los archivos de la tarjeta. No toque carpetas que no conozca y nunca borre `had.zip`, `hadc.zip`, `hads.zip`, `rade.zip` ni `rads.zip` en `roms`: la caja los necesita para arrancar.

Copiar por la red es lento: alrededor de 1 MB por segundo por Wi-Fi en nuestra prueba. Va bien para unos pocos juegos. Para una colección grande, ponga la tarjeta en su PC.

## Opcional: dé una letra de unidad a la tarjeta

1. En el Explorador de archivos haga clic derecho en **Este equipo** y luego en **Conectar a unidad de red**. En Windows 11 puede estar en **Mostrar más opciones**.
2. **Carpeta:** escriba la misma dirección, por ejemplo `\\192.168.1.20\card`.
3. Marque **Conectar con otras credenciales** y haga clic en **Finalizar**.
4. Escriba el nombre y la contraseña que muestra la caja.

La unidad solo funciona mientras la tarjeta está compartida. La caja puede recibir otra dirección después de reiniciar: use entonces la nueva.

## Si no funciona

| Lo que ve | Qué hacer |
|---|---|
| **NO NETWORK** en la caja | Encienda primero la red (paso 1, número 2) |
| «Windows no puede obtener acceso a ...» | ¿Sigue **NETWORK FOLDER** en **ON**? Se apaga cuando empieza un juego. ¿Es la dirección que aparece ahora en la pantalla? |
| El mismo mensaje otra vez | El PC debe estar en la misma red. El Wi-Fi de invitados y una VPN no sirven |
| Windows rechaza la contraseña | Escríbala tal como aparece, en minúsculas. El nombre es `arcade` |
| La rechaza una y otra vez | Puede que Windows recuerde una antigua. Abra el menú Inicio de Windows, escriba **Administrador de credenciales**, elija **Credenciales de Windows**, quite la entrada con la dirección de la caja e inténtelo de nuevo |
| La caja no aparece en **Red** en Windows | Es normal. Escriba la dirección |
| Los juegos nuevos no están en la lista | **Start > QUIT > RESTART EMULATIONSTATION**. ¿Están en la carpeta correcta? |
| Windows 7 | No puede abrir la tarjeta, porque no conoce el cifrado (SMB 3) |

¿Sigue sin funcionar? Pregunte en [Discord](https://discord.gg/cmaTfVmf9S).

## ¿Es seguro?

- Solo los equipos de su propia red pueden abrir la tarjeta, solo con la contraseña y siempre con cifrado.
- Está apagado hasta que usted lo enciende, y se apaga cuando empieza un juego o cuando sale del menú.
- La caja inventa la contraseña. No cambia hasta que usted elige **NEW PASSWORD**.
- Los datos de acceso guardados en la tarjeta, como la contraseña de su Wi-Fi, no se ven desde el PC.

## Mac y Linux

- **Mac:** en el Finder elija **Ir > Conectarse al servidor** y escriba `smb://192.168.1.20/card`, con la dirección de su caja. Todavía sin probar.
- **Linux:** escriba la misma dirección en el gestor de archivos.
