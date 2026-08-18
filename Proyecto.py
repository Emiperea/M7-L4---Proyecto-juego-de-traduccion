import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import speech_recognition as sr
import random

# ============================================================
#                   ENGLISH CHALLENGE 🇬🇧
#         Juego de consola para practicar pronunciación
# ============================================================

# ---------------------- Configuración ----------------------

# Diccionario principal del juego: cada dificultad ("1", "2", "3")
# tiene su propio diccionario interno de {palabra_en_español: traducción_en_inglés}
PALABRAS = {
    "1": {  # Fácil
        "perro": "dog",
        "gato": "cat",
        "casa": "house",
        "agua": "water",
        "libro": "book",
        "sol": "sun",
        "silla": "chair"
    },
    "2": {  # Medio
        "ventana": "window",
        "montaña": "mountain",
        "jardín": "garden",
        "escuela": "school",
        "familia": "family",
        "trabajo": "work",
        "ciudad": "city"
    },
    "3": {  # Difícil
        "libertad": "freedom",
        "desarrollador": "developer",
        "conocimiento": "knowledge",
        "oportunidad": "opportunity",
        "responsabilidad": "responsibility",
        "supervivencia": "survival",
        "inteligencia": "intelligence"
    }
}

RONDAS_POR_PARTIDA = 5   # Cuántas palabras se juegan antes de terminar la partida
DURACION_GRABACION = 4   # Segundos que dura cada grabación de audio
SAMPLE_RATE = 44100      # Calidad de muestreo del audio (muestras por segundo)

# Objeto reconocedor de voz de la librería speech_recognition.
# Se crea una sola vez y se reutiliza en todas las rondas.
recognizer = sr.Recognizer()


# ---------------------- Funciones ----------------------

def mostrar_bienvenida():
    """Imprime el título y las instrucciones iniciales del juego."""
    print("🎤 ===============================")
    print("      ENGLISH CHALLENGE 🇬🇧")
    print("=============================== 🎤")
    print()
    print("Vas a ver una palabra en español y tenés que")
    print("pronunciar su traducción al inglés en voz alta. 🗣️")
    print()


def elegir_dificultad():
    """
    Pide al usuario que elija la dificultad (1, 2 o 3).
    Si ingresa algo inválido, vuelve a preguntar hasta que
    la entrada exista como clave en el diccionario PALABRAS.
    Devuelve el string de la dificultad elegida ("1", "2" o "3").
    """
    print("Elegí una dificultad:")
    print("1️⃣ Fácil")
    print("2️⃣ Medio")
    print("3️⃣ Difícil")

    dificultad = input("👉 Elegí una opción: ").strip()
    while dificultad not in PALABRAS:  # valida que sea una clave real del diccionario
        print("⚠️ Opción inválida. Elegí 1, 2 o 3.")
        dificultad = input("👉 Elegí una opción: ").strip()

    print(f"\n✅ Dificultad seleccionada: {dificultad}\n")
    return dificultad


def elegir_palabra(dificultad, usadas):
    """
    Elige al azar una palabra en español de la dificultad indicada,
    evitando repetir palabras ya usadas en la partida actual.

    Parámetros:
        dificultad (str): "1", "2" o "3".
        usadas (set): palabras en español ya jugadas en esta partida.

    Devuelve:
        tupla (palabra_en_español, traducción_en_inglés)
    """
    # Lista de palabras de esa dificultad que todavía no se usaron
    disponibles = [p for p in PALABRAS[dificultad] if p not in usadas]

    if not disponibles:  # si ya se usaron todas, se reinicia el pool de palabras
        disponibles = list(PALABRAS[dificultad].keys())

    palabra_es = random.choice(disponibles)
    usadas.add(palabra_es)  # se marca como usada para no repetirla
    return palabra_es, PALABRAS[dificultad][palabra_es]


def grabar_audio(nombre_archivo="output.wav"):
    """
    Graba audio desde el micrófono durante DURACION_GRABACION segundos
    y lo guarda como un archivo .wav en el disco.
    """
    print(f"🎙️ Grabando... tenés {DURACION_GRABACION} segundos, ¡hablá ahora!")

    grabacion = sd.rec(
        int(DURACION_GRABACION * SAMPLE_RATE),  # cantidad total de muestras a grabar
        samplerate=SAMPLE_RATE,                 # tasa de muestreo
        channels=1,                             # 1 canal = audio mono
        dtype="int16"                           # tipo de dato de cada muestra
    )
    sd.wait()  # bloquea la ejecución hasta que termine de grabar

    wav.write(nombre_archivo, SAMPLE_RATE, grabacion)  # guarda el audio en disco
    print("✅ Grabación completa. Reconociendo...\n")


def reconocer_audio(nombre_archivo="output.wav"):
    """
    Lee el archivo de audio grabado y usa la API de Google (a través de
    speech_recognition) para transcribir lo que se dijo, en inglés.

    Devuelve:
        - El texto reconocido en minúsculas y sin espacios extra, si pudo entenderlo.
        - None si no se pudo reconocer el habla o hubo un error de conexión/servicio.
    """
    with sr.AudioFile(nombre_archivo) as source:
        audio = recognizer.record(source)  # carga todo el audio del archivo

    try:
        # language="en-US" porque el usuario debe responder en inglés
        texto = recognizer.recognize_google(audio, language="en-US")
        return texto.lower().strip()
    except sr.UnknownValueError:
        # Google no pudo entender el audio (silencio, ruido, etc.)
        return None
    except sr.RequestError as e:
        # Problema de conexión a internet o con el servicio de Google
        print(f"⚠️ Error del servicio de reconocimiento: {e}")
        return None


