import sys
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout, 
                             QVBoxLayout, QFormLayout, QDoubleSpinBox, QLabel, 
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, 
                             QMessageBox, QFileDialog)
from PyQt5.QtCore import Qt
from PIL import Image as PILImage
from database import DatabaseManager

class FuelCalculatorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Калькулятор расхода топлива")
        self.resize(900, 500)
        self.db = DatabaseManager()
        self.current_image_path = ""
        self._setup_ui()
        self._bind_signals()
        self._load_history()

    def _setup_ui(self):
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget)
        
        self.left_panel = QVBoxLayout()
        self.main_layout.addLayout(self.left_panel, stretch=1)
        
        self.form_layout = QFormLayout()
        self.left_panel.addLayout(self.form_layout)
        
        self.spin_distance = QDoubleSpinBox()
        self.spin_distance.setRange(0, 99999)
        self.spin_liters = QDoubleSpinBox()
        self.spin_liters.setRange(0, 9999)
        self.spin_price = QDoubleSpinBox()
        self.spin_price.setRange(0, 999)
        
        self.form_layout.addRow(QLabel("Расстояние (км):"), self.spin_distance)
        self.form_layout.addRow(QLabel("Топливо (л):"), self.spin_liters)
        self.form_layout.addRow(QLabel("Цена за литр (руб):"), self.spin_price)
        
        self.edit_consumption = QLineEdit()
        self.edit_cost = QLineEdit()
        self.edit_consumption.setReadOnly(True)
        self.edit_cost.setReadOnly(True)
        
        self.form_layout.addRow(QLabel("Расход (л/100 км):"), self.edit_consumption)
        self.form_layout.addRow(QLabel("Стоимость (руб):"), self.edit_cost)
        
        self.btn_calculate = QPushButton("Рассчитать расход")
        self.btn_upload_img = QPushButton("Загрузить чек")
        self.btn_save = QPushButton("Сохранить поездку")
        
        self.btn_calculate.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; padding: 6px;")
        self.btn_save.setStyleSheet("background-color: #008CBA; color: white; font-weight: bold; padding: 6px;")
        
        self.left_panel.addWidget(self.btn_calculate)
        self.left_panel.addWidget(self.btn_upload_img)
        self.left_panel.addWidget(self.btn_save)
        
        self.right_panel = QVBoxLayout()
        self.main_layout.addLayout(self.right_panel, stretch=2)
        
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Дистанция", "Литры", "Цена", "Расход", "Стоимость"])
        self.right_panel.addWidget(self.table)

    def _bind_signals(self):
        self.btn_calculate.clicked.connect(self._logic_calculate)
        self.btn_upload_img.clicked.connect(self._logic_upload_image)
        self.btn_save.clicked.connect(self._logic_save)

    def _logic_calculate(self):
        try:
            dist = self.spin_distance.value()
            liters = self.spin_liters.value()
            price = self.spin_price.value()
            
            if dist <= 0 or liters <= 0:
                QMessageBox.warning(self, "Ошибка ввода", "Параметры должны быть больше нуля!")
                return
                
            consumption = (liters / dist) * 100
            cost = liters * price
            
            self.edit_consumption.setText(f"{consumption:.2f}")
            self.edit_cost.setText(f"{cost:.2f}")
        except ZeroDivisionError:
            QMessageBox.critical(self, "Критическая ошибка", "Деление на ноль невозможно!")

    def _logic_upload_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Выбрать чек", "", "Images (*.png *.jpg *.jpeg)")
        if file_path:
            self.current_image_path = file_path
            img = PILImage.open(file_path)
            img.thumbnail((200, 200))
            img.save("last_receipt_thumb.jpg")
            QMessageBox.information(self, "Изображение", "Чек успешно обработан через Pillow!")

    def _logic_save(self):
        if not self.edit_consumption.text():
            QMessageBox.warning(self, "Ошибка сохранения", "Сначала проведите расчет!")
            return
        self.db.add_trip(
            self.spin_distance.value(),
            self.spin_liters.value(),
            self.spin_price.value(),
            float(self.edit_consumption.text()),
            float(self.edit_cost.text()),
            self.current_image_path
        )
        self._load_history()
        QMessageBox.information(self, "Успех", "Запись добавлена в журнал поездок!")

    def _load_history(self):
        trips = self.db.get_all_trips()
        self.table.setRowCount(0)
        for row_idx, row_data in enumerate(trips):
            self.table.insertRow(row_idx)
            for col_idx, value in enumerate(row_data[:5]):
                self.table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))

    def closeEvent(self, event):
        reply = QMessageBox.question(self, 'Выход', "Закрыть приложение калькулятора?", 
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            event.accept()
        else:
            event.ignore()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FuelCalculatorApp()
    window.show()
    sys.exit(app.exec_())