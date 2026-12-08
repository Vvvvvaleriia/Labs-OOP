import sys
import json
import random
from PySide6.QtWidgets import QApplication, QMainWindow, QTableWidget, QTableWidgetItem
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtGui import QGuiApplication

SERVER_NAME = "lab6_object2"
COLUMN_COUNT = 5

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

class Object2(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Object2")

        self.vector_table = QTableWidget()
        self.setCentralWidget(self.vector_table)
        self.resize(450, 300)

        QLocalServer.removeServer(SERVER_NAME)
        self.local_server = QLocalServer(self)
        self.local_server.newConnection.connect(self.on_new_connection)
        self.local_server.listen(SERVER_NAME)

    def on_new_connection(self):
        client_connection = self.local_server.nextPendingConnection()
        client_connection.readyRead.connect(lambda connection=client_connection: self.on_data_received(connection))

    def on_data_received(self, connection):
        for message in read_messages(connection):
            command = message["cmd"]
            if command == "GENERATE":
                self.generate(message)
                send_message(connection, {"cmd": "DONE"})
            elif command == "QUIT":
                QApplication.quit()

    def generate(self, message):
        count = message["n"]
        min_value = message["min"]
        max_value = message["max"]
        vector = [random.uniform(min_value, max_value) for _ in range(count)]

        row_count = (count + COLUMN_COUNT - 1) // COLUMN_COUNT
        self.vector_table.clear()
        self.vector_table.setRowCount(row_count)
        self.vector_table.setColumnCount(COLUMN_COUNT)

        for index, value in enumerate(vector):
            row = index // COLUMN_COUNT
            column = index % COLUMN_COUNT
            self.vector_table.setItem(row, column, QTableWidgetItem(f"{value:.3f}"))

        clipboard_text = "\n".join(str(value) for value in vector)
        QGuiApplication.clipboard().setText(clipboard_text)

        self.move(message["x"], message["y"])
        self.show()
        self.raise_()
        self.activateWindow()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Object2()
    sys.exit(app.exec())