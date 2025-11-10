
import logging
from flask import Flask, request, jsonify, Blueprint
from flask_cors import CORS
from auth_router import auth_bp, dummy, login, loginBot
from chat_bot_kernel.auth_router import logout
from chat_bot_kernel.pedido_fondos_router import obtener_cbus
from chat_router import chat_bp
from pedido_fondos_router import confirmar_pedidos_fondos, obtener_sucursales
from pedido_fondos_router import  pf_bp

from conn.GestAgroConnection import GestAgroConnection as GestAgroConnection
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
app = Flask(__name__)
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class AppChatBot(GestAgroConnection):
        def __init__(self):
            super().__init__()
            self.app = Flask(__name__)
            CORS(self.app)

            self.app.register_blueprint(auth_bp, url_prefix='/api/auth')
            self.app.register_blueprint(chat_bp, url_prefix='/api/chat')
            self.app.register_blueprint(pf_bp, url_prefix='/api/pedidofondos')
        def run(self, debug=True, host="0.0.0.0", port=5070):
            self.app.run(debug=True, host=host, port=port)


    # **🚀 Ejecutar el servidor Flask**
"""
if __name__ == "__main__":
     chatBox = AppChatBot()
     try:
       with chatBox.app.app_context():
             chatBox.run(debug=True, port=5070)

     except Exception as e:
       logging.error(f"Error al iniciar el servicio: {e}")


"""
if __name__ == "__main__":
    chatbox = AppChatBot()
    try:
        with chatbox.app.test_request_context():
            try:
                # Simulación de un token, deberías obtenerlo de tu sistema de autenticación real
                #token = "$2b$10$2wTqVeOsDBPcgOi.XuwzJ.KOB80.fb./JJIsvuYE/z/SZOs64gjMG"
                datos = confirmar_pedidos_fondos()
                datos = logout()
                logging.info(str(datos))

            except Exception as e:
                logging.error(f"Error al ejecutar el metodo: {e}")
    except Exception as e:
        logging.error(f"Error general: {e}")

