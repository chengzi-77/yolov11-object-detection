from ultralytics import YOLO
model = YOLO("yolo11n.pt")
model.train(
    data="D:/ultralytics-8.3.86/mymodel1.yaml",
    epochs=50,
    workers=0
)