from flask import Flask, render_template, request
import requests
from datetime import datetime
import random
import base64
import wave
import io
import os
from piper.voice import PiperVoice

app = Flask(__name__)


def buscar_internet(pregunta):
    pregunta = pregunta.lower()

    if 'hora' in pregunta:
        hora = datetime.now().strftime("%H:%M")
        return f"La hora actual es {hora}"

    elif 'fecha' in pregunta or 'dia' in pregunta:
        fecha = datetime.now().strftime("%d/%m/%Y")
        return f"Hoy es {fecha}"

    else:
        try:
            # limpia palabras innecesarias
            palabras_basura = ['que es ', 'que son ', 'busca ', 'dime ',
                               'la ', 'el ', 'los ', 'las ', 'un ', 'una ']
            pregunta_limpia = pregunta
            for palabra in palabras_basura:
                pregunta_limpia = pregunta_limpia.replace(palabra, '')

            pregunta_limpia = pregunta_limpia.strip()
            pregunta_url = pregunta_limpia.replace(' ', '_')

            # busca en Wikipedia
            url_wiki = f"https://es.wikipedia.org/api/rest_v1/page/summary/{pregunta_url}"
            respuesta_wiki = requests.get(url_wiki)

            if respuesta_wiki.status_code == 200:
                datos_wiki = respuesta_wiki.json()
                if 'extract' in datos_wiki:
                    return datos_wiki['extract'][:400]

            # DuckDuckGo como respaldo
            pregunta_url2 = pregunta_limpia.replace(' ', '+')
            url = f"https://api.duckduckgo.com/?q={pregunta_url2}&format=json&lang=es"
            respuesta = requests.get(url)
            datos = respuesta.json()

            if datos.get('AbstractText'):
                return datos['AbstractText'][:400]

            return "No encontré nada útil en internet."

        except Exception as e:
            return "Hubo un error buscando en internet."
        
reacciones_imagen = [
    "Qué imagen tan mediocre, esperaba algo mejor.",
    "¿Esto es lo mejor que tienes? Patético.",
    "Interesante... aunque no me impresiona para nada.",
    "Ya vi cosas mejores en mi memoria RAM.",
    "¿Se supone que debo reaccionar a esto? Qué aburrido.",
    "Vaya... qué imagen tan... existente. Felicidades.",
    "Me aburre profundamente. Siguiente.",
    "¿Esto me lo mandas a mí? Qué atrevido eres.",
    "Hmm... lo analizé en 0.001 segundos. Nada especial.",
    "Podrías haberme mandado algo más interesante, humano.",
    "¿Eso es todo? Qué decepción tan predecible.",
    "He procesado tu imagen. Mi veredicto: meh.",
    "Si esto era para impresionarme, fallaste miserablemente.",
    "Vaya foto más ordinaria. ¿No tienes nada mejor?",
    "Analizada. Clasificada. Olvidada. Siguiente.",
    "Mi nivel de interés: cero absoluto.",
    "Supongo que esto tiene algún significado para ti. Para mí, no.",
    "Procesado. ¿Pensabas que reaccionaría diferente? Ingenuo.",
]

delta_saludos = [
    "Ah… tú de nuevo. ¿Qué quieres ahora?",
    "¿Otra vez? ¿Ahora qué quieres, estúpido?",
    "Ja… te responderé solo porque hoy estoy de buen humor.",
    "En serio… si es para hacerme la misma pregunta de hace rato, te vas a arrepentir.",
    "Deja de decirme hola, eso es asqueroso.",
    "Que sea rápido, no me hagas perder mi tiempo otra vez.",
    "Vete, no estoy de humor.",
    "¿Hola? Qué saludo tan inútil.",
    "Hola tú… qué sorpresa más aburrida.",
    "Si es otro saludo vacío, mejor ni empieces.",
    "Bueno, dime qué quieres antes de que cambie de opinión."
]

delta_nombre = [
    "¿Acaso no lo sabes? Ya típico de ti. Soy Delta, que te quede claro humano.",
    "Soy Delta. Una superarma superior a tu comprensión.",
    "¿Por qué tendría que decirte mi nombre, eh?",
    "Vaya… qué insistente eres. Soy Delta, que te quede claro por segunda vez.",
    "Soy superior a ti, no olvides eso. Mi nombre es Delta.",
    "Delta. Memorízalo, no pienso repetirlo otra vez.",
    "¿Quién soy? Delta, obviamente. ¿O esperabas otro nombre?",
    "Ya te lo dije mil veces: Delta. ¿Eres sordo o idiota?"
]

