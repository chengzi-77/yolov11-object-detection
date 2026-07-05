import sys
import json
from datetime import datetime
from server_ui import Ui_MainWindow
from PySide6.QtWidgets import QMainWindow, QApplication
from PySide6.QtNetwork import QTcpServer, QHostAddress
from PySide6.QtGui import QTextCursor

class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super(MainWindow,self).__init__()
        self.setupUi(self)
        self.setWindowTitle("server")
        self.server = QTcpServer()
        self.sockets=[]
        self.total_detections=0
        self.total_objects=0
        self.pushButton_listen.clicked.connect(self.listen_or_stop)
        self.pushButton_clear.clicked.connect(self.clear_text)
        self.label_status.setText("服务器状态：未监听")
        self.label_client_count.setText("0")

    def append_log(self,text,kind="info"):
        color_map={"connect":"#2ecc71","disconnect":"#e67e22","json":"#3498db","error":"#e74c3c","stat":"#8e44ad","info":"#333333"}
        color=color_map.get(kind,"#333333")
        self.textEdit.append(f"<span style='color:{color};'>{text}</span>")
        self.textEdit.moveCursor(QTextCursor.End)

    def listen_or_stop(self):
        if not self.server.isListening():
            port_text=self.lineEdit_port.text().strip() if hasattr(self,"lineEdit_port") else ""
            try:
                digits="".join(ch for ch in port_text if ch.isdigit())
                port=int(digits) if digits else 8000
            except ValueError:
                port=8000
            ok=self.server.listen(QHostAddress.Any,port)
            if ok:
                self.append_log(f"开始监听：{port}",kind="info")
                self.label_status.setText(f"服务器状态：正在监听（端口：{port}，客户端：{len(self.sockets)}）")
                self.server.newConnection.connect(self.on_new_connection)
                self.pushButton_listen.setText("停止监听")
            else:
                self.append_log("监听失败",kind="error")
                self.label_status.setText("服务器状态：监听失败")
        else:
            self.server.close()
            self.append_log("停止监听",kind="info")
            self.label_status.setText("服务器状态：未监听")
            self.pushButton_listen.setText("开始监听")
            self.label_client_count.setText("0")
            self.sockets.clear()

    def on_new_connection(self):
        sock=self.server.nextPendingConnection()
        self.sockets.append(sock)
        addr=sock.peerAddress().toString()
        port=sock.peerPort()
        ts=datetime.now().strftime("%H:%M:%S")
        self.append_log(f"[{ts}] 客户端连接：{addr}:{port}",kind="connect")
        self.label_client_count.setText(str(len(self.sockets)))
        self.label_status.setText(f"服务器状态：正在监听（端口：{self.server.serverPort()}，客户端：{len(self.sockets)}）")
        sock.readyRead.connect(lambda s=sock: self.on_ready_read(s))
        sock.disconnected.connect(lambda s=sock: self.on_client_disconnected(s))

    def on_client_disconnected(self,sock):
        try:
            if sock in self.sockets:
                self.sockets.remove(sock)
        except Exception:
            pass
        addr=sock.peerAddress().toString()
        port=sock.peerPort()
        ts=datetime.now().strftime("%H:%M:%S")
        self.append_log(f"[{ts}] 客户端断开：{addr}:{port}",kind="disconnect")
        self.label_client_count.setText(str(len(self.sockets)))
        self.label_status.setText(f"服务器状态：正在监听（端口：{self.server.serverPort()}，客户端：{len(self.sockets)}）")

    def on_ready_read(self,sock):
        try:
            while sock.canReadLine():
                data = sock.readLine().data().decode('utf-8').strip()
                if not data:
                    continue
                self.append_log(json.dumps(json.loads(data),ensure_ascii=False,indent=2),kind="json")
                detection_data = json.loads(data)
                objs=detection_data.get("objects",[])
                obj_cls_num=detection_data.get("object_cls_num",len(objs))
                obj_total=sum(int(o.get("count",0)) for o in objs)
                self.total_detections+=1
                self.total_objects+=obj_total
                self.append_log(f"检测到 {obj_cls_num} 种物体，总数：{obj_total}",kind="stat")
                for o in objs:
                    self.append_log(f"- {o.get('class_name','')}(ID:{o.get('class_id','')}): {int(o.get('count',0))} 个",kind="stat")
                self.append_log(f"累计检测次数：{self.total_detections}，累计物体：{self.total_objects}",kind="stat")
                fmt = detection_data.get("formatted_text")
                if isinstance(fmt,list):
                    for line in fmt:
                        self.append_log(line,kind="stat")
        except json.JSONDecodeError as e:
            self.append_log(f"JSON解析错误：{e}",kind="error")
        except Exception as e:
            self.append_log(f"错误：{e}",kind="error")

    def clear_text(self):
        self.textEdit.clear()
        self.total_detections=0
        self.total_objects=0

if __name__ == "__main__":
    app=QApplication(sys.argv)
    win=MainWindow()
    win.show()
    sys.exit(app.exec())
