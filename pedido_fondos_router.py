# chat-box-kernel/chat_router.py
import json
import logging
import os
import time
from datetime import datetime

import requests
from flask import Blueprint, request, jsonify, send_file
from controller import datosContacto, traerUsuario, obtener_saldos, buscarEmpresasAsociadas, buscarEmpresas, \
    traerEmpresas, traerEmpresa, mercadoCereales, obtenerResumenDeCereales, obtenerFichaDeCereales, \
    traerUsuarioDobleFactor
from auth_utils import verificarTelefonoUsuario
from conn.GestAgroConnection import GestAgroConnection as GestAgroConnection
pf_bp = Blueprint('pedidofondos', __name__)
usuarios_autenticados = {}
selecciones = {}

#Confirmando operación para el usuario con número: 3416435556 numero interno:  0 , cuenta: 0500981 tipo:  Transferencia  Cantidad 60000 Fecha: 2025-10-30  cbu:  19103802

@pf_bp.route('/traer-cbus', methods=['POST'])
def traer_cbus():
    #nro_celular, nro_interno, cuenta, coope
    data = request.get_json()
    nro_celular =data.get('numero', 0)
    nro_interno = data.get('numeroInterno', 0)
    cuenta = data.get('cuenta')
    coope = data.get('coope')
    if len(nro_celular) ==0 and len(nro_interno) > 10:
        nro = nro_interno
    else:
        nro = nro_celular
    if not nro or not cuenta:
        return jsonify({"error": "Faltan datos para consultar los cbu por cuenta"}), 400
    else:
        return jsonify({"message":  obtener_cbus(nro, cuenta)})


@pf_bp.route('/traer-transacciones', methods=['POST'])
def traer_transacciones():
    data = request.get_json()
    nro_celular =data.get('numero', 0)
    nro_interno = data.get('numeroInterno', 0)
    cuenta = data.get('cuenta')
    coope = data.get('coope')
    if len(nro_celular) ==0 and len(nro_interno) > 10:
        nro = nro_interno
    else:
        nro = nro_celular
    if not nro or not cuenta:
        return jsonify({"error": "Faltan datos para consultar las transacciones"}), 400
    else:
        return jsonify({"message":  obtener_transacciones(nro, cuenta)})


@pf_bp.route('/traer-sucursales', methods=['POST'])
def traer_sucursales():
    data = request.get_json()
    nro_celular =data.get('numero', 0)
    nro_interno = data.get('numeroInterno', 0)
    cuenta = data.get('cuenta')

    if len(nro_celular) ==0 and len(nro_interno) > 10:
        nro = nro_interno
    else:
        nro = nro_celular
    if not nro or not cuenta:
        return jsonify({"error": "Faltan datos para consultar las sucursales"}), 400
    else:
        return jsonify({"message":  obtener_sucursales(nro, cuenta)})





