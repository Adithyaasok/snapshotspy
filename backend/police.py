from flask import *
from database import *
import uuid

from capture import *
from facedetection import *
from model_manager import *
from detection import *




police=Blueprint('police',__name__)

@police.route('/policehome')
def policehome():
	return render_template('policehome.html')


@police.route('/police_add_criminals',methods=['get','post'])
def police_add_criminals():
	data={}

	data['out']="addface"
	
	if "submit" in request.form:
		username=request.form['name']
		q="insert into facescheck values (null,'%s','%s','criminals')"%(session['pid'],username)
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

			return '''<script>alert("REGISTERD");window.location='police_add_criminals'</script>'''



	return render_template('police_add_criminals.html',data=data)

