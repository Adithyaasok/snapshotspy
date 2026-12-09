import cv2
from tkinter import Tk, Label, Entry, Button
# import MySQLdb
import numpy as np
from database import *
from checkface import *
from facedetection import *
import time
IMG_DIR = 'static/sample'

import os
# from src import database
sdThresh = 35
font = cv2.FONT_HERSHEY_SIMPLEX


# Load Yolo
# Download weight file(yolov3_training_2000.weights) from this link :- https://drive.google.com/file/d/10uJEsUpQI3EmD98iwrwzbD4e19Ps-LHZ/view?usp=sharing
net = cv2.dnn.readNet("yolov3_training_2000.weights", "yolov3_testing.cfg")
from sampleeeeee import generate_video
classes = ["weapon"]
# classes = ["Sign Board"]
# with open("coco.names", "r") as f:
#     classes = [line.strip() for line in f.readlines()]

layer_names = net.getLayerNames()
output_layers = [layer_names[i[0] - 1] for i in net.getUnconnectedOutLayers()]
colors = np.random.uniform(0, 255, size=(len(classes), 3))


#TODO: Face Detection 1
def distMap(frame1, frame2):
    """outputs pythagorean distance between two frames"""
    frame1_32 = np.float32(frame1)
    frame2_32 = np.float32(frame2)
    diff32 = frame1_32 - frame2_32
    norm32 = np.sqrt(diff32[:,:,0]**2 + diff32[:,:,1]**2 + diff32[:,:,2]**2)/np.sqrt(255**2 + 255**2 + 255**2)
    dist = np.uint8(norm32*255)
    return dist
def func(mid):
    cv2.namedWindow('frame')
    cv2.namedWindow('dist')
    #capture video stream from camera source. 0 refers to first camera, 1 referes to 2nd and so on.
    cap = cv2.VideoCapture(0)
    # cap1 = cv2.VideoCapture(1)
    _, frame1 = cap.read()
    _, frame1 = cap.read()
    _, frame1 = cap.read()
    _, frame1 = cap.read()
    _, frame1 = cap.read()
    # _, frame2 = cap.read()
    facecount = 0
    flag=0
    imgcount=0
    imgname=1
    while True:
        _, frame3 = cap.read()
        img=frame3
        height, width, channels = frame3.shape
        # _,frame1=cap1.read()
        rows, cols, _ = np.shape(frame3)
        cv2.imshow('dist', frame3)
        dist = distMap(frame1, frame3)
        # print(dist,"===============")

        # apply Gaussian smoothing
        mod = cv2.GaussianBlur(dist, (9,9), 0)
        # apply thresholding
        _, thresh = cv2.threshold(mod, 100, 255, 0)
        # calculate st dev test
        _, stDev = cv2.meanStdDev(mod)
        cv2.imshow('dist', mod)
        print(round(stDev[0][0],0),"!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
        # cv2.putText(frame1, "Standard Deviation - {}".format(round(stDev[0][0],0)), (70, 70), font, 1, (255, 0, 255), 1, cv2.LINE_AA)
        a = stDev
        # #print(a[0][0])
        # #print(type(a[0][0]))


        if stDev > sdThresh:
            print(round(stDev[0][0],0))
            ddd=stDev[0]
            #print("diff..",str(ddd[0]));
            uid= 3
            #print(dist)
            flag=1
            imgcount=0
            # cv2.imwrite("F:\driver final\driver final\driver\src\static\sample", frame1)
        print(flag)
        if flag==1:
            cv2.imwrite("C:\\Users\\hp\\OneDrive\\Desktop\\Latest\\virus\\static\\sample\\"+str(imgname)+".jpg", frame3)
            imgcount+=1
            imgname+=1
            print(imgcount,"++++++++++++++++++++++++++++")
            if imgcount==30:
                imgname=0
                imgcount=0
                flag=0
                generate_video(mid)
                print("okkkkkkkkkkkkkkkkkkkkkk")

        flag=0
            # qry="insert into attension values(null,%s,curdate(),curtime(),%s,'pending')"
            # values=(uid,str(ddd[0]))
            # database.iud(qry, values)
            #TODO: Face Detection 2

        # checking face is present

        face = checkFace(frame3)
        print(face)
        if face == "Face Detected....":
            cv2.imwrite("C:\\Users\\hp\\OneDrive\\Desktop\\Latest\\virus\\static\\ss.jpg",frame3)
            s=chekForRegisteredFace()
            print(s)

        # Detecting objects
        blob = cv2.dnn.blobFromImage(frame3, 0.00392, (416, 416), (0, 0, 0), True, crop=False)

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
                cv2.rectangle(frame3, (x, y), (x + w, y + h), color, 2)
                cv2.putText(frame3, label, (x, y + 30), font, 3, color, 3)
                path="static/video/"+str(uuid.uuid4())+".png"
                cv2.imwrite(path,frame3)
                print(".........................",path)
                q="insert into emergency values(null,'1','Weaponn/Violenecedetect','0','0','pending')"
                insert(q)



            q="insert into request values(null,'1','request','%s','0','pending','Video')"%(path)
            insert(q)




        cv2.imshow('dist', frame3)
        cv2.imshow('frame', frame1)
        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()




func(1)