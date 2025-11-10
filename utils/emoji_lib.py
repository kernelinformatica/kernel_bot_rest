# emoji_lib.py

emojis = {
    "estado": {
        "ok": "✅",
        "conectado": "🟢",
        "pendiente": "⏳",
        "error": "❌",
        "advertencia": "⚠️",
        "user": "👤",
        "bloqueado": "🔒"
    },
    "acciones": {
        "aguarde": "⏳",
        "enviando": "📤",
        "recibido": "📥",
        "buscando": "🔍",
        "procesando": "🔄",
        "inicio": "🚀"
    },
    "usuario": {
        "celular": "📱",
        "usuario": "👤",
        "grupo": "👥",
        "admin": "🛡️",
        "dev": "🧑‍💻",
        "ok": "👌",
    },
    "documentos": {
        "horario": "🕒",
        "archivo": "📄",
        "reporte": "📊",
        "carpeta": "🗂️",
        "dato": "🧠"
    },
    "notificacion": {
        "info": "💬",
        "alerta": "📢",
        "fijado": "📌",
        "nuevo": "🆕"
    },
    "monedas": {
        "peso": "💰",
        "dolar": "💵",
        "euro": "💶",
        "libra": "💷",
        "yen": "💴"
    },
    "acciones_usuario": {
        "login": "🔑",
        "logout": "🚪",
        "registrar": "📝",
        "editar": "✏️",
        "eliminar": "🗑️"
    },
    "errores": {
        "imagen:": "🖼️",
        "error": "❗",
        "error_critico": "🚨",
        "error_conexion": "🌐",
        "error_autenticacion": "🔐",
        "error_permiso": "🚫"
    },
    "letras":{
        "a": "🅰️",
        "b": "🅱️",
        "c": "🌜",
        "d": "🌛",
        "e": "📧",
        "f": "🎏",
        "g": "🌀",
        "h": "♓",
        "i": "ℹ️",
        "j": "🎷",
        "k": "🎋",
        "l": "👢",
        "m": "〽️",
        "n": "🎶",
        "o": "⭕",
        "p": "🅿️",
        "q": "🍳",
        "r": "🌱",
        "s": "💲",
        "t": "🌴",
        "u": "⛎",
        "v": "✅",
        "w": "🔱",
        "x": "❎",
        "y": "🍸",
        "z": "⚡"
    },
    "numeros": {
        "uno": "1️⃣",
        "dos": "2️⃣",
        "tres": "3️⃣",
        "cuatro": "4️⃣",
        "cinco": "5️⃣",
        "seis": "6️⃣",
        "siete": "7️⃣",
        "ocho": "8️⃣",
        "nueve": "9️⃣",
        "diez": "🔟",
        "once": "🔢",
        "cero": "0️⃣"

    },
    "general": {
        "no entiendo": "🤷",
        "mantenimiento": "🛠️",
        "guardar": "💾",
        "cancelar": "❌",
        "confirmar": "✔️",
        "buscar": "🔎",
        "actualizar": "🔃"



    },
    "manos":{
        "saludo": "👋",
        "aplauso": "👏",
        "dedo_arriba": "👍",
        "dedo_abajo": "👎",
        "corazon": "❤️",
        "estrella": "⭐",
        "fuego": "🔥",
        "ok": "👌",
        "cruz": "✖️",
        "paz": "✌️",
        "dedo_indice": "☝️",
        "dedo_corazon": "🖕",
        "dedo_pulgar": "👍",
        "dedo_meñique": "🤙",
        "dedo_anular": "💍",

    },
    "mercados": {
        "mercado": "📈",
        "cereales": "🌾",
        "soja": "🌱",
        "maiz": "🌽",
        "girasol": "🌻",
        "granos": "🌾",
        "sorgo": "🌾",
        "trigo": "🌾",
        "lino": "🌾",
        "algodon": "🌾",
        "arroz": "🍚",
        "miel": "🍯",
        "cebada": "🌾",
        "avena": "🌾",
        "colza": "🌾",

    },
    "emociones": {
        "tristeza": "😢",
        "felicidad": "😊",
        "enfado": "😠",
        "sorpresa": "😲",
        "miedo": "😨",
        "amor": "❤️",
        "confusion": "😕",
        "interes": "🤔",
        "aburrimiento": "😴",
        "asco": "🤢",
        "orgullo": "😌",
        "alivio": "😌",
        "esperanza": "🌈",
        "gratitud": "🙏",
        "ansiedad": "😰",
        "confianza": "🤝",
        "admiracion": "😍",
        "satisfaccion": "😌",
        "nostalgia": "😢",
        "frustracion": "😤",
        "telefono": "📞",
        "culpa": "😔",
        },

    "flechas": {

        "arriba": "⬆️",
        "abajo": "⬇️",
        "izquierda": "⬅️",
        "derecha": "➡️",
        "circular": "🔄",
        "diagonal": "↗️",
        "igual" : "↔️"
    },
    "variaciones": {
        "descarga": "📥",
        "aumento": "📈",
        "disminucion": "📉",
        "estable": "📊",
        "volatilidad": "⚡"
    },
    "otros": {
        "confusion": "❓",
        "señala arriba": "☝️",
        "menu": "📋",
        "volver": "🔙",
        "boton": "🔘",
        "estrella": "⭐",
        "robot": "🤖",
        "chatgpt": "💬",
        "ok_limpio": "🧼",
        "check": "☑️",
        "tip": "✨",
        "error_critico": "🛑",
        "herramienta": "🧰",
        "pin": "📍",

    },


}


def get_emoji(categoria: str, clave: str) -> str:
    return emojis.get(categoria, {}).get(clave, "")