@pf_bp.route('/registrar-pedido-dinero', methods=['POST'])
def confirmar_pedidos_fondos():

    """
    nro_celular = "0"
    nro_interno = "48739389579318"
    cuenta = "1108126"
    tipo_operacion = 3
    sucursal = 0
    cantidad = 10000
    fecha_acreditacion = "2025-12-12"
    cbu = "0"
    banco_id = "11"
    idChequera = 0
    coope = "11"

    """

    data = request.get_json()
    nro_celular = data.get('numero', 0)
    nro_interno = data.get('numeroInterno', 0)
    cuenta = data.get('cuenta')
    tipo_operacion =data.get('tipo')
    sucursal = data.get('sucursal', 1)
    cantidad = data.get('cantidad', '0')
    fecha_acreditacion = data.get('fechaAcreditacion')
    cbu = data.get('cbu')
    banco_id = data.get("idBanco", 11)
    idChequera = data.get("idChequera")
    coope = data.get('coope')


    if sucursal == 0 :
        sucursal = 1

    if len(str(nro_celular)) == 0 and len(str(nro_interno)) > 10:
        nro = nro_interno
    else:
        nro = nro_celular
    modo = obtener_transacciones(nro_celular, cuenta, tipo_operacion)
    traDescri = modo["transacciones"][0]["nombre"]
    logging.info("[INFO] traDescri: "+str(traDescri))
    cbuPadron = obtener_cbus(nro, cuenta, cbu)
    if traDescri in ["Transferencias Bancarias", "Transferencia", "Transferencia Bancaria", "Transf", "Transferencias"]:
        if "cbu" in cbuPadron and isinstance(cbuPadron["cbu"], list) and len(cbuPadron["cbu"]) > 0:
            try:
                idCbuPadron = cbuPadron["cbu"][0]["idCbuPadron"]
            except (TypeError, KeyError, IndexError) as e:
                return jsonify({"message":  {
                    "code": "OK",
                    "status": 201,
                    "titulo": "CBU no disponible",
                    "respuesta": "CBU no disponible: No se encontraron CBU cargados para esta cuenta. No puede solicitarse una transferencia.\n"+str(e),
                    "cuenta": cuenta }})


                idCbuPadron = None

        else:
            logging.warning("[WARN] No se encontraron CBU cargados para Transferencia")
            return jsonify({"message": {
                "code": "OK",
                "status": 201,
                "titulo": "CBU no disponible",
                "respuesta": "😢 CBU no disponible:\n\n❌ No se encontraron CBU cargados para esta cuenta.\n\n_No puede solicitarse una transferencia._\n\nPóngase en contacto con la Cooperativa para dar de alta su cbu y así poder operar.\n\n👋 Hasta pronto.",
                "cuenta": cuenta}})
    elif traDescri in ["Cheque", "Cheques", "Cheq"]:
        idCbuPadron = 0  # No se requiere CBU
        logging.info("[INFO] Modo Cheque: CBU no requerido, seteado en 0")
    else:
        logging.warning(f"[WARN] Modo desconocido: {modo}")
        return {
            "code": "ERROR",
            "status": 400,
            "titulo": "Modo inválido",
            "descripcion": f"El modo '{modo}' no es reconocido. Debe ser 'Transferencia' o 'Cheque'."
        }
    # busco chequera
    che =0
    if idChequera > 0:
        chequera = obtener_chequeras(nro, cuenta, idChequera)
        che = chequera["chequeras"][0]["idChequera"]





    if not nro or not cuenta:
        return jsonify({"error": "Faltan datos para consultar los cbu por cuenta"}), 400
    else:
        logging.info("---------------------------------------------------------------------------")
        logging.info("Celular: " +str(nro_celular) + "\nInterno " + str(nro_interno) + "\nCuenta: " + str(cuenta) + "\nTipo Operacion: " + str(
                tipo_operacion) + "\nSucursal: " + str(sucursal) +
                "\nCantidad: " + str(cantidad) +
                "\nFecha Acreditacion: " + str(str(fecha_acreditacion)) +
                "\nCbu: " + str(cbu) +
                "\nCbu Padron: " +str(idCbuPadron)+
                "\nBanco Id: " + str(banco_id) +
                "\nChequera: " + str(che)+
                "\nCoope:"+ str(coope))

        logging.info("---------------------------------------------------------------------------")
        return jsonify({"message":  registrarPedidoFondos(nro, cuenta, tipo_operacion, cantidad, fecha_acreditacion, idCbuPadron, banco_id, sucursal, che)})







