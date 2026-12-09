# from database import *
from flask import *
# import demjson
import numpy as np
from model_manager import Model
import pickle
import math
import cv2
import uuid

import face_recognition
import argparse

from imutils import paths
import os
import requests
import io
import json
# from database import *
from datetime import datetime



# //////////////////////////////////////////////////////////////////////
# camera for image testing
def checkFace(im):
	size = 4

# try:

	# frameDetails = frame3

	# FileName = "static/frameval.jpg"
	# cv2.imwrite(FileName,frameDetails)

	# We load the xml file
	classifier = cv2.CascadeClassifier(cv2.data.haarcascades +'haarcascade_frontalface_alt.xml')

	# webcam = cv2.VideoCapture("D:/Projects/Core/Video Trailblazer/static/sample/123.jpg") #Using default WebCam connected to the PC.
	# (rval, im) = webcam.read()
	flag=0
	# i=0
	# while True:
	# 	if i<=10:
	# 		(rval, im) = webcam.read()
	im=cv2.flip(im,1,0) #Flip to act as a mirror
	# im=frameDetails
	# Resize the image to speed up detection
	mini = cv2.resize(im, (int(im.shape[1]/size), int(im.shape[0]/size)))

	# detect MultiScale / faces 
	faces = classifier.detectMultiScale(mini)
	print(faces)
	# Draw rectangles around each face
	flag=0

	if len(faces) > 0:

		for f in faces:
			(x, y, w, h) = [v * size for v in f] #Scale the shapesize backup
			cv2.rectangle(im, (x,y), (x+w,y+h), (0,255,0), 4)

			#Save just the rectangle faces in SubRecFaces
			
			mssge = "Face Detected...."
			return mssge
	else:
		mssge = "No Face Detected...."
		return mssge
# except Exception:
# 	print(Exception)

# capture()

# a = checkFace()
# print(a)

		# else:
		# 	flag=1
			

			# break
			# val=rec_face_image(FaceFileName)
			
					
					
		# cv2.imshow('Capture(Press Esc to exit)',   im)
		# key = cv2.waitKey(10)
		# print("key : ",key)
		# # # if Esc key is press then break out of the loop 
		# if key == 27: #The Esc key
		# 	break
		# 	# return "failed"

		# if flag==1:
		# 	break
			
	
