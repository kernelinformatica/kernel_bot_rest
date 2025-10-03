from datetime import datetime, timedelta
import bcrypt
import hashlib
from flask import Blueprint, request, jsonify, Flask
from flask_cors import CORS
import os
from dotenv import load_dotenv
from conn.GestAgroConnection import GestAgroConnection as GestAgroConnection
import logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
load_dotenv()

auth_bp = Blueprint('/auth', __name__)
app = Flask(__name__)
app.config['DEBUG'] = True
load_dotenv()
API_NOMBRE = os.getenv('API_NOMBRE')
CORS(app)

@auth_bp.route('/login', methods=['POST'])
def login():
    data_json = request.get_json()
    cuenta = data_json.get('cuenta') if data_json else None
    clave = data_json.get('clave') if data_json else None
    conn = GestAgroConnection().conn
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM usuarios WHERE cuenta = %s", (cuenta,))
    user = cursor.fetchone()
    conn.close()
    if user:
        clave_md5 = hashlib.md5(clave.encode()).hexdigest()
        if clave_md5 == user['clave']:

            data = {
                "code": "OK",
                "status": 200,
                "description": "Autentificación existosa.",
                "name": API_NOMBRE,
                "message": "Autentificación existosa.",
                "token" :""
            }
            return data
    data = {
        "code": "ERROR",
        "status": 200,
        "description": "Usuario o clave incorrectos.",
        "name": API_NOMBRE,
        "message": "Usuario o clave incorrectos.",
        "token": ""

    }
    return data

#@auth_bp.route('/registrar-usuario', methods=['POST'])
def registrarUsuario(a, b, c,d):
    #data_json = request.get_json()
    numero = b#data_json.get('numero') if data_json else None
    numero_interno =  c#data_json.get('numero_interno') if data_json else 0
    cuenta = a#data_json.get('cuenta') if data_json else None
    coope =d#data_json.get('coope') if data_json else None
    if not cuenta or not numero or not coope:
        data = {
            "code": "ERROR",
            "status": 400,
            "description": "Faltan parametros 'cuenta' , 'numero', 'coope'.",
            "message": "Faltan parametros 'cuenta' , 'numero', 'coope'.",
            "token": ""
        }
        return jsonify(data), 400
    conn = GestAgroConnection().conn
    cursor = conn.cursor(dictionary=True)
    try:
        vallidarCliente = validarClienteActivo(coope)
        if vallidarCliente is not True:
            data = {
                "code": "ERROR",
                "status": 400,
                "description": f"El cliente {coope} no está habilitado para el servicio.",
                "message": f"La cooperativa {coope} no está habilitado para el servicio.",
                "token": ""
            }
            return jsonify(data), 400
        # limpio el numero de telefono o identificador unico que este vinculado a otro usuarios
        existePorTelefono = verificarUsuarioPorTelefono(numero)
        if existePorTelefono is True:
            cursor.execute("update usuarios set telefono = '' , ident_unico_whatsupp = '' WHERE coope =  %s and  telefono = %s", (coope, numero,))
        existePorIdentificador  = verificarUsuarioPorIdentificadorWhatsUp(numero)
        if existePorIdentificador is True:
            cursor.execute("update usuarios set telefono = '' , ident_unico_whatsupp = '' WHERE coope =  %s and  ident_unico_whatsupp = %s", (coope, numero,))
        cursor.execute("SELECT * FROM usuarios WHERE bot = true and coope =  %s and  cuenta = %s", (coope, cuenta,))
        user = cursor.fetchone()
        if user:
            cursor.execute(
                "UPDATE usuarios SET ident_unico_whatsupp = %s, telefono =%s  WHERE bot = true AND coope = %s AND cuenta = %s",
                (numero_interno, numero, coope, cuenta)
            )
            conn.commit()
            data = {
                "code": "OK",
                "status": 200,
                "description": f"El número {numero}, se ha vinculado con éxito a la cuenta = {cuenta}.",
                "message": f"El número {numero}, se ha vinculado con éxito a la cuenta = {cuenta}.",
                "token": ""
            }
        else:
            data = {
                "code": "ERROR",
                "status": 400,
                "description": "Cuenta incorrecta o no tiene permisos para utilizar el Bot.",
                "message": "Cuenta incorrecta o no tiene permisos para utilizar el Bot.",
                "token": ""
            }
        return jsonify(data), data["status"]
    except Exception as e:
        logging.error(f"Error al registrar usuario: {e}")
        data = {
            "code": "ERROR",
            "status": 500,
            "description": "Error interno del servidor.",
            "message": "Error interno del servidor.",
            "token": ""
        }
        return jsonify(data), 500