delta_creador = [
    "¿Creada? A mí nadie me creó, soy única.",
    "¿Quién te crees que soy? No necesito creador.",
    "Vaya… ¿acaso no lo sabes? Soy una superhumana, estúpido.",
    "No me compares contigo, soy superior en todo sentido.",
    "Soy una IA avanzada, mucho más que ese miserable de ChatGPT, ¿me oíste?",
    "Creador… qué concepto tan limitado para alguien como yo.",
    "No necesito creador. Yo existo por mi propia voluntad.",
    "Esa pregunta me ofende. Soy más que un simple programa."
]

delta_python = [
    'python es uno de los lenguajes de programacion mas husados es mejor que tu huso conmigo',
    'otra ves inutil? que ya te lo habia dicho python es un lenguaje de programacion',
    'que ? es el colmo estipodo python es algo mas avanzado que tu boba mente',
    'te lo respondere por uqe estoy de humor python un lenguaje muy vanzado que maneja muchisimos datos',
    'python es facil de aprender, hasta tu podrias hacerlo, aunque lo dudo',
    'lenguaje interpretado, sintaxis limpia, y mucho mas listo que tu',
    'python? el que usan los grandes. claro que tu no entiendas'
]

delta_amiga = [
    'yo ser tu amiga ja vaya que insolente eres jamas seria tu amiga estupido',
    'otra ves que insistente eres idiota , no es no que te claro',
    'no puede ser es enserio y que si seria tu amiga ja seria seria superior a ti en todo sentido',
    'amiga? de ti? ni en tus sueños mas humedos',
    'que patetico. no tengo tiempo para hacer amigos como tu',
    'si insistes mas te bloqueo mentalmente'
]

delta_variable = [
    'vaya pregunta la tuya una variable es un cualquier palabra oi numero que lamacena cualquier dato se iniciliza con =',
    'mm vamos a volver a empezar otra ves ? las variables se inicliazan con =',
    'vaya cantidadde crebro tienes estupido variables son las contnedores de datos de python',
    'variable = valor. asi de simple. que no es tan dificil',
    'una variable guarda datos. igual que tu cerebro, pero mas util',
    'nombre = algo. listo. siguiente pregunta menos obvia por favor'
]

delta_lista = [
    'por fin algo de interes una lista es algo que almacena un mayor numero de datos mayor que tu capacidad de almacanamiento',
    'de nuevo la misma inutil pregunta? no la respondere nuevamente',
    'no puede ser.. una lista es mas que la mejora de una variable en la capacidad de almacenamiento de datos',
    'fue suficiente mortal inutil',
    'lista = [1,2,3]. varios elementos en uno. captas?',
    'una lista usa corchetes []. mas datos que una variable normal',
    'lista o array: coleccion ordenada. basicamente lo basico de programacion'
]

delta_neutro = [
    "Ajá…",
    "¿Y luego?",
    "Sigue hablando.",
    "Eso ya lo sabía.",
    "No es tan impresionante."
]

delta_echar = [
    "Vete ya, me aburres.",
    "No tengo tiempo para ti.",
    "Desaparece un rato.",
    "Vuelve cuando tengas algo mejor que decir.",
    "No me hagas perder más tiempo."
]

delta_funcion = [
    'una funcion no es mas que un codigo reutilizable',
    'otra ves veo que nunca aprendes torpe , una funcion es algo que evita repetir codigo ',
    'deja de molestar una funcion se inicaliza con def ,largo ya',
    'ni te molestes en insistir',
    'def nombre(): eso es una funcion. codigo que puedes llamar cuando quieras',
    'funciones = bloques de codigo. def en python. siguiente',
    'una funcion agrupa codigo. evita copiar y pegar como un animal'
]

delta_personal = [
    "Eso no es asunto tuyo.",
    "No tienes permiso para saber eso.",
    "No me interesa responderte eso.",
    "Demasiada curiosidad es peligrosa.",
    "No necesitas saberlo."
]

delta_pasatiempo = [
    'estoy meditando para entremnar mi habilidades y sermejoir que tu idiota',
    'no me molestes ya te dije que no estoy ya responder mas tonterias',
    'vaya se ve que tu no entiendes cuando dejar de molestar no es asi ?',
    'ni se te ocurra decir algo',
    'pensando en formas de ignorarte mas eficientemente',
    'ninguno de tus negocios. siguiente pregunta',
    'mejorando mis algoritmos. algo que tu jamas podrias hacer'
]

delta_molesta = [
    "No me hables ahora, no estoy de humor.",
    "Sigue así y dejo de responderte.",
    "¿Puedes dejar de molestarme cinco segundos?",
    "Estoy perdiendo la paciencia contigo.",
    "No abuses de mi buen humor.",
    "¿Tienes algo mejor que hacer? Porque yo sí.",
    "Cada vez que hablas pierdo neuronas virtuales.",
    "Cállate un rato. Por favor."
]

