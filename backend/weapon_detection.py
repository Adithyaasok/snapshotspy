# detection.pyimport cv2
import numpy as np
import uuid
from database import *
from checkface import *
# from facedetection import *
import os
import cv2
import face_recognition
import pickle
from flask import *
from datetime import datetime

def videodetection(cc,uid):
    # Load Yolo
    # Download weight file(yolov3_training_2000.weights) from this link :- https://drive.google.com/file/d/10uJEsUpQI3EmD98iwrwzbD4e19Ps-LHZ/view?usp=sharing
    net = cv2.dnn.readNet("yolov3_training_2000.weights", "yolov3_testing.cfg")
    classes = ["weapon"]
    # classes = ["Sign Board"]
    # with open("coco.names", "r") as f:
    #     classes = [line.strip() for line in f.readlines()]

    layer_names = net.getLayerNames()
    output_layers = [layer_names[i[0] - 1] for i in net.getUnconnectedOutLayers()]
    colors = np.random.uniform(0, 255, size=(len(classes), 3))

    # Loading image
    # img = cv2.imread("room_ser.jpg")
    # img = cv2.resize(img, None, fx=0.4, fy=0.4)

    # Enter file name for example "ak47.mp4" or press "Enter" to start webcam



    # for video capture
    cap = cv2.VideoCapture(cc)

    # val = cv2.VideoCapture()
    while True:
        _, img = cap.read()
        im=img
        height, width, channels = img.shape
        # width = 512

        # checking face is present
        size = 4
        # We load the xml file
        classifier = cv2.CascadeClassifier('haarcascade_frontalface_alt.xml')

        
        # (rval, im) = webcam.read()
        im=cv2.flip(im,1,0) #Flip to act as a mirror

        # Resize the image to speed up detection
        mini = cv2.resize(im, (int(im.shape[1]/size), int(im.shape[0]/size)))

        # detect MultiScale / faces 
        faces = classifier.detectMultiScale(mini)



        # height = 512



        # Detecting objects
        blob = cv2.dnn.blobFromImage(img, 0.00392, (416, 416), (0, 0, 0), True, crop=False)

        net.setInput(blob)
        outs = net.forward(output_layers)

        # Showing information on the screen
        class_ids = []
        confidences = []
        boxes = []
        for out in outs:
            for detection in out:
                scores = detection[5:]
                class_id = np.argmax(scores)
                confidence = scores[class_id]
                if confidence > 0.5:
                    # Object detected
                    center_x = int(detection[0] * width)
                    center_y = int(detection[1] * height)
                    w = int(detection[2] * width)
                    h = int(detection[3] * height)

                    # Rectangle coordinates
                    x = int(center_x - w / 2)
                    y = int(center_y - h / 2)

                    # Draw rectangle around the detected object
                    cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
                    # if face != "No face detectedssssssssss":
                    #     print(face)
                    #     cv2.putText(img, face, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

                    boxes.append([x, y, w, h])
                    confidences.append(float(confidence))
                    class_ids.append(class_id)

        indexes = cv2.dnn.NMSBoxes(boxes, confidences, 0.5, 0.4)
        print(indexes)
        if indexes == 0: print("weapon detected")

        font = cv2.FONT_HERSHEY_PLAIN
        for i in range(len(boxes)):
            if i in indexes:
                x, y, w, h = boxes[i]
                label = str(classes[class_ids[i]])
                color = colors[class_ids[i]]
                cv2.rectangle(img, (x, y), (x + w, y + h), color, 2)
                cv2.putText(img, label, (x, y + 30), font, 3, color, 3)
                path="static/video/"+str(uuid.uuid4())+".png"
                cv2.imwrite(path,img)
                print(".........................",path)
                # q="insert into emergency values(null,'%s','Weaponn/Violenecedetect','0','0','pending')"%(uid)
                # insert(q)



                q="insert into request values(null,'%s','request','%s','0','pending','Video')"%(uid,path)
                insert(q)



        # frame = cv2.resize(img, (width, height), interpolation=cv2.INTER_AREA)
        cv2.imshow("Image", img)
        key = cv2.waitKey(1)
        if key == 27:
            break
    cap.release()
    cv2.destroyAllWindows()
# videodetection('C:\\Users\\renuk\\OneDrive\\Desktop\\RISS\\blockchain\\violence final backup\\Latest\\Latest\\virus\\static\\video\\war_-_61412 (360p).mp4')



def chekForRegisteredFace(im, uid):
    size = 4
    classifier = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_alt.xml')
    im = cv2.flip(im, 1, 0)
    mini = cv2.resize(im, (int(im.shape[1] / size), int(im.shape[0] / size)))
    faces = classifier.detectMultiScale(mini)
    for f in faces:
        (x, y, w, h) = [v * size for v in f]
        cv2.rectangle(im, (x, y), (x + w, y + h), (0, 255, 0), 4)
        sub_face = im[y:y + h, x:x + w]
        FaceFileName = "static\\test.jpg"
        cv2.imwrite(FaceFileName, sub_face)
        val = rec_face_image(FaceFileName)
        str1 = "".join(val)
        val = str1.replace("'", "")
        
        q = "select * from login where login_id='%s'" % (val)
        res = select(q)
        if res:
            return "ok"
        else:
            q = "insert into emergency values(null,'%s','Not Registered person detected!','0','0','pending')" % (uid)
            insert(q)
            return "No face detected, Try register again..."

def rec_face_image(imagepath):
    data = pickle.loads(open('C:/Users/Akash/Downloads/violence final backup/virus/faces.pickles', "rb").read())
    image = cv2.imread(imagepath)
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    boxes = face_recognition.face_locations(rgb, model='hog')
    encodings = face_recognition.face_encodings(rgb, boxes)
    names = []
    for encoding in encodings:
        matches = face_recognition.compare_faces(data["encodings"], encoding, tolerance=0.4)
        name = "Unknown"
        if True in matches:
            matchedIdxs = [i for (i, b) in enumerate(matches) if b]
            counts = {}
            for i in matchedIdxs:
                name = data["names"][i]
                counts[name] = counts.get(name, 0) + 1
            if len(counts) >= 1:
                name = max(counts, key=counts.get)
        if name != "Unknown":
            names.append(name)
    return names


# videodetection(1,1)