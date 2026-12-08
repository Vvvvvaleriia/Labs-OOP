import sys
import json
from PySide6.QtWidgets import QApplication, QMainWindow, QTableWidget, QTableWidgetItem
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtGui import QGuiApplication

SERVER_NAME = "lab6_object3"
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

class Object3(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Object3")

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
            if command == "SORT":
                self.sort_from_clipboard(message)
                send_message(connection, {"cmd": "DONE"})
            elif command == "QUIT":
                QApplication.quit()

    def sort_from_clipboard(self, message):
        clipboard_text = QGuiApplication.clipboard().text()
        numbers = [float(part) for part in clipboard_text.split()]
        sorted_vector = sorted(numbers)

        row_count = (len(sorted_vector) + COLUMN_COUNT - 1) // COLUMN_COUNT
        self.vector_table.clear()
        self.vector_table.setRowCount(row_count)
        self.vector_table.setColumnCount(COLUMN_COUNT)

        for index, value in enumerate(sorted_vector):
            row = index // COLUMN_COUNT
            column = index % COLUMN_COUNT
            self.vector_table.setItem(row, column, QTableWidgetItem(f"{value:.3f}"))

        self.move(message["x"], message["y"])
        self.show()
        self.raise_()
        self.activateWindow()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Object3()
    sys.exit(app.exec())