from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem, QAbstractItemView, QPushButton
)

class MyTable(QDialog):
    def __init__(self, get_rows, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Таблиця графічних об'єктів")
        self.resize(450, 300)

        self.get_rows = get_rows
        self.on_select = None
        self.on_delete = None

        self.table = QTableWidget(0, 5, self)
        self.table.setHorizontalHeaderLabels(["Назва", "x1", "y1", "x2", "y2"])
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
       
        self.delete_btn = QPushButton("Видалити")
        self.delete_btn.setEnabled(False)
        self.delete_btn.clicked.connect(self._delete_selected)

        layout = QVBoxLayout(self)
        layout.addWidget(self.table)
        layout.addWidget(self.delete_btn)
        
        self.table.itemSelectionChanged.connect(self._selection_changed)
        self.refresh()

    def set_select_callback(self, callback):
        self.on_select = callback

    def set_delete_callback(self, callback):
        self.on_delete = callback

    def _selection_changed(self):
        row = self.table.currentRow()
        self.delete_btn.setEnabled(row >= 0)

        if self.on_select is not None:
            self.on_select(row if row >= 0 else None)

    def _delete_selected(self):
        row = self.table.currentRow()

        if row >= 0 and self.on_delete is not None:
            self.table.clearSelection()
            self.table.setCurrentCell(-1, -1)
            
            if self.on_select is not None:
                self.on_select(None)

            self.on_delete(row)

    def refresh(self):
        selected = self.table.currentRow()
        rows = self.get_rows()
        self.table.setRowCount(len(rows))
        
        for row, values in enumerate(rows):
            for col, value in enumerate(values):
                self.table.setItem(row, col, QTableWidgetItem(str(value)))

        if 0 <= selected < len(rows):
            self.table.selectRow(selected)
        else:
            self.table.clearSelection()