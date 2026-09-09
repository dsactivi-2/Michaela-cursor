import socket

import dotenv


def forbidden(*args, **kwargs):
    raise AssertionError("Network connection blocked for offline comparison")


socket.socket.connect = forbidden
socket.socket.connect_ex = forbidden
socket.create_connection = forbidden
dotenv.load_dotenv = lambda *args, **kwargs: False
