from flask import * 
from database import* 
import uuid

api=Blueprint('api',__name__)

@api.route('/logins')
def logins():
	data={}
	u=request.args['username']
	p=request.args['password']
	q1="select * from login where username='%s' and `password`='%s'"%(u,p)
	print(q1)
	res=select(q1)
	if res:
		data['data']=res
		data['status']='success'
	else:
		data['status']='failed'
	return str(data)

@api.route('/userregister')
def userregister():
	data={}
	f=request.args['fname']
	l=request.args['lname']
	
	pl=request.args['place']
	
	ph=request.args['phone']
	e=request.args['email']
	
	u=request.args['username']
	p=request.args['password']
	q="select * from login where username='%s' and password='%s'"%(u,p)
	res=select(q)
	if res:
		data['status']='already'
	else:
		q="insert into login values(NULL,'%s','%s','pending')"%(u,p)
		lid=insert(q)
		r="insert into user values(NULL,'%s','%s','%s','%s','%s','%s')"%(lid,f,l,pl,ph,e)
		insert(r)
		print(r)
		data['status']="success"
	return str(data)



@api.route('/Viewrequest')
def Viewrequest():
	data={}
	
	
	q="select * from request inner join user using (user_id) inner join location using (user_id)  where status='Forward To Police' order by request_id desc "
	res=select(q)
	if res:
		data['data']=res
		data['status']='success'
	else:
		data['status']='failed'
	data['method']="Viewrequest"
	return str(data)


@api.route('/UserViewrequest')
def UserViewrequest():
	data={}
	
	
	q="select * from request inner join user using (user_id) inner join location using (user_id) order by request_id desc"
	res=select(q)
	if res:
		data['data']=res
		data['status']='success'
	data['method']="UserViewrequest"
	return str(data)

@api.route('/UserViewrequestupdate')
def UserViewrequestupdate():
	data={}
	rid=request.args['rid']
	q="update request set status='Forward To Police' where request_id='%s'"%(rid)
	update(q)
	data['status']='success'
	data['method']="UserViewrequestupdate"
	return str(data)


@api.route('/public_view_videos')
def public_view_videos():
	data={}

	rid=request.args['rid']
	
	
	q="select * from request  where request_id='%s'"%(rid)
	res=select(q)
	if res:
		data['data']=res
		data['status']='success'
	data['method']="public_view_videos"
	return str(data)


@api.route('/Viewemergency')
def Viewemergency():
	data={}


	
	q="select * from emergency  inner join user using (user_id) order by emergency_id desc"
	res=select(q)
	if res:
		data['data']=res
		data['status']='success'
	data['method']="Viewemergency"
	return str(data)

@api.route('/updatepasslocation')
def updatepasslocation():
	data={}
	logid=request.args['logid']
	lati=request.args['latti']
	longi=request.args['longi']
	q="select * from location where user_id=(SELECT `user_id` FROM `user` WHERE `login_id`='%s')" %(logid)
	res1=select(q)
	if res1:
		q="update location set latitude='%s' , longitude='%s' where user_id=(SELECT `user_id` FROM `user` WHERE `login_id`='%s')" %(lati,longi,logid) 
		update(q)
		print(q)
	else:

		q="insert into location values(null,(SELECT `user_id` FROM `user` WHERE `login_id`='%s'),'%s','%s')" %(logid,lati,longi)
		print(q)
		insert(q)

	q="select * from emergency  inner join user using (user_id) inner join location using (user_id) where status='pending' and user_id=(SELECT `user_id` FROM `user` WHERE `login_id`='%s')" %(logid)
	res=select(q)
	q="update emergency set status='sendsms' where user_id=(SELECT `user_id` FROM `user` WHERE `login_id`='%s') and status='pending'" %(logid)
	
	update(q)
	if res:
		data['fault']=res[0]['emergency']
		data['name']=res[0]['fname']
		data['lati']=res[0]['latitude']
		data['longi']=res[0]['longitude']
		data['status']='success'
	else:
		data['status']='failed'
	data['method']="updatepasslocation"
	return str(data)


@api.route('/user_upload_file',methods=['get','post'])
def user_upload_file():
	data={}
	title=request.form['reason']
	img=request.files['video']

	path="static/video"+str(uuid.uuid4())+img.filename
	img.save(path)
	logid=request.form['lid']
	
	q="INSERT INTO `request` VALUES(null,(SELECT `user_id` FROM `user` WHERE `login_id`='%s'),'%s','%s','0','pending','Video')"%(logid,title,path)
	print(q)
	id=insert(q)
	data['status'] ='success'

	data['method'] ='user_upload_file'
	return  str(data)





@api.route('/viewemergencyss')
def viewemergencyss():
	data={}


	
	q="select * from emergency  inner join user using (user_id) where status='call' order by emergency_id desc"
	res=select(q)
	if res:
		data['data']=res
		data['status']='success'
	else:
		data['status']='failed'
	data['method']="viewemergencyss"
	return str(data)


@api.route('/Addemergency',methods=['get','post'])
def Addemergency():
	data={}

	em=request.args['emergency']
	latitude=request.args['latitude']
	longitude=request.args['longitude']
	log_id=request.args['log_id']


	q="insert into emergency values(null,(select user_id from user where login_id='%s'),'%s','%s','%s','call')"%(log_id,em,latitude,longitude)
	insert(q)
	data['status']='success'
	data['method']="Addemergency"
	return str(data)



