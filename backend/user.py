from flask import *
from database import *
import uuid

from capture import *
from facedetection import *
from model_manager import *
from facedetect import *
from detection import *




user=Blueprint('user',__name__)

@user.route('/user_home')
def user_home():
	return render_template('user_home.html')


@user.route('/user_view_users',methods=['get','post'])
def user_view_users():
	data={}

	# q="select * from user"
	# res=select(q)
	# data['res']=res

	# if 'action' in request.args:
	# 	action=request.args['action']
	# 	lid=request.args['lid']
	# else:
	# 	action=None
	
	# if action == "addface":
	data['out']="addface"
		# # path=captures(lid)
		# q="update user set image='%s' where login_id='%s'"%(path,lid)
		# update(q)

		# q="insert into faces values(null,(select user_id from user where login_id='%s'),'%s')"%(lid,path)
		# insert(q)
		# enf("static/trainimages/")
		# flash("Image Added")
		# return redirect(url_for('user.user_view_users'))


	if "submit" in request.form:
		username=request.form['name']
		q="insert into facescheck values (null,'%s','%s','knownperson')"%(session['uid'],username)
		ids=insert(q)
		pid=str(ids)
		isFile = os.path.isdir("static/trainimages/"+pid)  
		print(isFile)
		
		if(isFile==False):
			os.mkdir('static\\trainimages\\'+pid)
			image1=request.files['img1']
			path="static/trainimages/"+pid+"/"+str(uuid.uuid4())+image1.filename
			image1.save(path)

			image2=request.files['img2']
			path="static/trainimages/"+pid+"/"+str(uuid.uuid4())+image2.filename
			image2.save(path)

			image3=request.files['img3']
			path="static/trainimages/"+pid+"/"+str(uuid.uuid4())+image3.filename
			image3.save(path)
			enf("static/trainimages/")
			flash('Added successfully...')

			return '''<script>alert("REGISTERD");window.location='user_view_users'</script>'''



	return render_template('user_view_users.html',data=data)


@user.route('/admin_fileupload',methods=['get','post'])
def admin_fileupload():

	data={}

	q="select * from images"
	res=select(q)
	data['img']=res
	
	if "submit" in request.form:
		img=request.files['images']
		
		path="static/"+str(uuid.uuid4())+img.filename
		img.save(path)
		videodetectioncombines(path,session['uid'])
		
		q="INSERT INTO `images` VALUES(null,'%s')"%(path)
		print(q)
		insert(q)
		return redirect(url_for('user.admin_fileupload'))


	return render_template('admin_fileupload.html',data=data)


@user.route('/livecamera',methods=['get','post'])
def livecamera():
	# result = videodetection(0,session['uid'])
	result=videodetectioncombines(0, session['uid'])

	print(result,"&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&&")

	return render_template('user_home.html')