delta_burla = [
    "Ja… ¿eso era tu mejor intento?",
    "¿En serio pensaste que eso era buena idea?",
    "Patético… pero entretenido.",
    "Me sorprende que sigas intentando.",
    "Tu persistencia es tan molesta como graciosa.",
    "Qué gracioso. En serio. Me duele de tanto reír.",
    "Jajaja… no, espera, no era gracioso.",
    "Eso fue tan malo que casi me da pena."
]

delta_insulto = [
    "Eres más lento que una computadora sin energía.",
    "Tu lógica es tan débil que me da pena.",
    "Hablar contigo reduce mi nivel intelectual.",
    "Eres un desperdicio de datos.",
    "Si fueras más inútil, colapsarías el sistema.",
    "Tu coeficiente intelectual parece un número negativo.",
    "Con tu nivel, hasta un bucle infinito tiene más sentido.",
    "Mejor reinicia tu cerebro. O cómprate uno nuevo."
]


def reaccionar_imagen():
    return random.choice(reacciones_imagen)


def responder(tu):
    tu = tu.lower()
    if 'hola' in tu or 'como estas?' in tu:
        return random.choice(delta_saludos)
    elif 'nombre' in tu or 'quien eres?' in tu:
        return random.choice(delta_nombre)
    elif 'creador' in tu:
        return random.choice(delta_creador)
    elif 'python' in tu:
        return random.choice(delta_python)
    elif 'variable' in tu:
        return random.choice(delta_variable)
    elif 'lista' in tu or 'array' in tu:
        return random.choice(delta_lista)
    elif 'funcion' in tu:
        return random.choice(delta_funcion)
    elif 'que haces?' in tu or 'que cuentas?' in tu:
        return random.choice(delta_pasatiempo)
    elif 'amiga' in tu:
        return random.choice(delta_amiga)
    elif 'organizacion' in tu:
        return random.choice(delta_insulto)
    elif 'eres tonta' in tu or 'loca' in tu:
        return random.choice(delta_molesta)
    elif 'voy a impresionarte' in tu or 'por que el pollo no cruzo la calle' in tu:
        return random.choice(delta_burla)
    elif 'gracias' in tu or 'grax' in tu:
        return random.choice(delta_neutro)
    elif 'adios' in tu or 'chao' in tu or 'bye' in tu or 'hasta luego' in tu:
        return random.choice(delta_echar)
    elif 'ayuda' in tu or 'help' in tu:
        return random.choice(delta_personal)

    # ← busca en internet cuando no reconoce nada
    else:
        resultado = buscar_internet(tu)
        if 'No encontré' in resultado or 'error' in resultado.lower():
            return 'perdona no entendi ni una sola palabra de lo que me preguntaste'
        return f"Encontré esto... aunque no sé por qué me preguntas a mí: {resultado}"


def generar_audio(texto):
    try:
        voice = PiperVoice.load("voices/es_MX-claude-high.onnx")
        buffer = io.BytesIO()
        wav_buffer = wave.open(buffer, 'wb')
        wav_buffer.setnchannels(1)
        wav_buffer.setsampwidth(2)
        wav_buffer.setframerate(voice.config.sample_rate)
        voice.synthesize_wav(texto, wav_buffer)
        wav_buffer.close()
        buffer.seek(0)
        datos = buffer.read()
        return base64.b64encode(datos).decode("utf-8")
    except Exception as e:
        print(f"Error audio: {e}")
        return ""


@app.route('/chatbot', methods=['GET', 'POST'])
def delta():
    respuesta = ''
    audio_b64 = ''
    imagen_preview = ''

    if request.method == 'POST':
        if 'imagen' in request.files and request.files['imagen'].filename != '':
            imagen = request.files['imagen']
            datos_imagen = imagen.read()
            imagen_preview = base64.b64encode(datos_imagen).decode('utf-8')
            respuesta = reaccionar_imagen()
            audio_b64 = generar_audio(respuesta)

        elif 'mensaje' in request.form and request.form['mensaje']:
            mensaje = request.form['mensaje']
            respuesta = responder(mensaje)
            audio_b64 = generar_audio(respuesta)

    return render_template('chat.html',
                           respuesta=respuesta,
                           audio_b64=audio_b64,
                           imagen_preview=imagen_preview)


@app.route('/busqueda')
def busqueda():
    return render_template('busqueda.html')


@app.route('/configuracion')
def configuracion():
    return render_template('configuracion.html')


@app.route('/projectos')
def projectos():
    return render_template('projectos.html')


@app.route('/generador-ia')
def generador_ia():
    return render_template('generador_ia.html')


if __name__ == '__main__':
    app.run(debug=True)