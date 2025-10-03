import os
from datetime import datetime, timedelta
import logging
from utils.emoji_lib import get_emoji
from datetime import datetime
from conn.GestAgroConnection import GestAgroConnection as GestAgroConnection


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
