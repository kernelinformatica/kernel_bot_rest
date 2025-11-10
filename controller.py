import os
from datetime import datetime, timedelta


import logging

from utils.emoji_lib import get_emoji
from datetime import datetime
from conn.GestAgroConnection import GestAgroConnection as GestAgroConnection
from conn.WebConnection import WebConnection as WebConnection
from auth_utils import verificarToken, traerUsuarioDobleFactor
from dotenv import load_dotenv

load_dotenv()
API_NOMBRE = os.getenv('API_NOMBRE', 'GestAgroBot')
msg_info = f"Bienvenido a {API_NOMBRE}, el bot de asistencia para usuarios de GestAgro. Aquí podrás consultar tu saldo, resumen de cereales y mercados de cereales de tu cooperativa. Para comenzar, por favor autentifícate enviando tu número de celular o cuenta."
msg_menu = f"\n\n🤖 Escribi *menu* para volver al menu principal. "
msg_instrucciones = f"\nPara descargar en formato PDF la ficha de cereal clase y cosecha que desee debe enviar: *comando + cereal  + clase + cosecha.*\n\nPor ejemplo: *5 soja 0 2425*.\n\n*Si no sabe el código de *clase*, es el que aparece al lado del nombre del cereal (Cod:000).*\n\n"


def obtener_saldos(nroCelular, moneda="PES", cuenta="0"):
    usuario = traerUsuarioDobleFactor("0", nroCelular)
    nombre = usuario["nombre"] if usuario else ""
    nroInternoSn = "N"
    telefono = usuario["telefono"]
    if len(str(nroCelular)) > 10 and (telefono == '0' or telefono == '' or telefono is None):
        nroInternoSn = "S"
    else:
        nroCelular = telefono

    print("OBTENER SALDOS: ", nroCelular, moneda, cuenta, nombre)
    empresa = traerEmpresa(usuario["coope"])
    nombre_empresa = empresa[5] if empresa else "Empresa no encontrada"
    conn = GestAgroConnection().conn
    cursor = conn.cursor()


    if str(moneda) == "PES":
        # si cuenta es mayor a 0, se busca por cuenta
        if nroInternoSn == "S":
            cursor.execute("SELECT saldo, saldoGral, saldoDif, ultActualizacion,  cuenta, nombre, coope FROM usuarios WHERE  ident_unico_whatsupp = %s",
                (nroCelular,))
        else:
            cursor.execute( "SELECT saldo, saldoGral, saldoDif, ultActualizacion,  cuenta, nombre, coope FROM usuarios WHERE  telefono = %s",
                (nroCelular,))

    elif str(moneda) == "USD":
        if nroInternoSn == "S":
            cursor.execute( "SELECT saldoDolar AS saldo, saldoGralDolar as general, saldoDifDolar as diferido, ultActualizacion, cuenta, nombre, coope FROM usuarios WHERE  ident_unico_whatsupp = %s",
                (nroCelular,))
        else:
            cursor.execute(
                "SELECT saldoDolar AS saldo, saldoGralDolar as general, saldoDifDolar as diferido, ultActualizacion, cuenta, nombre, coope FROM usuarios WHERE  telefono = %s",
                (nroCelular,))

    else:
        conn.close()
        return f"emojis('estado', 'error') No se pudo enviar el saldo, debido a un error temporal, inténte nuevamente más tarde."
    resultado = cursor.fetchone()
    msg_segun_moneda = ""
    if moneda == "PES":
        mon = "$"
        mon_nombre = "Pesos"
        msg_segun_moneda = "*pesosresumen* o el comando *10*"
    elif moneda == "USD":
        mon = "USD"
        mon_nombre = "Dólares"
        msg_segun_moneda = "*dolarresumen* o el comando *11*"

    respuesta = (
        f"*{resultado[5]}.*\n"
        f"Cuenta: *{resultado[4]}*\n\n"
        f"💰 Tu saldo actual en "+str(mon_nombre)+" es:\n\n"
        f"Vencido:     *{mon} {resultado[0]:,.2f}*\n"
        f"Diferido:     *{mon} {resultado[2]:,.2f}*\n"
        f"General:     *{mon} {resultado[1]:,.2f}*\n\n"
        f"Saldos al {str(resultado[3])}\n\n"
        f"(S.E.U.O)\n\n"
        f"Envíe el comando: "+str(msg_segun_moneda)+" para descargar el resumen en formato *PDF*.\n\n"
    )

    respuesta += f"*{nombre_empresa}* {msg_menu}"
    print(respuesta)
    return respuesta