def registrarPedidoFondos(nroCelular, cuenta, tipo_operacion,cantidad, fecha_acreditacion, cbu, banco_id, sucursal, chequera_id):
    usuario = traerUsuarioDobleFactor(cuenta, nroCelular)
    nombre = usuario["nombre"] if usuario else ""
    nroInternoSn = "N"
    telefono = usuario["telefono"]

    if len(str(nroCelular)) > 10 and (telefono == '0' or telefono == '' or telefono is None):
        nroInternoSn = "S"
    else:
        nroCelular = telefono

    empresa = traerEmpresa(usuario["coope"])
    coope = usuario["coope"]
    nombre_empresa = empresa[5] if empresa else "Empresa no encontrada"
    conn = GestAgroConnection().conn
    try:

        cursor = conn.cursor()
        idChequera =chequera_id
        idSucursal = sucursal
        fechaCobro = fecha_acreditacion
        fechaSolicitud = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        fechaActualizado = fechaSolicitud
        observ =  'Ingresado desde el Chatbot de la cooperativa'
        respuesta = ''
        importe = cantidad
        estado =1
        datos = (
            coope, cuenta, tipo_operacion, cbu,
            idChequera, idSucursal,fechaCobro, fechaSolicitud, importe,
            estado, fechaActualizado, observ, respuesta,
            'CHATBOT', 1
        )
        query = """
                INSERT INTO app_fondos (
                    coope, cuenta, tipoTransaccion, destinoCbuPadron,
                    idChequera, sucursal, fechaCobro, fechaSolicitud, importe,
                    idEstado, fechaActualizado, observacion, respuesta,
                    operadorCodigo, visible
                ) VALUES (
                    %s, %s, %s, %s,
                    %s, %s, %s, %s, 
                    %s, %s, %s, %s,
                    %s, %s, %s
                )
                """

        cursor.execute(query, datos)
        conn.commit()
        id_insertado = cursor.lastrowid
        logging.info(f"[OK] Insertado correctamente: ID #{id_insertado}")
        datos = {
            "code": "OK",
            "status" : 200,
            "nro_orden": id_insertado,
            "cuenta": cuenta,
            "titulo": "Su operación fue registrada con éxito",
            "respuesta": "✅ Felicitaciones !!! 🎉🎉🎉\n\nSu gestión fue registrada bajo el nro de orden "+str(id_insertado)+".\n\n_Aguarde a que su operación sea tratada por la administración de la cooperativa._",
            "empresa": nombre_empresa,
            "descripcion": f"👍 Tramite registrado con éxito bajo el nro de orden {id_insertado}"
        }
        return datos
    except Exception as e:
        logging.error(f"[ERROR] Falló el insert: {e}")
        return {
            "code": "ERROR",
            "status": 500,
            "titulo": "Error al registrar la operación",
            "descripcion": str(e),
            "cuenta": cuenta,
            "empresa": nombre_empresa,
            "respuesta": "[ERROR] No se pudo registrar la operación"
        }
    finally:
        conn.close()

def obtener_transacciones(nroCelular, cuenta="0", id_tipo_transaccion=0):
    usuario = traerUsuarioDobleFactor(cuenta, nroCelular)
    nombre = usuario["nombre"] if usuario else ""
    nroInternoSn = "N"
    telefono = usuario["telefono"]

    if len(str(nroCelular)) > 10 and (telefono == '0' or telefono == '' or telefono is None):
        nroInternoSn = "S"
    else:
        nroCelular = telefono

    empresa = traerEmpresa(usuario["coope"])
    coope = usuario["coope"]
    nombre_empresa = empresa[5] if empresa else "Empresa no encontrada"
    conn = GestAgroConnection().conn
    cursor = conn.cursor()
    if id_tipo_transaccion == 0:
        cursor.execute("""SELECT idTipoTransaccion as idTransaccion , nombre, descripcion FROM app_transacciones_tipos WHERE coope = %s AND  visible = 1
            """, (coope,))
    else:
        cursor.execute("""SELECT idTipoTransaccion as idTransaccion , nombre, descripcion FROM app_transacciones_tipos WHERE coope = %s and idTipoTransaccion = %s AND  visible = 1
                    """, (coope, id_tipo_transaccion,))


    resumen = []
    i = 1
    for fila in cursor.fetchall():
        resumen.append({
            "indice": i,
            "idTransaccion": fila[0],
            "nombre": fila[1],
            "descripcion": fila[2]


        })
        i=i+1

    datos = {
        "code": "OK",
        "status" : 200,
        "nombre": nombre,
        "cuenta": cuenta,
        "empresa": nombre_empresa,
        "transacciones": resumen,
    }


    return datos