@api.route('/upload_audio',methods=['get','post'])
def upload_audio():
	data={}
	title=request.form['title']
	img=request.files['audio']

	path="static/video"+str(uuid.uuid4())+img.filename
	img.save(path)
	logid=request.form['logid']
	
	q="INSERT INTO `request` VALUES(null,(SELECT `user_id` FROM `user` WHERE `login_id`='%s'),'%s','%s','0','pending','Audio')"%(logid,title,path)
	print(q)
	id=insert(q)
	data['status'] ='success'

	data['method'] ='upload_audio'
	return  str(data)


@api.route('/view_complaint')
def view_complaint():
	data={}
	login_id=request.args['login_id']
	q="select * from complaint  where user_id=(select user_id from user where login_id='%s') order by complaint_id desc"%(login_id)
	res=select(q)
	
	data['data']=res
	data['status']="success"
	data['method']='view_complaint'
	return str(data)

@api.route('/send_complaint')
def send_complaint():
	data={}
	login_id=request.args['login_id']
	complaint=request.args['complaint']
	q="insert into complaint values(null,(select user_id from user where login_id='%s'),'%s','pending',curdate())"%(login_id,complaint)
	insert(q)
	data['status']="success"
	data['method']="send_complaint"
	return str(data)


@api.route('/policeview_complaint')
def policeview_complaint():
	data={}

	q="select * from complaint  inner join user using (user_id) order by complaint_id desc"
	res=select(q)
	
	data['data']=res
	data['status']="success"
	data['method']='policeview_complaint'
	return str(data)


@api.route('/imgses')
def imgses():
	data={}
	rid=request.args['rid']

	q="select * from request  where request_id='%s'"%(rid)
	res=select(q)
	
	data['data']=res
	data['status']="success"
	data['method']='imgses'
	return str(data)

@api.route('/send_reply')
def send_reply():
	data={}
	rep=request.args['rep']
	cid=request.args['cid']

	q="update complaint set reply='%s' where complaint_id='%s'"%(rep,cid)
	update(q)
	data['status']="success"
	data['method']='send_reply'
	return str(data)


@api.route('/add_fav')
def add_fav():
	data={}

	rid=request.args['mid']
	
	
	q="select * from request  where request_id='%s'"%(rid)
	res=select(q)
	if res:
		data['data']=res
		data['status']='success'
	data['method']="add_fav"
	return str(data)







@api.route('/getnumber', methods=['get', 'post'])
def getnumber():
    data = {}
    
    # Fetch data from 'user' table
    y = "SELECT * FROM user"
    user_res = select(y)
    
    # Fetch data from 'police' table
    y = "SELECT * FROM police"
    police_res = select(y)
    
    # Check if there are results for both user and police
    if user_res and police_res:
        # Extract phone numbers from user and police data
        user_phone_numbers = [user['phone'] for user in user_res]
        police_phone_numbers = [police['phone'] for police in police_res]
        
        
        # Combine both phone numbers into a single list or dict (based on your requirement)
        combined_phone_numbers = {
            'user_phone_numbers': user_phone_numbers,
            'police_phone_numbers': police_phone_numbers
        }
        print("sssssssssssssssssss",user_phone_numbers)
        print("uuuuuuuuuuuuuuuuuuuuu",police_phone_numbers)
        
        data['numbers'] = combined_phone_numbers
        data['status'] = 'success'
    else:
        data['status'] = 'error'
        data['message'] = 'No data found'
    
    data['method'] = "getnumber"
    return str(data)



@api.route('/checkissues')
def checkissues():
	data={}

	lid=request.args['lid']
	q="select * from detectedissues where login_id='%s'" %(lid)
	ress=select(q)
	if ress:
		q="select * from request  where user_id=(select user_id from user where login_id='%s') order by request_id desc limit 1"%(lid)
		res=select(q)
		if res:
			print(res[0]['request_id'])
			print(ress[0]['count'])
			if int(res[0]['request_id'])>int(ress[0]['count']):
				q="update detectedissues set count='%s' where login_id='%s'" %(res[0]['request_id'],lid)
				insert(q)
		
				data['status']='success'
			else:
				data['status']='failed'
		else:
			data['status']='failed'
	else:
		q="select * from request  where user_id=(select user_id from user where login_id='%s') order by request_id desc limit 1"%(lid)
		res=select(q)
		if res:
			q="insert into detectedissues values(null,'%s','%s')" %(lid,res[0]['request_id'])
			insert(q)
	
			data['status']='success'
		else:
			data['status']='failed'
	data['method']="checkissues"
	return str(data)



@api.route('/checkpoliceissues')
def checkpoliceissues():
	data={}

	lid=request.args['lid']
	q="select * from detectedemergency where login_id='%s'" %(lid)
	ress=select(q)
	if ress:
		q="select * from emergency  order by emergency_id desc limit 1"
		res=select(q)
		if res:
			print(res[0]['emergency_id'])
			print(ress[0]['count'])
			if int(res[0]['emergency_id'])>int(ress[0]['count']):
				q="update detectedemergency set count='%s' where login_id='%s'" %(res[0]['emergency_id'],lid)
				insert(q)
		
				data['status']='success'
			else:
				data['status']='failed'
		else:
			data['status']='failed'
	else:
		q="select * from emergency order by emergency_id desc limit 1"
		res=select(q)
		if res:
			q="insert into detectedemergency values(null,'%s','%s')" %(lid,res[0]['emergency_id'])
			insert(q)
	
			data['status']='success'
		else:
			data['status']='failed'
	data['method']="checkpoliceissues"
	return str(data)
