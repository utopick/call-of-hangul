# Call of Hangul · Manual

[English](MANUAL.md) · [Volver al README](../README.md)

1. [Primeros pasos](#primeros-pasos)
2. [La pantalla de inicio](#la-pantalla-de-inicio)
3. [La batalla](#la-batalla)
4. [Práctica](#práctica)
5. [Cómo se escribe cada idioma](#cómo-se-escribe-cada-idioma)
6. [Los castillos](#los-castillos)
7. [El mercado](#el-mercado)
8. [El teclado y las manos](#el-teclado-y-las-manos)
9. [Jugadores, estadísticas y rangos](#jugadores-estadísticas-y-rangos)
10. [El libro de palabras y tus propias palabras](#el-libro-de-palabras-y-tus-propias-palabras)
11. [Ajustes](#ajustes)
12. [Teclas de un vistazo](#teclas-de-un-vistazo)
13. [Problemas frecuentes](#problemas-frecuentes)

## Primeros pasos

Abre el juego y crea un **jugador**: escribe un nombre y elige una imagen. Cada jugador guarda en este dispositivo sus ajustes, su progreso con las palabras, sus palabras propias y sus estadísticas. Puedes añadir más jugadores, cambiar de uno a otro y editar el nombre y la imagen más tarde desde **Stats**.

Funciona en móviles, tabletas y ordenadores. En el móvil se escribe con el teclado de la pantalla; en el ordenador, con tu teclado de verdad (el de la pantalla queda como mapa, o puedes ocultarlo en Ajustes).

## La pantalla de inicio

- **Meaning** es el idioma que lees; **I type**, el que escribes. Vale cualquier pareja de 한국어, 日本語, Español e English. **⇅** las intercambia.
- **Both ways** cambia a veces el sentido, enemigo a enemigo.
- **Recall** oculta la palabra hasta que el enemigo llega a la mitad del campo: tienes que recordarla por su significado.
- **Words / Sentences / Both** elige qué llevan los enemigos. En *Both*, las frases largas aparecen según suben las oleadas.
- **Calm / Normal / Hard** marca lo rápido que andan los enemigos y lo fuerte que golpean la muralla.
- **Castle**: *Auto* elige el castillo del idioma del significado; también puedes elegir uno.
- **PLAY** empieza la defensa; **PRACTICE**, el modo tranquilo; **VERSUS**, un duelo contra alguien en otro dispositivo.
- Abajo: el libro de palabras (**Words**), **Settings**, **Help**, **Players** y, en ordenador, **Full screen**.

## La batalla

Los monstruos salen por las puertas del castillo enemigo, arriba del campo, y corren hacia tu muralla, cada uno con un estandarte con una palabra. El castillo enemigo es el del idioma que escribes (el tuyo, abajo, es el del idioma que lees); en un duelo es el de tu rival. La línea pequeña es el significado; la grande, lo que escribes.

- **Elige objetivo escribiendo.** La primera tecla fija al monstruo más cercano cuya palabra empieza por ella. Unos corchetes dorados marcan el objetivo y tus arqueros apuntan a él. Su palabra aparece además en grande en un estandarte arriba del campo, así sigues lo que escribes sin buscar al monstruo.
- **Cada tecla correcta** dispara una flecha. **Una tecla equivocada** rompe la racha y hace parpadear en rojo al objetivo. **Retroceso** o **Esc** lo sueltan.
- **Al terminar la palabra** cae el monstruo (algunos llevan dos palabras, el jefe varias). Oyes la palabra y ganas monedas: más por palabras largas y rachas largas.
- **Si un monstruo llega a la muralla**, esta pierde fuerza y esa palabra volverá más a menudo. Si la muralla cae, se acaba la partida.
- Las **oleadas** son cada vez más largas y rápidas, y las palabras más largas. Cada quinta oleada termina con un **jefe**.
- Cada **6 palabras perfectas** (sin fallos) ganas una andanada gratis de flechas de fuego.

En cada castillo hay cinco clases de monstruo: uno **básico**, una **bestia rápida** que salta, un **espíritu** que flota y se mece, uno **pesado** con dos palabras y el **jefe**.

## Práctica

El modo tranquilo. Aparece una palabra o frase cada vez, en letras grandes en la mitad superior, con un monstruo debajo. Nada se mueve, nada llega a la muralla, no hay tiempo.

- **Intro** (⏭ en el teclado de la pantalla) salta la palabra y muestra la respuesta; las saltadas vuelven más a menudo.
- **Tab** (🔊) pronuncia la palabra.
- **Pausa** (Esc o ⏸) ▸ **End session** muestra tus resultados: palabras, precisión, pulsaciones por minuto, mejor racha y las palabras escritas o saltadas.

## Duelo (Versus)

Dos jugadores, dos dispositivos, dos castillos. Cada uno defiende el suyo en sus propios idiomas: uno puede escribir coreano mientras el otro escribe español.

- **Presión** 🔥. Cada monstruo que derrotas sube la presión de tu rival, y los suyos suben la tuya. Con presión, los monstruos llegan más rápido y corren más a la vez; un resplandor rojo arriba del campo lo indica. Las palabras largas, los jefes, las palabras sin fallos y las rachas de 10 o más empujan más. La presión baja poco a poco sola.
- **Con la presión al máximo** llega un monstruo extra, teñido de rojo y con el nombre del rival, a la muralla del que está bajo presión.
- **La muralla de tu rival** cruza la parte de arriba del campo, con el estilo de su castillo. Los monstruos salen por sus puertas, y se agrieta cuando el castillo de tu rival recibe golpes. La placa muestra su nombre, cuántos monstruos ha derrotado ☠, su muralla (barra verde) y su presión (barra naranja). La barra superior muestra tu presión 🔥 y tus bajas ☠.
- El duelo no tiene oleadas ni mercado: el nivel sube cada 40 segundos, con un jefe cada cuatro niveles. **Gana la última muralla en pie.** Las flechas de fuego (**Intro**) y la congelación (**Tab**) funcionan como siempre.
- **Esc** o ⏸ no pausan el duelo (tu rival sigue jugando): abren un menú desde el que puedes irte, y eso cuenta como derrota, o bloquear a tu rival.
- Al terminar, **Rematch** empieza otro duelo cuando lo pulsan los dos.

**El servidor de emparejamiento.** El duelo necesita un servidor que empareja a los jugadores y pasa las jugadas; su dirección va en **Settings ▸ Matchmaking server** (por ejemplo `wss://versus.example.com`). Todo pasa por ese servidor, nunca directamente de un dispositivo a otro, así que ningún jugador conoce la dirección de internet de otro. El servidor es versus-kit (un repositorio aparte de utopick, compartido con sus otros juegos).

**Tu nombre de duelo.** La primera vez que abres el duelo eliges un nombre público de tres palabras, un animal, una cosa y algo de la naturaleza, como `Otter_Kettle_Daisy`. El ✏️ de al lado lo cambia más tarde. Cada nombre se usa una sola vez por servidor, así que si alguien ya tiene el tuyo, cambia una palabra o pulsa **Roll again**. Los demás jugadores solo ven ese nombre: nunca tu nombre de jugador, tu imagen ni nada que escribas. No hay chat de ningún tipo, así que nadie puede escribir a nadie. Cada jugador de un dispositivo tiene su propio nombre de duelo.

**Tres formas de jugar.**

- **Create a match** te da un código de 4 letras para alguien que conoces; lo escribe y pulsa **Join**. El código vale una vez, durante 10 minutos.
- **🎲 Random** te empareja con quien esté esperando y lea y escriba los mismos dos idiomas que tú.
- **👥 Friends** muestra tus amigos, marca quién está conectado y te deja jugar con ellos: **Play** junto a un amigo le invita y espera (verá un botón **Play** con tu nombre al abrir el duelo), y **Play any friend** espera al primer amigo que también esté esperando.

**Amigos.** Después de un duelo por código, los dos jugadores pueden pulsar **➕ Add friend**. Cuando lo pulsáis los dos, sois amigos, y cada juego le dice al otro tu nombre de jugador una vez, así que desde entonces veis el nombre real del otro. Ese nombre se queda en tu dispositivo; el servidor nunca lo guarda. **✕** en la lista de amigos quita a un amigo para los dos. Los duelos al azar siempre muestran el nombre de tres palabras.

**Bloquear.** **🚫 Block** está en el menú del duelo (Esc), en la pantalla final y junto a tus rivales recientes en **Friends**. Después, el servidor nunca más os empareja, ni por código, ni al azar, ni como amigos, y si erais amigos dejáis de serlo. Al otro jugador no se le avisa. **Unblock** en la lista de bloqueados lo deshace.

**Cuando un rival se va.** Si tu rival se va o pierde la conexión a mitad del duelo, un sustituto toma su castillo y sigue al ritmo que llevaba, así que puedes terminar el duelo.

**La clasificación.** **🏆 Scoreboard** muestra victorias, derrotas y duelos jugados de cada nombre de duelo del servidor, con tu puesto. Un duelo cuenta cuando los dos juegos coinciden en quién ganó. Un duelo contra un sustituto solo cuenta si ganas y tu rival se fue pasados los primeros 20 segundos; quien se fue se lleva la derrota. Dos jugadores en la misma conexión a internet, como hermanos o compañeros de clase, cuentan como cualquier otro.

**Pasar a otro dispositivo.** Tu jugador de duelo pertenece al perfil y al navegador donde lo creaste, pero puedes llevarlo a un móvil o una tableta nueva. En el dispositivo antiguo, abre el duelo y pulsa **📲 Move to another device**: aparece un código de 8 caracteres. En el nuevo, abre el duelo y pulsa **📥 I have a transfer code** (también está en la pantalla del nombre la primera vez), escribe el código y pulsa **Move here**. El dispositivo nuevo juega entonces con el mismo nombre de duelo, tus amigos, bloqueos y puntos, y recibe también los nombres reales de tus amigos directamente del antiguo. El dispositivo antiguo suelta ese jugador al momento y avisa de que se ha ido; la próxima vez que abra el duelo empezará con un nombre nuevo. El código sirve una vez, durante 10 minutos, y solo mientras el dispositivo antiguo lo sigue mostrando, así que deja esa pantalla abierta hasta terminar. No se lo enseñes a nadie más, porque quien lo escriba primero se queda con tu jugador de duelo. Tus rivales recientes se quedan en el dispositivo antiguo.

## Cómo se escribe cada idioma

### Coreano (한국어)

No hace falta teclado coreano: el juego lee tus teclas con la distribución estándar **두벌식** y compone las sílabas.

- Una tecla por jamo, en orden: 닭 = ㄷ ㅏ ㄹ ㄱ, 과 = ㄱ ㅗ ㅏ, 의 = ㅇ ㅡ ㅣ.
- **Mayús** da las consonantes dobles y dos vocales: ㅃ ㅉ ㄸ ㄲ ㅆ ㅒ ㅖ.
- La barra sobre el teclado muestra lo escrito tal como lo mostraría un teclado coreano.

### Japonés (日本語)

Escribe en **romaji**, como con un teclado japonés; los kana se completan al escribir. El kanji aparece junto al significado.

- Valen las grafías habituales: **shi / si**, **chi / ti**, **tsu / tu**, **fu / hu**, **ji / zi**, **sha / sya**, **cha / tya**, **ja / jya / zya**.
- **ん**: escribe **nn** antes de vocal, y o n (こんにちは = ko**nn**nichiha); basta una **n** antes de otras consonantes y al final.
- **っ**: dobla la consonante siguiente (きって = ki**tt**e, まっちゃ = ma**cch**a o ma**tch**a).
- **ー** (vocal larga): la tecla **-**; repetir la vocal también vale (コーヒー = ko-hi- o koohii).
- は como partícula se escribe **ha**; を, **wo** (u o).

### Español

- **Las tildes se escriben** (en Ajustes pueden ser opcionales). Pulsa **´** y luego la vocal: á é í ó ú. **Mayús + ´** y luego u da **ü**.
  - En un teclado español, usa tu tecla ´.
  - En otros teclados, usa **'** (apóstrofo) y luego la vocal, y **"** y luego u para la ü. En Mac, Opción+e y la vocal también funciona.
  - En el teclado de la pantalla, la ´ está a la derecha de la Ñ.
- La **ñ** tiene su tecla (Ñ en teclados españoles y en el de la pantalla). Con tildes opcionales, la n también vale.
- La puntuación (¿ ? ¡ ! y comas) se ve, pero no se escribe.

### Inglés

Solo letras y espacios; las mayúsculas y la puntuación se saltan.

## Los castillos

El idioma del significado elige el castillo (o elígelo en la pantalla de inicio). Cada uno tiene sus monstruos, arqueros, suelo, estandartes, escala musical y ritmo de tambor, y sus propios nombres para los objetos del mercado, las monedas y las oleadas.

| Castillo | Monstruos | Jefe | Arqueros |
|---|---|---|---|
| **성** fortaleza coreana (Joseon) | duendes dokkaebi, fantasmas gwisin, tigres, segadores jeoseung saja | la zorra de nueve colas (구미호) | arqueros Joseon con sombrero gat |
| **Castillo** español | trasgos, meigas en escoba, lobos, el ojáncano de un ojo | el Cuélebre, serpiente alada | arqueros castellanos con morrión |
| **Fort** fortaleza costera inglesa | piratas, piratas fantasma, monos pirata, brutos con ancla | el Capitán pirata | arqueros con la cruz roja |
| **城** castillo japonés | bárbaros con cuernos, chamanes, lobos de guerra, berserkers | el señor de la guerra bárbaro | ashigaru con jingasa |

## El mercado

Tras cada oleada recibes un premio y puedes gastar monedas. Los nombres cambian con el castillo; lo que hacen, no.

| Objeto | Efecto | Precio |
|---|---|---|
| Reparar muralla | +30 de muralla | 15 |
| Muralla gruesa | +25 de muralla máxima y cura 25 (hasta nivel 6) | 35, y +25 por nivel |
| Defensa que frena (estatuas Haetae, abrojos, foso, komainu) | los enemigos de la parte baja van un 15 % más lentos por nivel (hasta nivel 3) | 50 / 90 / 140 |
| Explosión (tambor de guerra, cañón, taiko) | cada racha de 25 teclas empuja hacia atrás a todos los enemigos (hasta nivel 3) | 45 / 80 / 120 |
| Flechas de fuego (**Intro**) | una andanada destruye al enemigo más cercano, o quita una palabra al jefe (hasta 5) | 30 |
| Congelación (talismán, agua bendita, cortina de humo, ofuda) (**Tab**) | todos los enemigos se paran 4 segundos (hasta 5) | 25 |

Las flechas de fuego y la congelación se saltan la escritura: esas palabras no cuentan como aprendidas.

## El teclado y las manos

- El **teclado de la pantalla** usa la distribución real del idioma que escribes: coreano 두벌식 (con los jamo en las teclas), español ISO (con Ñ y ´), japonés JIS (con kana) o US para inglés. Las teclas se hunden al pulsarlas, toques la pantalla o uses tu teclado.
- **Tab** congela (🔊 en práctica), **Intro** lanza flechas de fuego (⏭ en práctica), **←** suelta el objetivo, y las insignias muestran cuántas te quedan.
- **Key hints** hace brillar en dorado la siguiente tecla, Mayús incluida cuando hace falta.
- **Finger guide** muestra dos **manos translúcidas** apoyadas en la fila central (A S D F y J K L Ñ), con los pulgares en el espacio. El dedo que debe pulsar la siguiente tecla se estira hacia ella en rojo y la tecla queda marcada. Para una tecla con Mayús, el meñique de la otra mano va a Mayús. La franja de color bajo cada tecla indica su dedo.
- **Dark keyboard** cambia a las teclas oscuras.

## Jugadores, estadísticas y rangos

**Stats** (desde la pantalla de inicio) muestra, para el jugador actual:

| Dato | Qué cuenta |
|---|---|
| Best keys / min | las mejores pulsaciones por minuto en una sesión (de 20 s y 30 teclas o más) |
| Average keys / min | todas las teclas correctas entre todo el tiempo jugado |
| Longest streak | más teclas correctas seguidas |
| Accuracy | teclas correctas sobre el total |
| Words typed | palabras completadas |
| Words mastered | palabras escritas bien 3 veces o más |
| Best score, best wave | del jugador, y mejor oleada por castillo |
| Time played, sessions | totales |

También hay una gráfica de pulsaciones por minuto de las últimas 30 sesiones (dorado: defensa, verde: práctica) y una tabla con las últimas sesiones.

**Experiencia y rangos.** Ganas 10 XP por palabra, 25 XP por oleada superada y algo más por rachas largas.

| Rango | XP |
|---|---|
| 🪵 Recruit | 0 |
| 🏹 Archer | 300 |
| 🛡️ Guard | 1.200 |
| ⚔️ Captain | 3.000 |
| 🎖️ Commander | 7.000 |
| 👑 General | 15.000 |
| 🐉 Legend | 30.000 |

**Settings ▸ Reset progress** borra el progreso y las estadísticas del jugador; **Delete player** lo elimina de este dispositivo. Ambos piden dos toques.

## El libro de palabras y tus propias palabras

**Words** muestra cada tema para la pareja de idiomas actual y cuántas palabras conoces. El interruptor de cada tema lo incluye o lo deja fuera del juego; ábrelo para ver sus palabras (toca una para oírla). Los puntos verdes cuentan las veces que la escribiste bien; un punto rojo indica que ha llegado a la muralla.

**My words** guarda tu propia lista para la pareja actual, una por línea:

```
고양이 = cat
gato = cat [mascota]
猫(ねこ) = cat
```

- A la izquierda va el primer idioma de la pareja en el orden coreano, japonés, español, inglés; la pantalla indica cuál.
- Las notas entre [corchetes] se muestran, no se escriben.
- Japonés: kanji con la lectura entre paréntesis, `猫(ねこ)`, o solo kana.
- Las entradas con espacios cuentan como frases.

## Ajustes

| Ajuste | Qué hace |
|---|---|
| Key hints | la siguiente tecla brilla |
| Screen keyboard | muestra u oculta el teclado (necesario en el móvil) |
| Finger guide | las manos y los colores por dedo |
| Voice | pronuncia cada palabra derrotada en el idioma que escribes (solo voces sin conexión; la pantalla lista las del dispositivo) |
| Sound / Rhythm | efectos de sonido / el ritmo de tambor en batalla |
| Dark keyboard | teclas oscuras |
| Spanish accents | *Required*: hay que escribir á, é, ñ… *Optional*: la letra sin tilde también vale |

## Teclas de un vistazo

| Tecla | En batalla | En práctica |
|---|---|---|
| Letras | escribir | escribir |
| Espacio | espacio en frases | espacio en frases |
| Mayús | consonantes dobles coreanas y ㅒ ㅖ, ¨ en la tecla ´ | igual |
| ´ o ' | tilde española, luego la vocal | igual |
| Intro | flechas de fuego | saltar la palabra |
| Tab | congelar | pronunciar |
| Retroceso | soltar el objetivo | soltar |
| Esc | soltar, o pausa (en duelo: el menú para salir) | pausa |

## Problemas frecuentes

- **La tecla ´ no hace nada.** Pulsa ´ y después la vocal (no a la vez). En teclados sin ´, usa el apóstrofo '.
- **No hay voz.** El juego solo usa voces instaladas en tu dispositivo, para no depender de la red. Añade una voz del idioma en los ajustes de voz del sistema (Settings muestra cuáles encontró).
- **Mis jugadores han desaparecido.** Se guardan en el navegador en el que juegas. Otro navegador, una ventana privada, o la app instalada frente a la web pueden tener cada uno sus propios jugadores.
- **No aparece pantalla completa.** Solo sale donde el navegador lo permite (no en iPhone).
- **Se ve una versión antigua.** Recarga la página; la copia sin conexión se actualiza cuando hay red.
