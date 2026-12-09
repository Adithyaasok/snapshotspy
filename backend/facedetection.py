import os
import cv2
import face_recognition
import pickle
from flask import *
from database import *
import uuid
from datetime import datetime

def enf(path):
        imagePaths = path

	# initialize the list of known encodings and known names
        knownEncodings = []
        knownNames = []
        for  fname in os.listdir(imagePaths):
            facedir=os.path.join(imagePaths,fname)
            for  imagePt in os.listdir(facedir):
                img=os.path.join(facedir,imagePt)
		# extract the person name from the image path
                # print("[INFO] processing image {}/{}".format(fname,len(imagePt)))
                # print("imagepath-------",imagePaths)
                # print(magePath.split(os.path.sep))
               
                name = fname
                 
                # load the input image and convert it from RGB (OpenCV ordering)
                # to dlib ordering (RGB)

                image = cv2.imread(img)
                rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

                # detect the (x, y)-coordnates of the bounding boxes
                # corresponding to each face in the input image
                boxes = face_recognition.face_locations(rgb,model='hog')

		# compute the facial embedding for the face
                encodings = face_recognition.face_encodings(rgb, boxes)

                # loop over the encodings
                for encoding in encodings:
                        # add each encoding + name to our set of known names and
                        # encodings
                        knownEncodings.append(encoding)
                        knownNames.append(name)

        # dump the facial encodings + names to disk
        print("[INFO] serializing encodings...")
        data = {"encodings": knownEncodings, "names": knownNames}
        f = open('faces.pickles', "wb")
        f.write(pickle.dumps(data))
        f.close()


# camera for image testing
def val(uid):
	size = 4


	# We load the xml file
	classifier = cv2.CascadeClassifier('haarcascade_frontalface_alt.xml')

	webcam = cv2.VideoCapture(1) #Using default WebCam connected to the PC.
	(rval, im) = webcam.read()
	flag=0
	while True:
		(rval, im) = webcam.read()
		im=cv2.flip(im,1,0) #Flip to act as a mirror

		# Resize the image to speed up detection
		mini = cv2.resize(im, (int(im.shape[1]/size), int(im.shape[0]/size)))

		# detect MultiScale / faces 
		faces = classifier.detectMultiScale(mini)



		# Draw rectangles around each face
		flag=0
		for f in faces:
			(x, y, w, h) = [v * size for v in f] #Scale the shapesize backup
			cv2.rectangle(im, (x,y), (x+w,y+h), (0,255,0), 4)

			#Save just the rectangle faces in SubRecFaces
			sub_face = im[y:y+h, x:x+w]

			FaceFileName = "static/test.jpg" #Saving the current image from the webcam for testing.
			

			cv2.imwrite(FaceFileName, sub_face)
	
			# break
			val=rec_face_image(FaceFileName)
			print(val)
			# print("user",vals)
			str1=""
			for ele in val:  
				str1 = ele
			print(str1)
			val=str1.replace("'","")
			print("val : ",val)
			q="select * from facescheck where facescheck_id='%s'" %(val)
			res=select(q)
			if res:
				newfile="static/faces/"+str(uuid.uuid4())+".jpg"
				cv2.imwrite(newfile, sub_face)
				valnew=res[0]['name']+" "+res[0]['type']
				print(valnew)
				cv2.putText(im, valnew, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2) # add this line to put text on the image
				path = "static/video/" + str(uuid.uuid4()) + ".png"
				cv2.imwrite(path, sub_face)
				q = "insert into request values(null,'%s','request','%s','%s','pending','%s')" % (uid, path,res[0]['name'],res[0]['type'])
				insert(q)
				# flash("Face Detected !")
				# now = datetime.now()
				# current_time = now.strftime("%H:%M:%S")
				

					
		cv2.imshow('Capture(Press Esc to exit)',   im)
		key = cv2.waitKey(10)
		print("key : ",key)
		# # if Esc key is press then break out of the loop 
		if key == 27: #The Esc key
			break
			return "failed"

		if flag==1:
			break


