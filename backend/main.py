
from flask import Flask
from database import *
from public import public

from admin import admin

from user import user

from api import api
from police import police


app=Flask(__name__)
app.secret_key="abcd"
app.register_blueprint(public)
app.register_blueprint(admin,url_prefix='/admin')
app.register_blueprint(api,url_prefix='/api')
app.register_blueprint(police,url_prefix='/police')

app.register_blueprint(user,url_prefix='/user')

app.run(debug=True,port=5450,host="0.0.0.0")