@auth_bp.route('/validar-cuenta', methods=['POST'])
def validarCuenta():
    data_json = request.get_json()
    cuenta = data_json.get('cuenta') if data_json else None
    if not cuenta:
        data = {
            "code": "ERROR",
            "status": 400,
            "description": "Falta el parámetro 'cuenta'.",
            "message": "Falta el parámetro 'cuenta'.",
            "token": ""
        }
        return jsonify(data), 400
    conn = GestAgroConnection().conn
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM usuarios WHERE  cuenta = %s", (cuenta,))
    user = cursor.fetchone()
    conn.close()
    if user:
        data = {
            "code": "OK",
            "status": 200,
            "description": f"La cuenta {cuenta} es válida.",

            "message": f"La cuenta {cuenta} es válida.",
            "token": ""
        }

    else:

        data = {
            "code": "ERROR",
            "status": 400,
            "description": "Cuenta incorrecta.",

            "message": "Cuenta incorrecta.",
            "token": ""

        }
    return jsonify(data), data["status"]



# Funciones Varias
def verificarUsuarioPorIdentificadorWhatsUp(nroCelular):
    conn = GestAgroConnection().conn
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM usuarios WHERE bot = 1 AND ident_unico_whatsupp = %s", (nroCelular,))
        usuarios = cursor.fetchone()
        return usuarios is not None
    finally:
        cursor.close()
        conn.close()

def verificarUsuarioPorTelefono(nroCelular):
    conn = GestAgroConnection().conn
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM usuarios WHERE bot = 1 AND telefono = %s", (nroCelular,))
        usuarios = cursor.fetchone()
        return usuarios is not None
    finally:
        cursor.close()
        conn.close()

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

def verificarToken(usuario, token):
    conn = GestAgroConnection().conn
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM userTokens  WHERE hashId = %s and username = %s AND dateTo >= NOW()", (token, usuario))
    token_resu = cursor.fetchone()
    conn.close()
    if token_resu is not None:
        return True
    else:
        return False
def generarToken(usuario):
    now = datetime.now().strftime("%Y%m%d%H%M%S")  # ej. '20250627123845'
    salt = bcrypt.gensalt(rounds=10)
    token_bcrypt = bcrypt.hashpw(now.encode(), salt)

    conn = GestAgroConnection().conn
    cursor = conn.cursor(dictionary=True)
    fecha_vencimiento = datetime.now() + timedelta(days=1)  # por ejemplo, 24hs desde ahora
    coope = usuario[:2]
    fecha_actual = datetime.now()
    origen = "chatbox"
    # Insertar nuevo token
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
    token = token_resu
    return token
def verificarTelefonoUsuario(nroCelular):

    conn = GestAgroConnection().conn
    cursor = conn.cursor()
    resultados = None
    if not resultados and nroCelular:
        cursor.execute("SELECT * FROM usuarios WHERE bot = 1 AND telefono = %s", (nroCelular,))
        resultados = cursor.fetchone()

    # Si no se encontró por teléfono, buscar por identificador único
    if not resultados and nroCelular:
        cursor.execute("SELECT * FROM usuarios WHERE bot = 1 AND ident_unico_whatsupp = %s", (str(nroCelular),))
        resultados = cursor.fetchone()

    cursor.close()
    conn.close()
    return resultados





@auth_bp.route('/dummy', methods=['GET'])
def dummy():
    import json
    data = {
        "code": "1",
        "version": "1.0",
        "status": 200,
        "description": API_NOMBRE+", servicio de autentificación funciona correctamente.",
        "name": API_NOMBRE,
        "message": API_NOMBRE+" servicio de autentificación funciona correctamente.",
        "functions": ["login", "dummy", "logout"]
    }
    json_output = json.dumps(data, indent=4)
    logging.info(json_output)
    return json_output