def chekForRegisteredFace(im,uid):
	size = 4

	# im = cv2.imread("C:\\Users\\hp\\OneDrive\\Desktop\\Latest\\virus\\static\\ss.jpg")
	# cv2.imwrite("C:\\Users\\hp\\OneDrive\\Desktop\\Latest\\virus\\static\\ssssss.jpg",im)
	# We load the xml file
	classifier = cv2.CascadeClassifier(cv2.data.haarcascades +'haarcascade_frontalface_alt.xml')

	im=cv2.flip(im,1,0) #Flip to act as a mirror

	# Resize the image to speed up detection
	mini = cv2.resize(im, (int(im.shape[1]/size), int(im.shape[0]/size)))

	# detect MultiScale / faces 
	faces = classifier.detectMultiScale(mini)

	# if faces:

	# Draw rectangles around each face
	flag=0
	for f in faces:
		(x, y, w, h) = [v * size for v in f] #Scale the shapesize backup
		cv2.rectangle(im, (x,y), (x+w,y+h), (0,255,0), 4)

		#Save just the rectangle faces in SubRecFaces
		sub_face = im[y:y+h, x:x+w]

		FaceFileName = "static\\test.jpg" #Saving the current image from the webcam for testing.
		

		cv2.imwrite(FaceFileName, sub_face)

		# break
		val=rec_face_image(FaceFileName)
		print(val)
		# print("user",vals)
		str1=""
		for ele in val:  
			str1 = ele
		print(str1)
		val=str1.replace("'","")
		print("val : ",val)
		q="select * from login  where login_id='%s'" %(val)
		print(q)
		res=select(q)
		if res:
			# q="insert into emergency values(null,'1','Not Registerd person detected!','0','0','pending')"
			# insert(q)
			return "ok"
		else:
			print("Failed")
			valnewerr="No face detected, Try register again..."
			q="insert into emergency values(null,'%s','Not Registerd person detected!','0','0','pending')"%(uid)
			insert(q)
			return valnewerr
			flag=1




def rec_face_image(imagepath):
    print(imagepath)

    data = pickle.loads(open('C:/Users/Akash/Downloads/violence final backup/virus/faces.pickles', "rb").read())

    # load the input image and convert it from BGR to RGB
    image = cv2.imread(imagepath)
    #print(image)
    h,w,ch=image.shape
    print(ch)
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    # detect the (x, y)-coordinates of the bounding boxes corresponding
    # to each face in the input image, then compute the facial embeddings
    # for each face
    print("[INFO] recognizing faces...")
    boxes = face_recognition.face_locations(rgb,
        model='hog')
    encodings = face_recognition.face_encodings(rgb, boxes)

    # initialize the list of names for each face detected
    names = []

    # loop over the facial embeddings
    for encoding in encodings:
        # attempt to match each face in the input image to our known
        # encodings
        matches = face_recognition.compare_faces(data["encodings"],
            encoding,tolerance=0.4)
        name = "Unknown"

        # check to see if we have found a match
        if True in matches:
            # find the indexes of all matched faces then initialize a
            # dictionary to count the total number of times each face
            # was matched
            matchedIdxs = [i for (i, b) in enumerate(matches) if b]
            counts = {}

            # loop over the matched indexes and maintain a count for
            # each recognized face face
            for i in matchedIdxs:

                name = data["names"][i]
                counts[name] = counts.get(name, 0) + 1
            print(counts, " rount ")
            # determine the recognized face with the largest number of
            # votes (note: in the event of an unlikely tie Python will
            # select first entry in the dictionary)
            if len(counts) >= 1:
                name = max(counts, key=counts.get)
            # else:
            #     name = "-1"
        # update the list of names
        # if name not in names:
        if name != "Unknown":
            names.append(name)
    return names

# val(0)