def obtener_cbus(nroCelular, cuenta="0", cbu="0"):
    logging.info(":::::: obtener_cbus("+str(nroCelular)+","+str(cuenta) +", "+str(cbu)+")")
    usuario = traerUsuarioDobleFactor(cuenta, nroCelular)
    nombre = usuario["nombre"] if usuario else ""
    nroInternoSn = "N"
    telefono = usuario["telefono"]

    if len(str(nroCelular)) > 10 and (telefono == '0' or telefono == '' or telefono is None):
        nroInternoSn = "S"

    else:
        nroCelular = telefono
    print("OBTENER CBU POR CUENTA: ", nroCelular, cuenta, nombre)
    empresa = traerEmpresa(usuario["coope"])
    coope = usuario["coope"]
    nombre_empresa = empresa[5] if empresa else "Empresa no encontrada"
    conn = GestAgroConnection().conn
    cursor = conn.cursor()
    if cbu != "0":
        cursor.execute("""
                   SELECT 
                    idCbuPadron, 
                    cbu, 
                    idBanco,
                    nombre AS banco_nombre,
                    descripcion AS banco_descri
                    FROM app_cbu_padron, app_bancos 
                   WHERE app_cbu_padron.coope = %s  AND app_bancos.coope = %s 
                   AND app_cbu_padron.usuario = %s AND cbu = %s AND app_bancos.idBanco = app_cbu_padron.banco
                    """, (coope, coope, cuenta, cbu))
    else :
        cursor.execute("""
                   SELECT 
                    idCbuPadron, 
                    cbu, 
                    idBanco,
                    nombre AS banco_nombre,
                    descripcion AS banco_descri
                    FROM app_cbu_padron, app_bancos 
                   WHERE app_cbu_padron.coope = %s  AND app_bancos.coope = %s 
                   AND app_cbu_padron.usuario = %s AND app_bancos.idBanco = app_cbu_padron.banco
                    """, (coope, coope, cuenta))

    resumen = []
    for fila in cursor.fetchall():
        resumen.append({
            "idCbuPadron": fila[0],
            "cbu": fila[1],
            "idBanco": fila[2],
            "bancoNombre": fila[3],
            "bancoDescripcion": fila[4],

        })

    datos = {
        "code": "OK",
        "status" : 200,
        "nombre": nombre,
        "cuenta": cuenta,
        "empresa": nombre_empresa,
        "cbu": resumen,
    }


    return datos
def obtener_pedidos_fondos(nroCelular, cuenta="0", estado = 0):
    usuario = traerUsuarioDobleFactor("0", nroCelular)
    nombre = usuario["nombre"] if usuario else ""
    nroInternoSn = "N"
    telefono = usuario["telefono"]
    if len(str(nroCelular)) > 10 and (telefono == '0' or telefono == '' or telefono is None):
        nroInternoSn = "S"
    else:
        nroCelular = telefono

    print("OBTENER PEDIDOS DE FONDOS POR CUENTA: ", nroCelular, cuenta, nombre)
    empresa = traerEmpresa(usuario["coope"])
    coope = usuario["coope"]
    nombre_empresa = empresa[5] if empresa else "Empresa no encontrada"
    conn = GestAgroConnection().conn
    cursor = conn.cursor()
    cursor.execute("""
           SELECT app_fondos.idFondos, 
            app_fondos.tipoTransaccion, 
            app_fondos.destinoCbuPadron, 
            app_fondos.idChequera, 
            app_fondos.sucursal, 
            app_fondos.fechaCobro, 
            app_fondos.fechaSolicitud,  
            app_fondos.importe , 
            app_fondos.idEstado, 
            app_fondos.observacion, 
            app_fondos.respuesta
            FROM app_fondos WHERE cuenta = %s AND coope = %s

            """, (cuenta, usuario["coope"]))

    resultado = cursor.fetchall()
    resumen = []
    for fila in resultado:
        resumen.append({
            "idPedidoFondo": fila[0],
            "tipoTransaccion": float(fila[1]),
            "destinoCbuPadron": float(fila[2]),
            "idChequera": float(fila[3]),
            "sucursal": float(fila[4]),

        })

    datos = {
        "nombre": nombre,
        "cuenta": cuenta,
        "empresa": nombre_empresa,
        "cbu": resumen,
    }


    return datos
