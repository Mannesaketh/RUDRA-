import sys
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QGuiApplication
from PyQt6.QtWidgets import QApplication
from qt_material import apply_stylesheet
from control import LoginWindow

# Fix for QWebEngine maps
QGuiApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    apply_stylesheet(app, theme='light_blue.xml')
    window = LoginWindow()
    window.show()
    sys.exit(app.exec())