def obtenerFichaDeCereales(nroCelular,  cereal="", clase="0", cosecha=""):

    conn = GestAgroConnection().conn
    cursor = conn.cursor()
    # traigo la información del usuario
    usuario = traerUsuarioDobleFactor("0", nroCelular)
    nombre = usuario["nombre"] if usuario else ""
    coope = usuario["coope"]
    cuenta = usuario["cuenta"] if usuario else "0"
    empresa = traerEmpresa(coope)

    nombre_empresa = empresa[5] if empresa else "Empresa no encontrada"
    cereal_codigo = buscarCodigoCereal(cereal)
    print("CEREAL CODIGO: ", cereal_codigo)
    print("OBTENER FICHA DE CEREALES: ", nroCelular, cuenta, cereal, cosecha, clase)

    cursor.execute("SELECT comprob_tipo, comprob_descri, comprob_nro, fecha,  kilos_en, kilos_sal, saldo, preimpreso FROM ficha_cereal WHERE cuenta = %s AND cereal = %s  and  cosecha = %s",
        (cuenta, cereal, cosecha))
    resultado = cursor.fetchall()
    print("RESULTADO FICHA CEREALES: ", str(cuenta)+"-"+str(cereal)+"-"+str(clase)+"-"+str(cosecha))
    respuesta = f"*{nombre}*\nCuenta: {cuenta}\n\nFicha de cereales: "+str(cereal)+"-"+str(clase)+"-"+str(cosecha)+"\n\n"
    for i, fila in enumerate(resultado, 1):
        respuesta += f"*{fila[4]:,.2f}*\n"
        respuesta += f"Kg: *{fila[4]:,.2f}*\n"
        respuesta += f"Kg2: *{fila[5]:,.2f}*\n"
        respuesta += f"Saldo: *{fila[6]:,.2f}*\n\n"

    return respuesta

def buscarCodigoCereal(cereal_input):
    conn = GestAgroConnection().conn
    cursor = conn.cursor()
    if cereal_input.isdigit():
        return cereal_input  # Ya es un código

    # Buscar el código por nombre parecido
    cursor.execute(
        "SELECT codigo_cereal FROM cereal WHERE LOWER(nombre) LIKE %s LIMIT 1",
        ('%' + cereal_input.lower() + '%',)
    )
    resultado = cursor.fetchone()
    return resultado[0] if resultado else None

