import sys
import subprocess

from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QSpinBox,
    QMessageBox,
    QProgressBar,
)
from PyQt6.QtCore import Qt, QTimer


class ShutdownTimer(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Linux Shutdown Timer")
        self.resize(420, 300)

        self.remaining = 0
        self.total = 0

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_timer)

        self.build_ui()

    def build_ui(self):

        self.setStyleSheet("""
            QWidget{
                background:#202124;
                color:white;
                font-size:14px;
            }

            QPushButton{
                background:#1976D2;
                border:none;
                border-radius:8px;
                padding:8px;
            }

            QPushButton:hover{
                background:#2196F3;
            }

            QSpinBox{
                background:#303134;
                color:white;
                border:1px solid gray;
                border-radius:5px;
            }

            QProgressBar{
                border:1px solid gray;
                border-radius:5px;
                text-align:center;
            }

            QProgressBar::chunk{
                background:#4CAF50;
            }
        """)

        title = QLabel("Automatic Shutdown Timer")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size:22px;font-weight:bold;")

        hourLabel = QLabel("Hours")
        minLabel = QLabel("Minutes")
        secLabel = QLabel("Seconds")

        self.hours = QSpinBox()
        self.hours.setRange(0,23)

        self.minutes = QSpinBox()
        self.minutes.setRange(0,59)

        self.seconds = QSpinBox()
        self.seconds.setRange(0,59)

        timeLayout = QHBoxLayout()

        v1 = QVBoxLayout()
        v1.addWidget(hourLabel)
        v1.addWidget(self.hours)

        v2 = QVBoxLayout()
        v2.addWidget(minLabel)
        v2.addWidget(self.minutes)

        v3 = QVBoxLayout()
        v3.addWidget(secLabel)
        v3.addWidget(self.seconds)

        timeLayout.addLayout(v1)
        timeLayout.addLayout(v2)
        timeLayout.addLayout(v3)

        self.countLabel = QLabel("00:00:00")
        self.countLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.countLabel.setStyleSheet("font-size:30px;")

        self.progress = QProgressBar()

        self.status = QLabel("Status : Idle")
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.startBtn = QPushButton("Start")
        self.cancelBtn = QPushButton("Cancel")
        self.nowBtn = QPushButton("Shutdown Now")

        self.startBtn.clicked.connect(self.start_timer)
        self.cancelBtn.clicked.connect(self.cancel_timer)
        self.nowBtn.clicked.connect(self.shutdown_now)

        btnLayout = QHBoxLayout()
        btnLayout.addWidget(self.startBtn)
        btnLayout.addWidget(self.cancelBtn)

        layout = QVBoxLayout()
        layout.addWidget(title)
        layout.addLayout(timeLayout)
        layout.addWidget(self.countLabel)
        layout.addWidget(self.progress)
        layout.addLayout(btnLayout)
        layout.addWidget(self.nowBtn)
        layout.addWidget(self.status)

        self.setLayout(layout)

    def start_timer(self):

        h = self.hours.value()
        m = self.minutes.value()
        s = self.seconds.value()

        self.total = h*3600 + m*60 + s

        if self.total == 0:
            QMessageBox.warning(self, "Error", "Enter a valid time.")
            return

        self.remaining = self.total

        self.progress.setMaximum(self.total)
        self.progress.setValue(0)

        self.timer.start(1000)

        self.status.setText("Status : Running")

    def update_timer(self):

        if self.remaining <= 0:

            self.timer.stop()

            self.status.setText("Shutting down...")

            subprocess.run(["systemctl", "poweroff"])

            return

        self.remaining -= 1

        h = self.remaining // 3600
        m = (self.remaining % 3600)//60
        s = self.remaining % 60

        self.countLabel.setText(f"{h:02}:{m:02}:{s:02}")

        self.progress.setValue(self.total-self.remaining)

    def cancel_timer(self):

        self.timer.stop()

        self.remaining = 0

        self.progress.setValue(0)

        self.countLabel.setText("00:00:00")

        self.status.setText("Status : Cancelled")

    def shutdown_now(self):

        reply = QMessageBox.question(
            self,
            "Shutdown",
            "Shutdown immediately?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            subprocess.run(["systemctl", "poweroff"])


app = QApplication(sys.argv)

window = ShutdownTimer()
window.show()

sys.exit(app.exec())