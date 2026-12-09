import os
import cv2
import face_recognition
import pickle
from flask import *
from database import *
import uuid
from datetime import datetime
import numpy as np

def enf(path):
    imagePaths = path
    knownEncodings = []
    knownNames = []
    for fname in os.listdir(imagePaths):
        facedir = os.path.join(imagePaths, fname)
        for imagePt in os.listdir(facedir):
            img = os.path.join(facedir, imagePt)
            name = fname
            image = cv2.imread(img)
            rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            boxes = face_recognition.face_locations(rgb, model='hog')
            encodings = face_recognition.face_encodings(rgb, boxes)
            for encoding in encodings:
                knownEncodings.append(encoding)
                knownNames.append(name)
    print("[INFO] serializing encodings...")
    data = {"encodings": knownEncodings, "names": knownNames}
    f = open('faces.pickles', "wb")
    f.write(pickle.dumps(data))
    f.close()

def rec_face_image(imagepath):
    try:
        data = pickle.loads(open('faces.pickles', "rb").read())
    except FileNotFoundError:
        print("[ERROR] faces.pickles not found. Please run face encoding first.")
        return []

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

def val(uid):
    size = 4
    classifier = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_alt.xml')
    webcam = cv2.VideoCapture(1)
    (rval, im) = webcam.read()
    while True:
        (rval, im) = webcam.read()
        im = cv2.flip(im, 1, 0)
        mini = cv2.resize(im, (int(im.shape[1] / size), int(im.shape[0] / size)))
        faces = classifier.detectMultiScale(mini)
        for f in faces:
            (x, y, w, h) = [v * size for v in f]
            cv2.rectangle(im, (x, y), (x + w, y + h), (0, 255, 0), 4)
            sub_face = im[y:y + h, x:x + w]
            FaceFileName = "static/test.jpg"
            cv2.imwrite(FaceFileName, sub_face)
            val_face = rec_face_image(FaceFileName)
            str1 = "".join(val_face)
            val_face_id = str1.replace("'", "")
            q = "select * from facescheck where facescheck_id='%s'" % (val_face_id)
            res = select(q)
            if res:
                newfile = "static/faces/" + str(uuid.uuid4()) + ".jpg"
                cv2.imwrite(newfile, sub_face)
                valnew = res[0]['name'] + " " + res[0]['type']
                cv2.putText(im, valnew, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                path = "static/video/" + str(uuid.uuid4()) + ".png"
                cv2.imwrite(path, sub_face)
                q_insert = "insert into request values(null,'%s','request','%s','%s','%s','%s')" % (uid, path, res[0]['name'], res[0]['type'],res[0]['type'])
                print(q_insert)
                insert(q_insert)
            else:
                newfile = "static/faces/" + str(uuid.uuid4()) + ".jpg"
                cv2.imwrite(newfile, sub_face)
                path = "static/video/" + str(uuid.uuid4()) + ".png"
                cv2.imwrite(path, sub_face)
                q_insert = "insert into request values(null,'%s','request','%s','%s','%s','%s')" % (uid, path, 'Unknown Person','Unknown Person','Unknown Person')
                print(q_insert)
                insert(q_insert)
        cv2.imshow('Capture(Press Esc to exit)', im)
        key = cv2.waitKey(10)
        if key == 27:
            break
    webcam.release()
    cv2.destroyAllWindows()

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
        val_face_id = str1.replace("'", "")
        q = "select * from facescheck where facescheck_id='%s'" % (val_face_id)
        res = select(q)
        if res:
            newfile = "static/faces/" + str(uuid.uuid4()) + ".jpg"
            cv2.imwrite(newfile, sub_face)
            valnew = res[0]['name'] + " " + res[0]['type']
            cv2.putText(im, valnew, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
            path = "static/video/" + str(uuid.uuid4()) + ".png"
            cv2.imwrite(path, sub_face)
            q_insert = "insert into request values(null,'%s','request','%s','%s','%s','%s')" % (uid, path, res[0]['name'], res[0]['type'],res[0]['type'])
            print(q_insert)
            insert(q_insert)
        else:
            newfile = "static/faces/" + str(uuid.uuid4()) + ".jpg"
            cv2.imwrite(newfile, sub_face)
            path = "static/video/" + str(uuid.uuid4()) + ".png"
            cv2.imwrite(path, sub_face)
            q_insert = "insert into request values(null,'%s','request','%s','%s','%s','%s')" % (uid, path, 'Unknown Person','Unknown Person','Unknown Person')
            print(q_insert)
            insert(q_insert)

def videodetectioncombines(cc, uid):
    net = cv2.dnn.readNet("yolov3_training_2000.weights", "yolov3_testing.cfg")
    classes = ["weapon"]
    layer_names = net.getLayerNames()
    output_layers = [layer_names[i[0] - 1] for i in net.getUnconnectedOutLayers()]
    colors = np.random.uniform(0, 255, size=(len(classes), 3))
    cap = cv2.VideoCapture(cc)

    while True:
        ret, img = cap.read()
        if not ret:
            break
        im = img
        height, width, channels = img.shape
        size = 4
        classifier = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_alt.xml')
        im_face = cv2.flip(im.copy(), 1, 0)
        mini_face = cv2.resize(im_face, (int(im_face.shape[1] / size), int(im_face.shape[0] / size)))
        faces = classifier.detectMultiScale(mini_face)

        blob = cv2.dnn.blobFromImage(img, 0.00392, (416, 416), (0, 0, 0), True, crop=False)
        net.setInput(blob)
        outs = net.forward(output_layers)

        class_ids = []
        confidences = []
        boxes = []
        weapon_detected = False

        for out in outs:
            for detection in out:
                scores = detection[5:]
                class_id = np.argmax(scores)
                confidence = scores[class_id]
                if confidence > 0.5 and class_id == 0:  # Assuming 'weapon' is the first class (index 0)
                    weapon_detected = True
                    center_x = int(detection[0] * width)
                    center_y = int(detection[1] * height)
                    w = int(detection[2] * width)
                    h = int(detection[3] * height)
                    x = int(center_x - w / 2)
                    y = int(center_y - h / 2)
                    cv2.rectangle(img, (x, y), (x + w, y + h), (0, 0, 255), 2) # Red for weapon
                    label = str(classes[class_id])
                    color = colors[class_id]
                    cv2.putText(img, label, (x, y + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)
                    path = "static/video/" + str(uuid.uuid4()) + ".png"
                    cv2.imwrite(path, img)
                    q_insert_request = "insert into request values(null,'%s','request','%s','0','Weapon detect','Video')" % (uid, path)
                    insert(q_insert_request)
                    break # Only need to detect weapon once per frame for this purpose
            if weapon_detected:
                break

        for f in faces:
            (fx, fy, fw, fh) = [v * size for v in f]
            cv2.rectangle(img, (fx, fy), (fx + fw, fy + fh), (0, 255, 0), 4)
            sub_face = im_face[fy:fy + fh, fx:fx + fw]
            FaceFileName = "static/test.jpg"
            cv2.imwrite(FaceFileName, sub_face)
            val_face = rec_face_image(FaceFileName)
            str_face = "".join(val_face)
            face_id = str_face.replace("'", "")
            q_face = "select * from facescheck where facescheck_id='%s'" % (face_id)
            res_face = select(q_face)
            if res_face:
                # face_name = res_face[0]['name'] + " " + res_face[0]['type']
                # cv2.putText(img, face_name, (fx, fy - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                # newfile = "static/faces/" + str(uuid.uuid4()) + ".jpg"
                # cv2.imwrite(newfile, sub_face)
                valnew = res_face[0]['name'] + " " + res_face[0]['type']
                cv2.putText(im, valnew, (fx, fy - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                path = "static/video/" + str(uuid.uuid4()) + ".png"
                cv2.imwrite(path, sub_face)
                q_insert = "insert into request values(null,'%s','request','%s','%s','%s','%s')" % (uid, path, res_face[0]['name'], res_face[0]['type'],res_face[0]['type'])
                print(q_insert)
                insert(q_insert)
            else:
                newfile = "static/faces/" + str(uuid.uuid4()) + ".jpg"
                cv2.imwrite(newfile, sub_face)
                path = "static/video/" + str(uuid.uuid4()) + ".png"
                cv2.imwrite(path, sub_face)
                q_insert = "insert into request values(null,'%s','request','%s','%s','%s','%s')" % (uid, path, 'Unknown Person','Unknown Person','Unknown Person')
                print(q_insert)
                insert(q_insert)

        cv2.imshow("Combined Detection", img)
        key = cv2.waitKey(1)
        if key == 27:
            break

    cap.release()
    cv2.destroyAllWindows()

# Example usage:
# enf("path/to/your/face_images") # Run this once to encode faces
# videodetection(0, 1) # Use 0 for default webcam, or provide a video file path