def jugar_ronda(dificultad, usadas, numero_ronda, puntaje, racha, mejor_racha):
    """
    Juega una ronda completa: muestra la palabra, graba la respuesta,
    la reconoce, la compara contra la traducción correcta y actualiza
    el puntaje y la racha según corresponda.

    Devuelve el puntaje, la racha y la mejor racha actualizados.
    """
    print(f"───────── Ronda {numero_ronda}/{RONDAS_POR_PARTIDA} ─────────")

    # Selecciona la palabra a traducir en esta ronda
    palabra_es, respuesta_correcta = elegir_palabra(dificultad, usadas)

    print(f"🇪🇸 Tu palabra es: {palabra_es.upper()}")
    print("🎤 Decí su traducción en inglés cuando estés listo...")
    input("👉 Presioná ENTER para empezar a grabar ")  # da tiempo antes de grabar

    grabar_audio()
    texto_reconocido = reconocer_audio()

    # Caso: no se pudo entender lo que dijo el usuario
    if texto_reconocido is None:
        print("❌ No se pudo reconocer lo que dijiste. ¡Se pierde la racha!")
        racha = 0
        print(f"⭐ Puntaje actual: {puntaje} | 🔥 Racha actual: {racha}\n")
        return puntaje, racha, mejor_racha

    print(f"🗣️ Dijiste: \"{texto_reconocido}\"")

    # Se usa "in" en vez de "==" porque a veces el reconocimiento devuelve
    # frases con palabras de más (ej: "the dog" en vez de "dog")
    if respuesta_correcta in texto_reconocido:
        puntos_ganados = 10       # puntos base por respuesta correcta
        racha += 1                # se extiende la racha de aciertos
        mejor_racha = max(mejor_racha, racha)  # guarda el récord de racha de la partida

        print(f"✅ ¡Correcto! +{puntos_ganados} puntos")

        # Bonus por racha: se otorgan una sola vez, justo al llegar a esos hitos
        if racha == 3:
            puntos_ganados += 5
            print("🔥 ¡Racha de 3! Bonus de +5 puntos")
        elif racha == 5:
            puntos_ganados += 10
            print("🔥🔥 ¡Racha de 5! Bonus de +10 puntos")

        puntaje += puntos_ganados
    else:
        # Respuesta incorrecta: se corta la racha, no se suman puntos
        print(f"❌ Incorrecto. La traducción correcta era: {respuesta_correcta}")
        racha = 0

    print(f"⭐ Puntaje actual: {puntaje} | 🔥 Racha actual: {racha}\n")
    return puntaje, racha, mejor_racha


def pantalla_fin_de_juego(puntaje, mejor_racha):
    """Muestra el resumen final de la partida: puntaje total y mejor racha."""
    print("=============================== 🏁")
    print("         FIN DEL JUEGO")
    print("=============================== 🏁")
    print(f"⭐ Puntaje final: {puntaje}")
    print(f"🔥 Mejor racha: {mejor_racha}")

    # Mensaje final según el desempeño (toque de creatividad)
    if puntaje >= 60:
        print("🏆 ¡Sos un crack del inglés!")
    elif puntaje >= 30:
        print("👍 ¡Nada mal! Seguí practicando.")
    else:
        print("💪 ¡A seguir entrenando esa pronunciación!")
    print()


def preguntar_jugar_de_nuevo():
    """
    Pregunta al usuario si quiere jugar otra partida y valida la respuesta.
    Vuelve a preguntar hasta recibir "s" o "n" (sin importar mayúsculas/espacios).
    Devuelve True si quiere jugar de nuevo, False si no.
    """
    respuesta = input("🔁 ¿Querés jugar de nuevo? (s/n): ").strip().lower()
    while respuesta not in ("s", "n"):
        print("⚠️ Opción inválida. Escribí 's' para sí o 'n' para no.")
        respuesta = input("🔁 ¿Querés jugar de nuevo? (s/n): ").strip().lower()
    return respuesta == "s"


def jugar_partida():
    """
    Controla una partida completa: elige dificultad, inicializa el
    puntaje/racha en cero y juega RONDAS_POR_PARTIDA rondas seguidas.
    Al final, muestra la pantalla de resultados.
    """
    dificultad = elegir_dificultad()
    usadas = set()      # palabras ya usadas en esta partida (para no repetir)
    puntaje = 0
    racha = 0
    mejor_racha = 0

    for numero_ronda in range(1, RONDAS_POR_PARTIDA + 1):
        puntaje, racha, mejor_racha = jugar_ronda(
            dificultad, usadas, numero_ronda, puntaje, racha, mejor_racha
        )

    pantalla_fin_de_juego(puntaje, mejor_racha)


def main():
    """
    Punto de entrada del programa. Muestra la bienvenida y arma el loop
    principal: juega una partida y, al terminar, pregunta si el usuario
    quiere jugar de nuevo. Repite hasta que responda que no.
    """
    mostrar_bienvenida()
    while True:
        jugar_partida()
        if not preguntar_jugar_de_nuevo():
            print("\n👋 ¡Gracias por jugar! See you next time!")
            break
        print()


if __name__ == "__main__":
    main()