import json
from PySide6.QtNetwork import QLocalSocket


def send_message(connection: QLocalSocket, message: dict):
    text = json.dumps(message) + "\n"
    connection.write(text.encode("utf-8"))
    connection.flush()

def read_messages(connection: QLocalSocket):
    messages = []

    while connection.canReadLine():
        raw_line = connection.readLine()
        text = bytes(raw_line).decode("utf-8").strip()
        if text:
            messages.append(json.loads(text))

    return messages