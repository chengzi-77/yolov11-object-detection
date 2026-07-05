import sys
import cv2
import json
import numpy as np
from datetime import datetime
from PySide6.QtWidgets import QMainWindow, QApplication, QFileDialog, QLabel, QMessageBox, QSlider
from PySide6.QtGui import QPixmap, QImage
from PySide6.QtCore import Qt, QTimer
from PySide6.QtNetwork import QTcpSocket,QAbstractSocket
from ultralytics import YOLO
from main_window_ui import Ui_MainWindow

def convert2QImage(img):
    height, width, channel = img.shape
    return QImage(img, width, height, channel * width, QImage.Format.Format_BGR888)

class mainwindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super(mainwindow,self).__init__()
        self.setupUi(self)
        self.model=YOLO("yolo11n.pt")
        self.pushButton.clicked.connect(self.get_image_path)
        self.page_init()
        self.cap_init()
        self.model_init()
        self.video_init()
        self.model_conf_setting()
        self.stackedWidget.setCurrentIndex(0)
        self.tcp_socket=QTcpSocket()

    def page_init(self):
        self.comboBox_page.addItem("图像检测")
        self.comboBox_page.addItem("摄像头检测")
        self.comboBox_page.addItem("视频检测")
        self.comboBox_page.currentIndexChanged.connect(self.page_choose)

    def page_choose(self):
        page=self.comboBox_page.currentIndex()
        self.stackedWidget.setCurrentIndex(page)

    def model_init(self):
        self.comboBox_model.addItem("基础模型")
        self.comboBox_model.addItem("自训练模型1")
        self.comboBox_model.addItem("自训练模型2")
        self.comboBox_model.currentIndexChanged.connect(self.model_choose)

    def model_choose(self):
        page=self.comboBox_model.currentIndex()
        if page==0:
            self.model=YOLO("yolo11n.pt")
            print("基础模型")
        elif page==1:
            self.model=YOLO("runs/detect/train/weights/best.pt")
            print("自训练模型1")
        elif page==2:
            self.model=YOLO("runs/detect/train2/weights/best.pt")
            print("自训练模型2")

    def model_conf_setting(self):
        self.model_conf=0.25
        self.label_conf.setText(f'模型置信度阈值：0.25')
        self.horizontalSlider_model.valueChanged.connect(self.conf_value_change)

    def conf_value_change(self):
        value=self.horizontalSlider_model.value()
        self.model_conf=value/100
        self.label_conf.setText(f'模型置信度阈值：{value/100}')

    def get_image_path(self):
        print("图像检测")
        path=QFileDialog.getOpenFileName(filter='*.jpg;*.png')
        if path[0]:
            image_path=path[0]
            result=self.model(source=image_path,verbose=False,conf=self.model_conf)
            self.detection_format_print(result[0])
            orig_arr=result[0].orig_img
            det_arr=result[0].plot()
            self.detection_img_show(orig_arr,self.orig_img_label)
            self.detection_img_show(det_arr,self.det_img_label)
            payload=self.build_detection_payload(result[0],"image")
            self.send_detection_payload(payload)
            # qimage_arr=convert2QImage(orig_arr)
            # qpixmap_arr=QPixmap.fromImage(qimage_arr)
            # orig_img=qpixmap_arr.scaled(self.orig_img_label.size(),Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation)
            # self.orig_img_label.setPixmap(orig_img)
            # det_arr=result[0].plot()
            # qimage_arr=convert2QImage(det_arr)
            # qpixmap_arr=QPixmap.fromImage(qimage_arr)
            # det_img=qpixmap_arr.scaled(self.det_img_label.size(),Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation)
            # self.det_img_label.setPixmap(det_img)
        else:
            print("未选择图像")
            QMessageBox.information(self,"消息","用户未选择图像")

    def detection_img_show(self,arr:np.ndarray,place:QLabel):
        qimage_arr=convert2QImage(arr)
        qpixmap_arr=QPixmap.fromImage(qimage_arr)
        det_img=qpixmap_arr.scaled(place.size(),Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation)
        place.setPixmap(det_img)

    def cap_init(self):
        self.cap=cv2.VideoCapture()
        self.cap_timer=QTimer()
        self.cap_timer.setInterval(1)
        self.pushButton_cap.clicked.connect(self.cap_operation)
        self.cap_timer.timeout.connect(self.cap_image_detect)

    def cap_operation(self):
        if self.cap.isOpened()==False:
            print("摄像头开启")
            ret=self.cap.open(0,cv2.CAP_DSHOW)
            if ret:
                print("开启成功")
                self.pushButton_cap.setText("关闭摄像头")
                self.cap_timer.start()
            else:
                print("开启失败")
                self.cap.release()
                self.cap_timer.stop()
        else:
            print("摄像头关闭")
            self.cap.release()
            self.pushButton_cap.setText("开启摄像头")
            self.cap_timer.stop()
            self.orig_cap_label.clear()
            self.det_cap_label.clear()

    def cap_image_detect(self):
        ret,arr=self.cap.read()
        if ret:
            self.detection_img_show(arr,self.orig_cap_label)
            result=self.model(source=arr,verbose=False,conf=self.model_conf)
            self.detection_format_print(result[0])
            det_arr=result[0].plot()
            self.detection_img_show(det_arr,self.det_cap_label)
            payload=self.build_detection_payload(result[0],"camera")
            self.send_detection_payload(payload)

    def detection_format_print(self,det_result):
        boxes=det_result.boxes
        print("锚框坐标：")
        if boxes is None or len(boxes)==0:
            print("无锚框")
            return
        names=getattr(det_result,"names",None)
        if isinstance(names,list):
            name_map={i:n for i,n in enumerate(names)}
        elif isinstance(names,dict):
            name_map=names
        else:
            name_map={}
        xywh=boxes.xywh.cpu().numpy()
        cls_idx=boxes.cls.cpu().numpy().astype(int) if hasattr(boxes,"cls") else np.array([None]*len(xywh))
        counts={}
        lines=[]
        for i,(x,y,w,h) in enumerate(xywh):
            cname=name_map.get(cls_idx[i],str(cls_idx[i]) if cls_idx[i] is not None else "unknown")
            lines.append(f"{cname}: x={x:.1f} y={y:.1f} w={w:.1f} h={h:.1f}")
            counts[cname]=counts.get(cname,0)+1
        for line in lines:
            print(line)
        for cname,count in counts.items():
            print(f"{cname}的数量为：{count}")

    def video_init(self):
        self.video=None
        self.video_total_frames=0
        self.video_paused=False
        self.video_opened=False
        self.video_timer=QTimer()
        self.video_timer.setInterval(1)
        self.pushButton_video.clicked.connect(self.video_choose)
        if hasattr(self, "pushButton_stop"):
            self.pushButton_stop.clicked.connect(self.video_button_clicked)
            self.pushButton_stop.setText("播放/暂停视频")
        self.video_timer.timeout.connect(self.video_image_detect)
        self.horizontalSlider_video=QSlider(Qt.Orientation.Horizontal)
        self.horizontalSlider_video.setEnabled(False)
        self.horizontalSlider_video.setMinimum(0)
        self.horizontalSlider_video.valueChanged.connect(self.video_slider_changed)
        self.verticalLayout_4.addWidget(self.horizontalSlider_video)

    def video_choose(self):
        path=QFileDialog.getOpenFileName(filter='*.mp4')
        video_path=path[0]
        if video_path:
            self.video=cv2.VideoCapture(video_path)
            self.video_total_frames=int(self.video.get(cv2.CAP_PROP_FRAME_COUNT))
            fps=self.video.get(cv2.CAP_PROP_FPS)
            if fps and fps>0:
                self.video_timer.setInterval(max(1,int(1000/fps)))
            self.horizontalSlider_video.setEnabled(True)
            self.horizontalSlider_video.setMaximum(max(0,self.video_total_frames-1))
            self.horizontalSlider_video.blockSignals(True)
            self.horizontalSlider_video.setValue(0)
            self.horizontalSlider_video.blockSignals(False)
            self.video_paused=False
            self.video_opened=True
            if hasattr(self, "pushButton_stop"):
                self.pushButton_stop.setText("暂停视频")
            self.video_timer.start()
        else:
            print("用户未选择视频")

    def video_image_detect(self):
        ret,arr=self.video.read()
        if ret:
            self.detection_img_show(arr,self.orig_video_label)
            result=self.model(source=arr,verbose=False,conf=self.model_conf)
            det_arr=result[0].plot()
            self.detection_img_show(det_arr,self.det_video_label)
            self.detection_format_print(result[0])
            payload=self.build_detection_payload(result[0],"video")
            self.send_detection_payload(payload)
            pos=int(self.video.get(cv2.CAP_PROP_POS_FRAMES))
            self.horizontalSlider_video.blockSignals(True)
            self.horizontalSlider_video.setValue(min(pos,self.horizontalSlider_video.maximum()))
            self.horizontalSlider_video.blockSignals(False)
        else:
            self.video_timer.stop()
            self.orig_video_label.clear()
            self.det_video_label.clear()
            self.video_paused=True
            if hasattr(self, "pushButton_stop"):
                self.pushButton_stop.setText("播放视频")

    def video_button_clicked(self):
        if not self.video_opened or self.video is None or not self.video.isOpened():
            return
        if self.video_paused:
            self.video_timer.start()
            self.video_paused=False
            if hasattr(self, "pushButton_stop"):
                self.pushButton_stop.setText("暂停视频")
        else:
            self.video_timer.stop()
            self.video_paused=True
            if hasattr(self, "pushButton_stop"):
                self.pushButton_stop.setText("播放视频")

    def video_slider_changed(self,value:int):
        if not self.video_opened or self.video is None or not self.video.isOpened():
            return
        self.video.set(cv2.CAP_PROP_POS_FRAMES,value)
        ret,arr=self.video.read()
        if ret:
            self.detection_img_show(arr,self.orig_video_label)
            result=self.model(source=arr,verbose=False,conf=self.model_conf)
            det_arr=result[0].plot()
            self.detection_img_show(det_arr,self.det_video_label)
            self.detection_format_print(result[0])
            payload=self.build_detection_payload(result[0],"video")
            self.send_detection_payload(payload)

    def build_detection_payload(self,det_result,source):
        boxes=det_result.boxes
        names=getattr(det_result,"names",None)
        if isinstance(names,list):
            name_map={i:n for i,n in enumerate(names)}
        elif isinstance(names,dict):
            name_map=names
        else:
            name_map={}
        xywh=boxes.xywh.cpu().numpy() if boxes is not None else np.empty((0,4))
        cls_idx=boxes.cls.cpu().numpy().astype(int) if (boxes is not None and hasattr(boxes,"cls")) else np.array([],dtype=int)
        counts={}
        boxes_list=[]
        formatted_lines=[]
        formatted_lines.append("锚框坐标：")
        for i,(x,y,w,h) in enumerate(xywh):
            cname=name_map.get(cls_idx[i],str(cls_idx[i]))
            boxes_list.append({"class_name":cname,"x":round(float(x),1),"y":round(float(y),1),"w":round(float(w),1),"h":round(float(h),1)})
            counts[cname]=counts.get(cname,0)+1
            formatted_lines.append(f"{cname}: x={round(float(x),1)} y={round(float(y),1)} w={round(float(w),1)} h={round(float(h),1)}")
        objects_list=[]
        for cname,count in counts.items():
            cid=None
            for k,v in name_map.items():
                if v==cname:
                    cid=k
                    break
            objects_list.append({"class_id":cid,"class_name":cname,"count":int(count)})
            formatted_lines.append(f"{cname}的数量为：{int(count)}")
        payload={
            "timestamp":datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "source":source,
            "object_cls_num":len(objects_list),
            "objects":objects_list,
            "boxes":boxes_list,
            "formatted_text":formatted_lines
        }
        return payload

    def send_detection_payload(self,payload):
        if self.tcp_socket.state()!=QAbstractSocket.SocketState.ConnectedState:
            self.tcp_socket.connectToHost("127.0.0.1",8000)
            self.tcp_socket.waitForConnected(500)
        if self.tcp_socket.state()==QAbstractSocket.SocketState.ConnectedState:
            s=json.dumps(payload,ensure_ascii=False)+"\n"
            self.tcp_socket.write(s.encode("utf-8"))

if __name__ == "__main__":
    app=QApplication(sys.argv)
    ui=mainwindow()
    ui.show()
    app.exec()
