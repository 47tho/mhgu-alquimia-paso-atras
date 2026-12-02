# Paso atrás y tajo cargado en Alquimia (MHGU)

Mod para **Monster Hunter Generations Ultimate** que añade a la **Espada y Escudo en estilo Alquimia** el **paso atrás** y el **tajo cargado** del estilo Gremio. Alquimia conserva el barril y todos sus movimientos.

**Descarga:** [Releases](https://github.com/47tho/mhgu-alquimia-paso-atras/releases)

*English summary below.*

## Controles

| Acción | Mando Xbox (botones por posición) | Switch |
|---|---|---|
| Paso atrás | Durante un ataque, mantén el stick izquierdo hacia atrás y pulsa **B** | Stick atrás + **A** |
| Tajo cargado | Durante el paso atrás, mantén **B** y suéltalo para atacar | Mantén **A** y suelta |
| Tajo sin carga completa | Suelta **B** antes de que termine la carga | Suelta **A** |

Igual que en Gremio, el stick tiene que estar ya hacia atrás cuando pulsas el botón.

## Qué cambia

- Tras los ataques, **stick atrás + B** hace el paso atrás en lugar del ataque de B con el stick inclinado. B en otras direcciones o sin stick no cambia.
- Los movimientos propios de Alquimia tienen prioridad. Justo después del ataque de **B con stick** y del de **B sin stick**, Alquimia encadena sus propios golpes con B, así que ahí no sale el paso atrás.
- La guardia (RB) y el barril no cambian.

## Requisitos

- Monster Hunter Generations Ultimate **1.4.0**.
- Probado en el port de PC [MHGURecomp](https://github.com/morerokk/MHGURecomp) 0.20.5.
- Es un archivo de `romfs`, así que debería funcionar también en emulador o en Switch con Atmosphère (LayeredFS), pero no está probado.

## Instalación

**MHGURecomp:**
1. Copia la carpeta `AlquimiaPasoAtras_EyE` dentro de la carpeta `mods` del recomp.
2. Comprueba que en `mods\load_order.txt` aparece `AlquimiaPasoAtras_EyE` sin `# off:` delante.
3. Reinicia el juego.

**Emulador o Switch:** copia el contenido de `romfs` en la carpeta de mods del juego, respetando la ruta `romfs/nativeNX/arc/player/quest/w01_m4.arc`.

**Desinstalar:** pon `# off: AlquimiaPasoAtras_EyE` en `load_order.txt`, o borra la carpeta, y reinicia. La partida no se modifica.

Solo sustituye `w01_m4.arc` (Espada y Escudo, estilo Alquimia). No es compatible con otros mods que cambien ese mismo archivo.

## Cómo funciona

Los movimientos de cada estilo se definen con datos. Cada arma tiene un archivo por estilo en `arc/player/quest/wNN_mS.arc` con dos partes: los **comandos** (qué botón dispara cada acción) y la **tabla de cancelaciones** (durante qué acción y en qué fotogramas se acepta cada comando).

| Archivo | Estilo |
|---|---|
| `w01_m0.arc` | Gremio |
| `w01_m1.arc` | Ataque (Striker) |
| `w01_m2.arc` | Aéreo |
| `w01_m3.arc` | Bushido |
| `w01_m4.arc` | **Alquimia** |
| `w01_m5.arc` | Valor |

`w01` es la Espada y Escudo; `w00` es la Gran Espada. El orden de los estilos se comprobó en el ejecutable con la tabla de Hunter Arts por estilo (`[2, 3, 1, 1, 3, 1]`).

Gremio tiene el comando del paso atrás (`plcmd_w01_0x0010_025a`), que se acepta al final de cada ataque, y los de soltar la carga (`026a`, `027a`, `028a`) durante el paso atrás. Alquimia no los tiene. El mod los copia con los mismos fotogramas que Gremio y los coloca detrás de los comandos propios de Alquimia. Se revisó en el código del juego que ni la evaluación de comandos ni la acción del paso atrás comprueban el estilo, así que basta con los datos.

### Regenerar el archivo

`herramientas/construir.py` crea el archivo a partir del juego original:

```
python -I herramientas/construir.py <...\data\romfs\nativeNX\arc\player\quest> <carpeta_salida>
```

Con `--tambien-4-y-9`, el paso atrás también sale tras los ataques de B, solo con el stick hacia atrás.

El script comprueba que reproduce los archivos originales byte a byte, que las filas añadidas tienen los fotogramas de Gremio y que el resto de Alquimia queda intacto y en el mismo orden.

## Créditos

- La documentación de [super-wzk/mhgu-mods](https://github.com/super-wzk/mhgu-mods) ayudó a localizar el sistema de comandos en el ejecutable de MHGU 1.4.0.
- [MHGURecomp](https://github.com/morerokk/MHGURecomp), de morerokk.

## Licencia

Las herramientas (`herramientas/`) se publican con licencia MIT; consulta [LICENSE](LICENSE). Monster Hunter Generations Ultimate y sus datos pertenecen a Capcom.

---

## English summary

Adds the Guild style **Backstep** and **Charged Slash** to the **Sword and Shield in Alchemy style** in *Monster Hunter Generations Ultimate* 1.4.0. Alchemy keeps its barrel and all its own moves.

- **Backstep:** during an attack, hold the left stick back and press A (B on an Xbox controller with position layout).
- **Charged Slash:** hold A during the backstep and release to attack.
- After the stick-A attack and the neutral-A attack, Alchemy's own follow-ups keep priority, so the backstep is not available there.

It only replaces `romfs/nativeNX/arc/player/quest/w01_m4.arc` (Sword and Shield, Alchemy). Tested on MHGURecomp 0.20.5. For the recomp, copy the `AlquimiaPasoAtras_EyE` folder into `mods`. The included text file is in Spanish.
