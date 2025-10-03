from datetime import datetime, timedelta
import bcrypt
from conn.GestAgroConnection import GestAgroConnection as GestAgroConnection
import logging

def verificarToken(usuario, token):
    conn = GestAgroConnection().conn
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM userTokens  WHERE hashId = %s and username = %s AND dateTo >= NOW()", (token, usuario))
    token_resu = cursor.fetchone()
    conn.close()
    return token_resu is not None

def generarToken(usuario):
    now = datetime.now().strftime("%Y%m%d%H%M%S")
    salt = bcrypt.gensalt(rounds=10)
    token_bcrypt = bcrypt.hashpw(now.encode(), salt)
    conn = GestAgroConnection().conn
    cursor = conn.cursor(dictionary=True)
    fecha_vencimiento = datetime.now() + timedelta(days=1)
    coope = usuario[:2]
    fecha_actual = datetime.now()
    origen = "chatbox"
    cursor.execute(
        "INSERT INTO userTokens (hashId, coope, username, dateFrom, dateTo, source) VALUES (%s, %s, %s, %s, %s, %s)",
        (token_bcrypt, coope, usuario, fecha_actual, fecha_vencimiento, origen)
    )
    conn.commit()
    conn = GestAgroConnection().conn
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM userTokens  WHERE hashId = %s", (token_bcrypt,))
    token_resu = cursor.fetchone()
    conn.close()
    return token_resu

def verificarTelefonoUsuario(nroCelular):
    conn = GestAgroConnection().conn
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM usuarios WHERE telefono = %s", (nroCelular,))
    usuarios = cursor.fetchall()
    conn.close()
    return usuarios

def validarClienteActivo(coope):
    if not coope:
        return {
            "code": "ERROR",
            "status": 400,
            "description": "Falta el parámetro 'coope'.",
            "message": "Falta el parámetro 'coope'.",
            "token": ""
        }
    conn = GestAgroConnection().conn
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT * FROM coope WHERE coope = %s AND accesoServicioChatBot = true",
            (coope,)
        )
        resultado = cursor.fetchone()
        return resultado is not None
    finally:
        cursor.close()
        conn.close()


def verificarUsuarioPorCuenta (cuenta, coope):
    conn = GestAgroConnection().conn
    cursor = conn.cursor(dictionary=True)
    try:
        if cuenta is not None:
            cursor.execute(
                "SELECT * FROM usuarios WHERE bot = 1 AND cuenta = %s AND coope = %s",
                (cuenta, coope)
            )
            usuarios = cursor.fetchall()
            return usuarios
        else:
            return []
    finally:
        cursor.close()
        conn.close()



def verificarUsuarioPorIdentificadorWhatsUp(nroIdentificador, coope):
    conn = GestAgroConnection().conn
    cursor = conn.cursor(dictionary=True)
    try:
        if nroIdentificador is not None:
            cursor.execute(
                "SELECT * FROM usuarios WHERE bot = 1 AND ident_unico_whatsupp = %s AND coope = %s and ident_unico_whatsupp <> '0'",
                (nroIdentificador, coope)
            )
            usuarios = cursor.fetchall()
            return usuarios
        else:
            return []
    finally:
        cursor.close()
        conn.close()

def verificarUsuarioPorTelefono(nroCelular, coope):
    conn = GestAgroConnection().conn
    cursor = conn.cursor(dictionary=True)
    try:
        if nroCelular:
            cursor.execute(
                "SELECT * FROM usuarios WHERE bot = 1 AND telefono = %s and coope = %s and telefono <> '0'",
                (nroCelular, coope)
            )
            usuarios = cursor.fetchall()
            return usuarios
        else:
            return []
    finally:
        cursor.close()
        conn.close()

def traerUsuarioDobleFactor(cuenta="0", nroCelular=0):
    conn = GestAgroConnection().conn
    cursor = conn.cursor(buffered=True, dictionary=True)  # defensivo y trazable

    resultados = None
    nroCelularStr = str(nroCelular).strip()

    try:
        # Validación defensiva de parámetros
        if not cuenta and not nroCelular:
            raise ValueError("Parámetros 'cuenta' y 'nroCelular' no definidos.")

        # Buscar por cuenta si está definida
        if str(cuenta) != "0":
            cursor.execute("SELECT * FROM usuarios WHERE bot = 1 AND cuenta = %s", (cuenta,))
            resultados = cursor.fetchone()

        # Si no se encontró por cuenta, buscar por teléfono o identificador según longitud
        if not resultados and int(nroCelular) > 0 and str(cuenta) == "0":
            if len(nroCelularStr) == 10:
                cursor.execute("SELECT * FROM usuarios WHERE bot = 1 AND telefono = %s", (nroCelularStr,))
            elif len(nroCelularStr) > 10:
                cursor.execute("SELECT * FROM usuarios WHERE bot = 1 AND ident_unico_whatsupp = %s", (nroCelularStr,))
            resultados = cursor.fetchone()

    except Exception as e:
        print(f"ERROR - traerUsuarioDobleFactor: {str(e)}")  # podés loguearlo en archivo si querés

    finally:
        cursor.close()
        conn.close()

    return resultados