def obtener_chequeras(nroCelular, cuenta="0", banco=0):
    usuario = traerUsuarioDobleFactor(cuenta, nroCelular)
    nombre = usuario["nombre"] if usuario else ""
    nroInternoSn = "N"
    telefono = usuario["telefono"]

    if len(str(nroCelular)) > 10 and (telefono == '0' or telefono == '' or telefono is None):
        nroInternoSn = "S"
    else:
        nroCelular = telefono


    empresa = traerEmpresa(usuario["coope"])
    coope = usuario["coope"]
    nombre_empresa = empresa[5] if empresa else "Empresa no encontrada"
    conn = GestAgroConnection().conn
    cursor = conn.cursor()
    if banco > 0:
        cursor.execute("""
                   SELECT idChequera, idBAnco, planCuenta FROM app_chequera WHERE coope = %s and idBanco = %s AND visible = 1
                    """, (coope, banco))
    else :
        cursor.execute("""
                   SELECT idChequera, idBAnco, planCuenta FROM app_chequera WHERE coope = %s AND visible = 1
                    """, (coope))

    chequeras = []
    for fila in cursor.fetchall():
        chequeras.append({
            "idChequera": fila[0],
            "idBanco": fila[1],
            "planCuenta": fila[2],


        })

    datos = {
        "code": "OK",
        "status" : 200,
        "nombre": nombre,
        "cuenta": cuenta,
        "empresa": nombre_empresa,
        "chequeras": chequeras,
    }


    return datos
def obtener_sucursales(nroCelular, cuenta="0"):
    usuario = traerUsuarioDobleFactor(cuenta, nroCelular)
    nombre = usuario["nombre"] if usuario else ""
    nroInternoSn = "N"
    telefono = usuario["telefono"]

    if len(str(nroCelular)) > 10 and (telefono == '0' or telefono == '' or telefono is None):
        nroInternoSn = "S"
    else:
        nroCelular = telefono


    empresa = traerEmpresa(usuario["coope"])
    coope = usuario["coope"]
    nombre_empresa = empresa[5] if empresa else "Empresa no encontrada"
    conn = GestAgroConnection().conn
    cursor = conn.cursor()
    cursor.execute("""SELECT idSucursal, nombre, direccion, localidadPcia FROM app_sucursales WHERE coope = %s AND VISIBLE = 1 ORDER BY idSucursal asc
                       """, (coope, ))

    sucu = []
    for fila in cursor.fetchall():
        sucu.append({
            "idSucursal": fila[0],
            "nombre": fila[1],
            "direccion": fila[2],
            "localidadPcia": fila[3],


        })

    datos = {
        "code": "OK",
        "status" : 200,
        "empresa": nombre_empresa,
        "sucursales": sucu,
    }


    return datos










@pf_bp.route('/get-empresa', methods=['POST'])
def getEmpresa():
    data = request.get_json()
    celular = data.get('celular')
    coope = data.get('coope')

    if not coope:
        return jsonify({"error": "Falta el  codigo de empresa"}), 400

    empresa = buscarEmpresas(celular, coope)

    if empresa is None:
        return jsonify({"error": "Código inválido"}), 404

    return jsonify({"message": empresa})










@pf_bp.route('/dummy', methods=['GET'])
def dummy():
    import json
    data = {
        "code": "1",
        "version": "1.0",
        "status": 200,
        "description": "ChatBox Kernel informática ",
        "name": "Chat Bot Rest, Pedidos de fondos",
        "message": "ChatBox Kernel informática",
        "functions": ["login", "dummy", "logout"]
    }
    json_output = json.dumps(data, indent=4)
    logging.info(json_output)
    return json_output


@pf_bp.route('/tester', methods=['GET'])
def prueba():
    nro_celular = "3416435556"
    cuenta = "0510651"
    numeroInterno = "0"


    return traer_sucursales(nro_celular, numeroInterno, cuenta)
