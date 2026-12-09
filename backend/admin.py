from flask import *
from database import *
import uuid

from capture import *
from facedetection import *
from model_manager import *


admin=Blueprint('admin',__name__)

@admin.route('/adminhome')
def adminhome():
	return render_template('adminhome.html')

@admin.route('/admin_managepolice',methods=['get','post'])
def admin_managepolice():
	data={}

	q="select * from police"
	res=select(q)
	data['police']=res

	if 'submit' in request.form:
		f=request.form['fname']
		l=request.form['lname']
		ph=request.form['phone']
		e=request.form['email']
		pl=request.form['place']
		u=request.form['username']
		pwd=request.form['password']
		q="insert  into login values(null,'%s','%s','police')" %(u,pwd)
		id=insert(q)
		q="insert into police values(null,'%s','%s','%s','%s','%s','%s')"%(id,f,l,pl,ph,e)
		insert(q)
		return redirect(url_for('admin.admin_managepolice'))



	if 'action' in request.args:
		action=request.args['action']
		pid=request.args['pid']

	else:
		action=None
	print(action)

	if action=="delete":
		q="delete from police where police_id='%s'"%(pid)
		delete(q)
		return redirect(url_for('admin.admin_managepolice'))


	if action=="update":
		q="select * from police where police_id='%s'"%(pid)
		res=select(q)
		data['policeupdate']=res



	if 'update' in request.form:
		f=request.form['fname']
		l=request.form['lname']
		ph=request.form['phone']
		e=request.form['email']
		pl=request.form['place']
		q="update police set fname='%s', lname='%s', phone='%s',email='%s',place='%s' where police_id='%s'"%(f,l,ph,e,pl,pid)
		update(q)



		return redirect(url_for('admin.admin_managepolice'))
	
	return render_template('admin_managepolice.html',data=data)


@admin.route('/admin_viewrequest',methods=['get','post'])
def admin_viewrequest():
	data={}
 
	q="select * from request inner join user using (user_id) order by request_id desc"
	res=select(q)
	data['requestss']=res

	return render_template('admin_viewrequest.html',data=data)


@admin.route('/admin_viewlocation',methods=['get','post'])
def admin_viewlocation():
	data={}

	q="select * from location inner join user using (user_id)"
	res=select(q)
	data['location']=res

	return render_template('admin_viewlocation.html',data=data)


@admin.route('/admin_fileupload',methods=['get','post'])
def admin_fileupload():

	data={}

	q="select * from images"
	res=select(q)
	data['img']=res
	
	if "submit" in request.form:
		img=request.files['images']
		
		path="static/"+str(uuid.uuid4())+img.filename
		img.save(path)
		videodetection(path)
		
		q="INSERT INTO `images` VALUES(null,'%s')"%(path)
		print(q)
		insert(q)
		return redirect(url_for('admin.admin_fileupload'))


	return render_template('admin_fileupload.html',data=data)


		


@admin.route('/admin_view_users',methods=['get','post'])
def admin_view_users():
	data={}

	q="select * from user inner join login using(login_id)"
	res=select(q)
	data['res']=res

	if 'action' in request.args:
		action=request.args['action']
		lid=request.args['lid']
	else:
		action=None
	
	if action == "remove":
		q="update login set usertype='Reject' where login_id='%s'" %(lid)
		update(q)
		return redirect(url_for('admin.admin_view_users'))
	if action == "accept":
		q="update login set usertype='user' where login_id='%s'" %(lid)
		update(q)
		return redirect(url_for('admin.admin_view_users'))

	if action == "addface":
		path=captures(lid)
		q="update user set image='%s' where login_id='%s'"%(path,lid)
		update(q)

		q="insert into faces values(null,(select user_id from user where login_id='%s'),'%s')"%(lid,path)
		insert(q)
		enf("static/trainimages/")
		flash("Image Added")
		return redirect(url_for('admin.admin_view_users'))
	return render_template('admin_view_users.html',data=data)