def obtenerResumenDeCereales(nroCelular):
    usuario = traerUsuarioDobleFactor("0", nroCelular)
    nombre = usuario["nombre"] if usuario else ""
    coope = usuario["coope"]
    cuenta = usuario["cuenta"]
    empresa = traerEmpresa(coope)
    nombre_empresa = empresa[5] if empresa else "Empresa no encontrada"

    conn = GestAgroConnection().conn
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            cereal_descri AS cereal, 
            cosecha,  
            clase_codigo,   
            clase_descri AS clase,  
            kilos1,  
            kilos2,  
            SUM(kilos1 + kilos2) AS saldo ,
            cereal_codigo as codigo_cereal 
        FROM resu_cereal 
        WHERE cuenta = %s AND (kilos1 + kilos2) <> 0  and coope = %s
        GROUP BY cereal_descri, cosecha, clase_codigo, clase_descri, kilos1, kilos2 
        ORDER BY orden DESC;
    """, (cuenta,coope))

    resultado = cursor.fetchall()

    resumen = []
    for fila in resultado:
        resumen.append({
            "cereal": fila[0],
            "cereal_codigo": float(fila[7]),
            "cosecha": fila[1],
            "clase_codigo": fila[2],
            "clase": fila[3],
            "kilos1": float(fila[4]),
            "kilos2": float(fila[5]),
            "saldo": float(fila[6])
        })

    datos = {
        "resumen": resumen,
        "nombre": nombre,
        "cuenta": cuenta,
        "empresa": nombre_empresa
    }

    logging.info(datos)
    return datos





def obtener_saldo_con_verificacion_token(cuenta, moneda="PES", token=""):
    status = verificarToken(cuenta, token)
    if status == False:
        err = {
            "code": "ERROR",
            "status": 404,
            "description": "El token no es válido, debe autentificarse nuevamente.",
            "name": API_NOMBRE,
            "message": "El token no es válido, debe autentificarse nuevamente.",
        }
        return err
    conn = GestAgroConnection().conn
    cursor = conn.cursor()
    if moneda == "PES":
        cursor.execute("SELECT saldo FROM usuarios WHERE cuenta = %s", (cuenta,))


    elif moneda == "USD":
        cursor.execute("SELECT saldoDolar AS saldo FROM usuarios WHERE cuenta = %s", (cuenta,))
    else:
        conn.close()
        return "Moneda no soportada. Usa 'PES' o 'USD'."
    resultado = cursor.fetchone()
    if moneda == "PES":
        mon = "$"
    elif moneda == "DOL":
        mon = "USD"

    respuesta = f"💰 Tu saldo actual es {mon}{resultado[0]:,.2f}" if resultado else "No se encontró saldo."
    conn.close()
    data = {
        "name": API_NOMBRE,
        "code": "OK",
        "status": 200,
        "description": "Devuelve el saldo en la moneda solicitada.",
        "meneda" : moneda,
        "message":respuesta,
    }

    return data

def buscarEmpresas(celular, coope=0):

    conn = GestAgroConnection().conn
    cursor = conn.cursor()
    query = "SELECT coope, coope_id, coope_name, coope_descri FROM coope WHERE coope = %s"
    cursor.execute(query, (coope,))
    empresa = cursor.fetchone()
    respuesta = empresa
    # Cerrar conexión
    cursor.close()
    conn.close()

    return respuesta

def buscarEmpresasAsociadas(celular, coope=0):

    conn = GestAgroConnection().conn
    cursor = conn.cursor()
    cursor.execute("SELECT coope FROM usuarios WHERE telefono = %s",(celular,))
    datos = cursor.fetchall()
    valores = [item[0] for item in datos]
    # Crear placeholders para la consulta IN
    placeholders = ', '.join(['%s'] * len(valores))
    query = f"SELECT coope, coope_id, coope_name, coope_descri  FROM coope WHERE coope IN ({placeholders})"
    cursor.execute(query, valores)
    resultados = cursor.fetchall()

    # Mostrar los resultados
    respuesta = get_emoji('otros', 'robot')+" *Estimado:* Su celular opera con las siguientes empresas:\n\n"

    for i, fila in enumerate(resultados, 1):
        coope = fila[0]
        nombre_coope = fila[3]
        respuesta += f" {coope} - {nombre_coope} \n"

    respuesta += "\n*Escriba el codigo de la cooperativa con la que desea operar.*\n\n"
    # Cerrar conexión
    cursor.close()
    conn.close()

    return respuesta

def traerEmpresas(celular, coope=0):
    conn = GestAgroConnection().conn
    cursor = conn.cursor()
    cursor.execute("SELECT coope FROM usuarios WHERE telefono = %s", (celular,))
    datos = cursor.fetchall()
    valores = [item[0] for item in datos]
    # Crear placeholders para la consulta IN
    placeholders = ', '.join(['%s'] * len(valores))
    query = f"SELECT coope, coope_id, coope_name, coope_descri, accesoServicioChatBot  FROM coope WHERE coope IN ({placeholders})"
    cursor.execute(query, valores)
    resultados = cursor.fetchall()
    cursor.close()
    conn.close()
    # Mostrar los resultados


    return resultados



def traerUsuario(cuenta="0", nroCelular = 0):

    conn = GestAgroConnection().conn
    cursor = conn.cursor()
    if str(cuenta) == "0" or cuenta == "":
        cursor.execute("SELECT * FROM usuarios WHERE bot = 1 and telefono = %s", (nroCelular,))
    else:
        cursor.execute("SELECT * FROM usuarios WHERE bot = 1 and cuenta = %s", (cuenta,))

    datos = cursor.fetchone()
    resultados = datos
    cursor.close()
    conn.close()
    return resultados


def datosContacto(nroCelular=0, cuenta="0"):
    conn = GestAgroConnection().conn
    cursor = conn.cursor()
    usuario = traerUsuarioDobleFactor("0", nroCelular)


    if usuario is None:
        print(f"Usuario no encontrado. Teléfono: {nroCelular}, Cuenta: {cuenta}")
        return {"error": "Usuario no encontrado. Teléfono: "+str(nroCelular)+", Cuenta: "+str(cuenta)+""}

    coope = usuario["coope"]
    if len(str(nroCelular)) > 11:
        nroCelular = usuario["ident_unico_whatsupp"]
    query = f"SELECT datos_contacto  FROM coope WHERE coope = %s"
    cursor.execute(query, (str(coope),))
    resultados = cursor.fetchall()
    cursor.close()
    conn.close()

    # Concatenar todos los datos_contacto en un solo string
    texto_contacto = '\n'.join([str(r[0]) for r in resultados if r[0]])


    datos = {
        "contacto": texto_contacto if texto_contacto else "No se encontraron datos de contacto"
    }
    return datos

def traerEmpresa(coope):
    conn = GestAgroConnection().conn
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM coope WHERE coope = %s", (coope,))
    datos = cursor.fetchone()
    resultados = datos
    cursor.close()
    conn.close()
    return resultados

# MERCADO DE CERAELES DESDE LA PAGINA WEB DE CADA COOPERATIVA


def mercadoCereales_2(nroCelular, cuenta="0", tipo="disponible"):
    usuario = traerUsuarioDobleFactor(cuenta, nroCelular)
    nombre = usuario["nombre"] if usuario else ""
    coope = usuario["coope"]
    empresa = traerEmpresa(coope)
    nombre_empresa = empresa[5] if empresa else "Empresa no encontrada"

    conn = WebConnection().conn
    cursor = conn.cursor()

    hoy = datetime.today().date()
    hace_3_dias = hoy - timedelta(days=3)

    if tipo == "disponible":
        sql = (
            "SELECT prod.producto_nombre, m.precio, m.condicion, m.variacion_dia_anterior, p.nombre AS puerto_nombre, "
            "m.observaciones, m.fecha_cierre, m.id_producto AS id_producto "
            "FROM mercados_disponible_rosario m "
            "JOIN productos prod ON prod.id_producto = m.id_producto "
            "JOIN puertos p ON p.id_puerto = m.id_puerto "
            "WHERE m.coope = %s AND m.fecha_cierre BETWEEN %s AND %s"
        )
    elif tipo == "futuro":
        sql = (
            "SELECT prod.producto_nombre, mf.precio, mf.condicion, mf.variacion_dia_anterior, "
            "mf.periodo, mf.observaciones, mf.fecha_cierre, mf.id_producto as id_producto "
            "FROM mercados_futuros_rosario mf "
            "JOIN productos prod ON prod.id_producto = mf.id_producto "
            "WHERE mf.coope = %s AND mf.fecha_cierre BETWEEN %s AND %s"
        )
    else:
        return f"🛑 Tipo de mercado no válido. Use 'disponible' o 'futuro'."

    cursor.execute(sql, (coope, hace_3_dias, hoy))
    resultados = cursor.fetchall()
    cursor.close()
    conn.close()

    if not resultados:
        return f"⚠️ No hay cotizaciones recientes (últimos 3 días). Consulte nuevamente más tarde.\n\n*{nombre_empresa}*"

    # El resto del código se mantiene igual, usando `resultados` ya filtrados
    # Podés seguir con el armado de respuesta como lo tenías

    # Ejemplo de encabezado:
    respuesta = f"📈 *MERCADO {tipo.upper()}*\n\n"
    # ... (loop de armado de respuesta)
    # ... (formateo de fecha y cierre)
    # ... (msg_menu y return)

    return respuesta

def mercadoCereales(nroCelular, cuenta="0", tipo="disponible"):
    usuario = traerUsuarioDobleFactor(cuenta, nroCelular)
    nombre = usuario["nombre"] if usuario else ""
    coope = usuario["coope"]
    empresa = traerEmpresa(coope)
    nombre_empresa = empresa[5] if empresa else "Empresa no encontrada"

    conn = WebConnection().conn
    cursor = conn.cursor()

    hoy = datetime.today().date()
    hace_3_dias = hoy - timedelta(days=3)

    # Obtener la última fecha publicada para esa cooperativa
    if tipo == "disponible":
        cursor.execute(
            "SELECT MAX(fecha_cierre) FROM mercados_disponible_rosario WHERE coope = %s AND fecha_cierre <= CURDATE()",
            (coope,)
        )
    elif tipo == "futuro":
        cursor.execute(
            "SELECT MAX(fecha_cierre) FROM mercados_futuros_rosario WHERE coope = %s AND fecha_cierre <= CURDATE()",
            (coope,)
        )
    else:
        return f"🛑 Tipo de mercado no válido. Use 'disponible' o 'futuro'."

    fecha_cierre = cursor.fetchone()[0]

    if not fecha_cierre or fecha_cierre < hace_3_dias:
        cursor.close()
        conn.close()
        return f"⚠️ No hay cotizaciones recientes (últimos 3 días). Consulte nuevamente más tarde.\n\n*{nombre_empresa}*"

    # Traer los datos de esa fecha
    if tipo == "disponible":
        cursor.execute(
            "SELECT prod.producto_nombre, m.precio, m.condicion, m.variacion_dia_anterior, p.nombre AS puerto_nombre, "
            "m.observaciones, m.fecha_cierre, m.id_producto AS id_producto "
            "FROM mercados_disponible_rosario m "
            "JOIN productos prod ON prod.id_producto = m.id_producto "
            "JOIN puertos p ON p.id_puerto = m.id_puerto "
            "WHERE m.coope = %s AND m.fecha_cierre = %s",
            (coope, fecha_cierre)
        )
    else:
        cursor.execute(
            "SELECT prod.producto_nombre, mf.precio, mf.condicion, mf.variacion_dia_anterior, "
            "mf.periodo, mf.observaciones, mf.fecha_cierre, mf.id_producto as id_producto "
            "FROM mercados_futuros_rosario mf "
            "JOIN productos prod ON prod.id_producto = mf.id_producto "
            "WHERE mf.coope = %s AND mf.fecha_cierre = %s",
            (coope, fecha_cierre)
        )

    resultados = cursor.fetchall()
    cursor.close()
    conn.close()

    if not resultados:
        return f"🛑 No se encontraron datos para el mercado {tipo}."

    # Armado de respuesta
    respuesta = f"📈 *MERCADO {tipo.upper()}*\n\n"
    iconos = {
        1: "🌱", 2: "🌻", 3: "🌾", 4: "🌽", 5: "🌾", 6: "🌾", 7: "🌾",
        8: "🍯", 9: "🍚", 10: "🍵", 11: "🌾", 12: "🌾", 13: "🌱", 14: "🌱"
    }

    for fila in resultados:
        ico = iconos.get(fila[7], "🌾")
        variacion = "↔️"
        if tipo == "disponible":
            if float(fila[3]) > 0:
                variacion = "⬆️"
            elif float(fila[3]) < 0:
                variacion = "⬇️"
            precio = float(fila[1])
            precio_formateado = "{:,.2f}".format(precio)
            nombre_producto = fila[0].strip()
            respuesta += f"{ico} {nombre_producto.ljust(12)} {precio_formateado.rjust(12)} {str(fila[4]).ljust(10)}\n"
        else:
            if float(fila[2]) > 0:
                variacion = "⬆️"
            elif float(fila[2]) < 0:
                variacion = "⬇️"
            precio = float(fila[1])
            precio_formateado = "{:,.2f}".format(precio)
            nombre_producto = fila[0].strip()
            respuesta += f"{ico:<2} {nombre_producto:<10} {precio_formateado:>10} {str(fila[4]):>10} {variacion:>10}\n"

    respuesta += "\n(S.E.U.O)\n"
    respuesta += f"\nFecha de cierre: {fecha_cierre.strftime('%d/%m/%Y')}\n\n*{nombre_empresa}*"
    respuesta += msg_menu
    return respuesta

