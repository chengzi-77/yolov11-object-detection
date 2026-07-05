from ultralytics import YOLO
model = YOLO("D:/ultralytics-8.3.86/runs/detect/train2/weights/best.pt") 
model(source="datasets/images/train/30.jpg", save=True)
#model(source=0, show=True)