from datetime import datetime, timedelta
import bcrypt
import hashlib
from flask import Blueprint, request, jsonify, Flask
from flask_cors import CORS
import os
from dotenv import load_dotenv
from auth_utils import generarToken, validarClienteActivo, verificarUsuarioPorTelefono, verificarUsuarioPorIdentificadorWhatsUp, traerUsuarioDobleFactor, verificarUsuarioPorCuenta
from conn.GestAgroConnection import GestAgroConnection as GestAgroConnection
import logging
load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
auth_bp = Blueprint('/auth', __name__)
app = Flask(__name__)
app.config['DEBUG'] = True
load_dotenv()
API_NOMBRE = os.getenv('API_NOMBRE')
CORS(app)




@auth_bp.route('/login-bot', methods=['POST'])
def loginBot():
    data_json = request.get_json()
    cuenta = data_json.get('cuenta') if data_json else None
    clave = data_json.get('clave') if data_json else None
    #cuenta = "1108126"
    #clave = "Cmb947"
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



@auth_bp.route('/desvincular-usuario', methods=['POST'])
def logout():
    conn = GestAgroConnection().conn
    cursor = conn.cursor(dictionary=True)
    data_json = request.get_json()
    cuenta = data_json.get('cuenta') if data_json else None
    numero = data_json.get('celular') if data_json else None
    usuario = traerUsuarioDobleFactor(cuenta, numero)
    coope = usuario["coope"] if usuario else None
    cuenta = usuario["cuenta"] if usuario else None

    if usuario:
        sql = "UPDATE usuarios SET telefono = '0', ident_unico_whatsupp = '0' WHERE coope = "+str(coope)+" AND cuenta = "+str(cuenta)+" AND bot = '1'"

        cursor.execute(
            "UPDATE usuarios SET telefono = '0', ident_unico_whatsupp = '0' WHERE coope = %s AND cuenta = %s AND bot = 1",
            (coope, cuenta)
        )
        logging.info("SQL DE DESVINCULACION: ", sql)
        conn.commit()
        conn.close()
        data = {
                "code": "OK",
                "status": 200,
                "description": "✅ El proceso de desvinculación se realizó con éxito\n\n👋 hasta pronto.",
                "name": API_NOMBRE,
                "message":  "✅ El proceso de desvinculación se realizó con éxito\n\n👋 hasta pronto.",
                "token": ""
            }
        return jsonify(data), 200

    data = {
        "code": "ERROR",
        "status": 500,
        "description": "Usuario no encontrado.",
        "name": API_NOMBRE,
        "message": "Usuario no encontrado.",
        "token": ""

    }
    return jsonify(data), 500


@auth_bp.route('/login', methods=['POST'])
def login(usuario, clave):
    conn = GestAgroConnection().conn
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM usuarios WHERE cuenta = %s", (usuario,))

    user = cursor.fetchone()
    logging.info(":::: USUARIO ENCONTRADO ::::")
    logging.info(user)
    conn.close()
    if user:
        clave_md5 = hashlib.md5(clave.encode()).hexdigest()
        # evaluo los dos hashes

        if clave_md5 == user['clave']:
            # me tengo que fijar si hay token vigente si no tengo que generar uno nuevo
            conn = GestAgroConnection().conn
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT COUNT(*) as cantidad FROM userTokens  WHERE username = %s AND dateTo >= NOW()", (usuario,))
            resu = cursor.fetchone()
            conn.close()
            token_existe = resu['cantidad']
            if token_existe > 0:
                conn = GestAgroConnection().conn
                cursor = conn.cursor(dictionary=True)
                cursor.execute("SELECT hashId FROM userTokens  WHERE username = %s AND dateTo >= NOW()", (usuario,))
                token_resu = cursor.fetchone()
                conn.close()
                token = token_resu["hashId"]
            else:
                token_nuevo = generarToken(usuario)
                token = token_nuevo["hashId"]
            data = {
                "code": "OK",
                "status": 200,
                "description": "Autentificación existosa.",
                "name": API_NOMBRE,
                "message": "Autentificación existosa.",
                "token" : str(token)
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








@auth_bp.route('/registrar-usuario', methods=['POST'])
def registrarUsuario():
    data_json = request.get_json()
    numero = None
    numero_interno = None
    cuenta = None
    coope = None
    if data_json:
        numero = data_json.get('numero')
        numero_interno = data_json.get('numeroInterno')
        cuenta = data_json.get('cuenta')
        coope = data_json.get('coope')
    if not cuenta or not coope:
        data = {
            "code": "ERROR",
            "status": 400,
            "description": "Faltan parametros,  Número: "+str(numero)+", Número Interno: "+str(numero_interno)+".",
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
        et="N"
        ei="N"
        if numero and len(str(numero)) > 0:
            existePorTelefono = verificarUsuarioPorTelefono(numero, coope)
            if existePorTelefono:
                et = "S"
                for usuario in existePorTelefono:
                    logging.info(f"Desvinculando teléfono de usuario: {usuario.get('cuenta', '')}")
                    cursor.execute("UPDATE usuarios SET telefono = '0', ident_unico_whatsupp = '0' WHERE coope = %s AND telefono = %s AND cuenta = %s", (coope, numero, usuario['cuenta']))
        if numero_interno and len(str(numero_interno)) > 0:
            existePorIdentificador = verificarUsuarioPorIdentificadorWhatsUp(numero_interno, coope)
            if existePorIdentificador:
                ei = "S"
                for usuario in existePorIdentificador:
                    logging.info(f"Desvinculando identificador WhatsApp de usuario: {usuario.get('cuenta', '')}")
                    cursor.execute("UPDATE usuarios SET telefono = '0', ident_unico_whatsupp = '0' WHERE coope = %s AND ident_unico_whatsupp = %s AND cuenta = %s", (coope, numero_interno, usuario['cuenta']))
        if et == "N" and ei == "N":
            existePorCuenta = verificarUsuarioPorCuenta(cuenta, coope)
            for usuario in existePorCuenta:
                logging.info(f"Desvinculando identificador WhatsApp por cuenta: {usuario.get('cuenta', '')}")
                cursor.execute(
                    "UPDATE usuarios SET telefono = '0', ident_unico_whatsupp = '0' WHERE coope = %s AND cuenta = %s",
                    (coope, usuario['cuenta']))

        cursor.execute("SELECT * FROM usuarios WHERE bot = true and coope =  %s and  cuenta = %s", (coope, cuenta,))
        user = cursor.fetchone()
        if user:
            if numero_interno is None:
                numero_interno = '0'
            if numero is None:
                numero = '0'
            cursor.execute(
                "UPDATE usuarios SET ident_unico_whatsupp = %s, telefono =%s  WHERE bot = true AND coope = %s AND cuenta = %s",
                (numero_interno, numero, coope,cuenta)
            )
            conn.commit()
            data = {
                "code": "OK",
                "status": 200,
                "description": f"El número {numero} - Nro Interno: {numero_interno}, se ha vinculado con éxito a la cuenta = {cuenta}.",
                "message": f"El número {numero} - Nro Interno: {numero_interno}, se ha vinculado con éxito a la cuenta = {cuenta}.",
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