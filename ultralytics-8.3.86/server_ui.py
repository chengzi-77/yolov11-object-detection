# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'server.ui'
##
## Created by: Qt User Interface Compiler version 6.10.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QLabel, QLineEdit, QMainWindow,
    QMenuBar, QPushButton, QSizePolicy, QStatusBar,
    QTextEdit, QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(800, 600)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.textEdit = QTextEdit(self.centralwidget)
        self.textEdit.setObjectName(u"textEdit")
        self.textEdit.setGeometry(QRect(130, 40, 651, 461))
        self.pushButton_listen = QPushButton(self.centralwidget)
        self.pushButton_listen.setObjectName(u"pushButton_listen")
        self.pushButton_listen.setGeometry(QRect(20, 140, 83, 26))
        self.pushButton_listen.setStyleSheet(u"background-color: rgb(223, 223, 223);")
        self.pushButton_clear = QPushButton(self.centralwidget)
        self.pushButton_clear.setObjectName(u"pushButton_clear")
        self.pushButton_clear.setGeometry(QRect(20, 190, 83, 26))
        self.pushButton_clear.setStyleSheet(u"background-color: rgb(223, 223, 223);")
        self.label_status = QLabel(self.centralwidget)
        self.label_status.setObjectName(u"label_status")
        self.label_status.setGeometry(QRect(140, 510, 291, 21))
        self.label_status.setStyleSheet(u"background-color: rgb(225, 225, 225);")
        self.label_client_count = QLabel(self.centralwidget)
        self.label_client_count.setObjectName(u"label_client_count")
        self.label_client_count.setGeometry(QRect(560, 510, 201, 21))
        self.label_client_count.setStyleSheet(u"background-color: rgb(225, 225, 225);")
        self.lineEdit_port = QLineEdit(self.centralwidget)
        self.lineEdit_port.setObjectName(u"lineEdit_port")
        self.lineEdit_port.setGeometry(QRect(10, 90, 113, 20))
        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 800, 33))
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"MainWindow", None))
        self.pushButton_listen.setText(QCoreApplication.translate("MainWindow", u"\u76d1\u542c\u5ba2\u6237\u7aef", None))
        self.pushButton_clear.setText(QCoreApplication.translate("MainWindow", u"\u6e05\u7a7a\u63a5\u6536\u7aef", None))
        self.label_status.setText("")
        self.label_client_count.setText("")
        self.lineEdit_port.setText(QCoreApplication.translate("MainWindow", u"\u7aef\u53e3\u53f7\uff1a8000", None))
    # retranslateUi

