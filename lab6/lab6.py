import sys
import os
import json
from PySide6.QtWidgets import (QApplication, QMainWindow, QDialog, QFormLayout, QSpinBox, QDoubleSpinBox, QDialogButtonBox, QLabel)
from PySide6.QtGui import QAction, QCloseEvent
from PySide6.QtCore import QProcess, QTimer, Qt
from PySide6.QtNetwork import QLocalSocket

PROGRAM_FOLDER = os.path.dirname(os.path.abspath(__file__))
OBJECT_WIDTH = 450
OBJECT_HEIGHT = 300
WINDOW_GAP = 20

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

class ParamsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Параметри")
        form = QFormLayout(self)

        self.count_input = QSpinBox()
        self.count_input.setRange(1, 50)
        self.count_input.setValue(20)

        self.min_input = QDoubleSpinBox()
        self.min_input.setRange(-100, 100)
        self.min_input.setValue(-10)

        self.max_input = QDoubleSpinBox()
        self.max_input.setRange(-100, 100)
        self.max_input.setValue(10)

        form.addRow("n:", self.count_input)
        form.addRow("Min:", self.min_input)
        form.addRow("Max:", self.max_input)

        button = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        button.button(QDialogButtonBox.StandardButton.Ok).setText("Виконати")
        button.button(QDialogButtonBox.StandardButton.Cancel).setText("Скасувати")
        button.accepted.connect(self.accept)
        button.rejected.connect(self.reject)
        form.addRow(button)

class Lab6(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Lab6")
        self.status_label = QLabel("Стан: IDLE")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setWordWrap(True)
        self.status_label.setStyleSheet("font-size: 26px; font-weight: bold;")
        self.setCentralWidget(self.status_label)
        self.resize(420, 200)

        run_action = QAction("Виконати", self)
        run_action.triggered.connect(self.start_work)
        work_menu = self.menuBar().addMenu("Робота")
        work_menu.addAction(run_action)

        self.current_state = "IDLE"
        self.params = None

    def set_state(self, new_state):
        self.current_state = new_state
        self.status_label.setText(f"Стан: {new_state}")

    def start_work(self):
        if self.current_state != "IDLE":
            return
        
        dialog = ParamsDialog(self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        
        self.params = {
            "n": dialog.count_input.value(),
            "min": dialog.min_input.value(),
            "max": dialog.max_input.value(),
        }

        screen_area = self.screen().availableGeometry()
        center_x = screen_area.x() + screen_area.width() // 2

        lab6_x = center_x - self.frameGeometry().width() // 2
        self.move(lab6_x, screen_area.y())

        objects_y = screen_area.y() + self.frameGeometry().height() + WINDOW_GAP
        self.object2_position = (center_x - OBJECT_WIDTH - WINDOW_GAP // 2, objects_y)
        self.object3_position = (center_x + WINDOW_GAP // 2, objects_y)

        self.set_state("CALL_OBJ2")
        command = {
            "cmd": "GENERATE",
            **self.params,
            "x": self.object2_position[0],
            "y": self.object2_position[1],
        }
        self.call_object("object2", "lab6_object2", command, on_done=self.after_object2)

    def after_object2(self):
        self.set_state("CALL_OBJ3")
        command = {
            "cmd": "SORT",
            "x": self.object3_position[0],
            "y": self.object3_position[1],
        }
        self.call_object("object3", "lab6_object3", command, on_done=lambda: self.set_state("IDLE"))

    def call_object(self, script_name, server_name, message, on_done, attempt=0):
        connection = QLocalSocket(self)
        connection.connectToServer(server_name)

        if connection.waitForConnected(300):
            connection.readyRead.connect(lambda: self.on_reply(connection, on_done))
            send_message(connection, message)

        elif attempt == 0:
            script_path = os.path.join(PROGRAM_FOLDER, script_name + ".py")
            QProcess.startDetached(sys.executable, [script_path])
            QTimer.singleShot(700, lambda: self.call_object(script_name, server_name, message, on_done, 1))
        
        elif attempt < 20:
            QTimer.singleShot(300, lambda: self.call_object(script_name, server_name, message, on_done, attempt + 1))
        else:
            self.set_state("IDLE")
            self.status_label.setText(f"ПОМИЛКА: {script_name} не відповідає")  

    def on_reply(self, connection: QLocalSocket, on_done):
        for message in read_messages(connection):
            if message["cmd"] == "DONE":
                connection.disconnectFromServer()
                on_done()

    def closeEvent(self, event: QCloseEvent):
        for server_name in ("lab6_object2", "lab6_object3"):
            connection = QLocalSocket()
            connection.connectToServer(server_name)
            if connection.waitForConnected(200):
                send_message(connection, {"cmd": "QUIT"})
                connection.waitForBytesWritten(200)
        super().closeEvent(event)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Lab6()
    window.show()
    sys.exit(app.exec())