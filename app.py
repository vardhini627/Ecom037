from flask import Flask,request,url_for,jsonify,session,make_response,redirect
from flask_cors import CORS
from werkzeug.middleware.proxy_fix import ProxyFix
from flask_session import Session
from werkzeug.utils import secure_filename
from cmail import send_mail
from otp import genotp
from stoken import endata,dndata
from datetime import datetime,timedelta
from flask_bcrypt import Bcrypt
import re
import razorpay
from io import BytesIO
from reportlab.platypus import HRFlowable,SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle
from reportlab.lib.pagesizes import A4
client = razorpay.Client(auth=("rzp_test_U576tXlmdvMcg8", "1iqpfZ0UU9y5aWSPfG5OZQLx"))
import os
from mysql.connector import (connection)
BASE_DIR=os.path.dirname(os.path.abspath(__file__))
print(BASE_DIR)
static_path=os.path.join(BASE_DIR,'static','uploads')
os.makedirs(static_path,exist_ok=True)
allowed_extensions={'jpg','jpeg','png','webg','gif'}
mydb=connection.MySQLConnection(user='flaskuser',host='localhost',db='flaskdb',password='admin@123')
app=Flask(__name__)
app.wsgi_app=ProxyFix(
    app.wsgi_app,x_for=1,x_proto=1,x_host=1,x_prefix=1
)
app.secret_key='Code@123'
CORS(app,supports_credentials=True,origins=['http://localhost:5173'])
app.config['PREFFERED_URL_SCHEME']='HTTPS'
app.config['SESSION_TYPE']='filesystem'
app.config["PERMANENT_SESSION_LIFETIME"]=timedelta(days=1)
app.config["SESSION_COOKIE_HTTPONLY"]=True        #prevents XSS access via JS
app.config["SESSION_COOKIE_SAMESITE"]="NONE"       #Use "None" + SeCURE=True if on different domains/HTTPS
app.config["SESSION_COOKIE_SECURE"]=True        #Set to True in production(HTTPS)
app.config['UPLOAD_FOLDER']=static_path
Session(app)
bcrypt=Bcrypt(app)
@app.route('/',methods=['GET'])
def home():
    return jsonify({"status":"success","message":"ok"}),200
@app.route('/admin/create',methods=['POST'])
def admincreate():
    cursor=None
    try:
        data=request.get_json() #dictinary data
        print(data)
        if not data:
            return jsonify({"status":"failed","message":"No input data given"}),401
        username=data.get('username').strip()
        if not username:
            return jsonify({"status":"failed","message":"username is required"}),401
        useremail=data.get('useremail').strip()
        if not useremail:
            return jsonify({"status":"failed","message":"Email required"}),401
        strg='^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        pattern=re.compile(strg,re.IGNORECASE)
        if not pattern.match(useremail):
            return jsonify({"status":"failed","message":"Invalid email"}),401
        userpassword=data.get('userpassword').strip()
        if not userpassword:
            return jsonify({"status":"failed","message":"password required"})
        hash_password=bcrypt.generate_password_hash(userpassword).decode('utf-8')
        useraddress=data.get('useraddress')
        if not useraddress:
            return jsonify({"status":"failed","message":"address required"})
        server_otp=genotp()
        otp_expiry_time=datetime.now()+timedelta(minutes=5)
        subject='admin registration otp'
        body=f'use the given otp{server_otp}'
        send_mail(to=useremail,subject=subject,body=body)
        mydb.ping(reconnect=True) #automatically restart mysql connection
        cursor=mydb.cursor()
        cursor.execute('select adminid,account_status,otp_expiry_time from admindata where admin_useremail=%s',[useremail])
        admin_storeddata=cursor.fetchone()
        if admin_storeddata:
            if admin_storeddata[1]=='active':
                return jsonify({"status":"failed","message":"Useralready existed"})
            if admin_storeddata[1]=='inactive' and admin_storeddata[2]< datetime.now():
                cursor.execute('update admindata set admin_username=%s,admin_userpassword=%s,admin_useraddress=%s,otp=%s,otp_expiry_time=%s,account_status=%s where admin_useremail=%s',[username,hash_password,useraddress,server_otp,otp_expiry_time,'inactive',useremail])
            if admin_storeddata[1]=='inactive' and admin_storeddata[2]> datetime.now():
                return jsonify({"status":"success","message":"Pls verify otp"})
        else:
            cursor.execute('insert into admindata(adminid,admin_username,admin_useremail,admin_userpassword,admin_useraddress,otp,otp_expiry_time,account_status) values(uuid_to_bin(uuid()),%s,%s,%s,%s,%s,%s,%s)',[username,useremail,hash_password,useraddress,server_otp,otp_expiry_time,'inactive'])
        mydb.commit()
        return jsonify({"status":"success","useremail":useremail,"message":f"Otp has been sent to given mail"}),200
    except Exception as e:
        print('Error inadmin register',str(e))
        return jsonify({"status":"failed","message":f"{str(e)}"})
    finally:
        if cursor:
            cursor.close()
@app.route('/admin/otpverify',methods=['POST'])
def admin_otpverify():
    cursor=None
    try:
        data=request.get_json()
        if not data:
            return jsonify({"status":"failed","message":"No input data was given"})
        user_otp=data.get('otp')
        user_otp_time=datetime.now()
        useremail=data.get('userEmail')
        mydb.ping(reconnect=True) #automatically restart mysql connection
        cursor=mydb.cursor()
        cursor.execute('select adminid,account_status,otp_expiry_time,otp from admindata where admin_useremail=%s',[useremail])
        admin_storeddata=cursor.fetchone()
        if admin_storeddata:
            if admin_storeddata[1]=='active':
                return jsonify({"status":"failed","message":"Useralready existed"})
            if admin_storeddata[1]=='inactive' and admin_storeddata[2]<user_otp_time:
                return jsonify({"status":"failed","message":"OTP Expiried"}),401
            if admin_storeddata[1]=='inactive' and admin_storeddata[2]>user_otp_time:
                if admin_storeddata[3]==user_otp:
                    cursor.execute('update admindata set otp=null,otp_expiry_time=null,account_status="active" where admin_useremail=%s',[useremail])
                    mydb.commit()
                    return jsonify({"status":"success","message":"otp verification successful"}),200
                else:
                    return jsonify({"status":"failure","message":"OTP invalid"}),404
        else:
            return jsonify({"status":"failed","message":"NO user found"})    
    except Exception as e:
        mydb.rollback()
        return jsonify({"status":"failed","message":f"Otp verification failed {str(e)}"}),500
    finally:
        if cursor:
            cursor.close()
@app.route('/admin/login',methods=['POST'])
def adminlogin():
    cursor=None
    try:
        data=request.get_json()
        if not data:
            return jsonify({"status":"failed","message":"NO input data was given"}),400
        login_useremail=data.get('email')
        if not login_useremail:
            return jsonify({"status":"failed","message":"Email required"}),401
        login_userpassword=data.get("password")
        if not login_userpassword:
            return jsonify({"status":"failed","message":"password required"}),401
        mydb.ping(reconnect=True) #automatically restart mysql connection
        cursor=mydb.cursor()
        cursor.execute('select bin_to_uuid(adminid),account_status,admin_userpassword,admin_username from admindata where admin_useremail=%s',[login_useremail])
        admin_storeddata=cursor.fetchone() #(1,'inactive','hash')
        if not admin_storeddata:
            return jsonify({"status":"failed","message":"No account found"}),400
        if admin_storeddata[1]=='inactive':
            return  jsonify({"status":"failed","message":"User Not verified pls register"})
        if admin_storeddata[1]=='active':
            if bcrypt.check_password_hash(admin_storeddata[2],login_userpassword):
                session['adminid']=admin_storeddata[0]
                session['adminname']=admin_storeddata[3]
                session['admin_email']=login_useremail
                print(session,'after login')
                return jsonify({"status":"success","message":"Login successful","admin":{"adminid":session.get('adminid'),"adminemail":session.get('admin_email'),"adminname":session.get('adminname')}}),200
            else:
                return jsonify({"status":"failed","message":"Invalid password"}),400
    except Exception as e:
        print('Error in login',str(e))
        return jsonify({"status":"failed","message":"Login verification failed"}),500
    finally:
        if cursor:
            cursor.close()
#python fuctionality to check extensions of image filename
def allowed_filetype(filename:str)->bool:
    return '.' in filename and filename.rsplit('.',1)[-1].lower() in allowed_extensions
@app.route('/admin/additem',methods=['POST'])
def additem():
    if 'adminid' not in session:
        return jsonify({"status":"failed","message":"pls login first no session found"}),401
    cursor=None 
    image_path=None
    try:
        itemdata=request.form
        if not itemdata:
            return jsonify({"status":"failed","message":"no input data given"}),400
        item_name=itemdata.get('title') #'None'
        if not item_name:
            return jsonify({"status":"failed","message":"Item name required"}),400
        item_description=itemdata.get('Description')
        item_about=itemdata.get('About_item')
        item_price=itemdata.get('price') #'557.67' or'fivefiftyfive'
        if not item_price:
            return jsonify({"status":"failed","message":"Item price required"}),400
        item_quantity=itemdata.get('quantity')
        if not item_quantity:
            return jsonify({"status":"failed","message":"Item quantity required"}),400
        try:
            item_price=float(item_price)
            item_quantity=int(item_quantity)
        except ValueError:
            return jsonify({"status":"failed","message":"Invalid price or quantity type"}),422
        item_category=itemdata.get('category','home_appliences')
        item_filedata=request.files.get('file')
        print(item_filedata)
        if not item_filedata:
            jsonify({"status":"failed","message":"Image required"}),400
        if not item_filedata.mimetype.startswith('image/'):
            return jsonify({"status":"failed","message":"Invalid filedata pls give image file"}),400
        if not allowed_filetype(item_filedata.filename):
            return jsonify({"status":"failed","message":f"Invalid filetype pls give jpg,jpeg,png,webp,gif"}),422
        sec_file=secure_filename(item_filedata.filename)
        ext=os.path.splitext(sec_file)
        new_filename=genotp()+ext[1] #"G6nE5g.png"
        image_path=os.path.join(app.config['UPLOAD_FOLDER'],new_filename)
        item_filedata.save(image_path)
        mydb.ping(reconnect=True)
        cursor=mydb.cursor(buffered=True)
        added_by=session.get('adminid')
        cursor.execute('insert into items(itemid,itemname,item_description,item_about,item_price,item_stock,item_imagename,item_category,added_by) values(uuid_to_bin(uuid()),%s,%s,%s,%s,%s,%s,%s,uuid_to_bin(%s))',[item_name,item_description,item_about,item_price,item_quantity,new_filename,item_category,added_by])
        mydb.commit()
        return jsonify({"status":"success","message":"Item added successfully"}),200
    except Exception as e:
        print('Error in additem',str(e))
        mydb.rollback()
        # if os.path.exists(image_path):
        #     os.remove(image_path)
        #     return jsonify({"status":"failed","message":f"{str(e)}"}),500
        return jsonify({"status":"failed","message":f"{str(e)}"}),500
    finally:
        if cursor:
            cursor.close()    
@app.route('/admin/items',methods=['GET'])
def adminitems():
    if not session.get('adminid'):
        return jsonify({"status":"failed","message":"No session found pls login"}),401
    cursor=None
    try:
        mydb.ping(reconnect=True)
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select bin_to_uuid(itemid),itemname,item_description,item_about,item_price,item_stock,item_category,item_imagename from items where added_by=uuid_to_bin(%s)',[session.get('adminid')])
        admin_itemsdata=cursor.fetchall()
        print(admin_itemsdata)
        if not admin_itemsdata:
            return jsonify({"status":"failed","message":"No items added"}),400
        products=[]
        for item in admin_itemsdata:
            products.append({
                "itemid":item[0],
                "itemname":item[1][0:10],
                "item_desc":item[2],
                "item_about":item[3],
                "price":item[4],
                "quantity":item[5],
                "category":item[6],
                "image":url_for('static',filename=f'uploads/{item[7]}',_external=True)
            })
        return jsonify({"status":"success","message":"Admin products","products":products}),200
    except Exception as e:
        print('Error in adminproducts',str(e))
        return jsonify({"status":"failed","message":f"{str(e)}"}),500
    finally:
        if cursor:
            cursor.close()
@app.route('/admin/items/<itemid>',methods=['GET'])
def itemview(itemid):
    if not session.get('adminid'):
        return jsonify({"status":"failed","message":"No session found pls login"}),401
    cursor=None
    try:
        mydb.ping(reconnect=True)
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select bin_to_uuid(itemid),itemname,item_description,item_about,item_price,item_stock,item_category,item_imagename from items where added_by=uuid_to_bin(%s) and itemid=uuid_to_bin(%s)',[session.get('adminid'),itemid])
        item_data=cursor.fetchone()
        print(item_data)
        if not item_data:
            return jsonify({"status":"failed","message":"No item found"}),400
     
        product={
            "itemid":item_data[0],
            "itemname":item_data[1][0:10],
            "item_desc":item_data[2],
            "item_about":item_data[3],
            "price":item_data[4],
            "quantity":item_data[5],
            "category":item_data[6],
            "image":url_for('static',filename=f'uploads/{item_data[7]}',_external=True)
            }
        return jsonify({"status":"success","message":"Admin products","product":product}),200
    except Exception as e:
        print('Error in adminproducts',str(e))
        return jsonify({"status":"failed","message":f"{str(e)}"}),500
    finally:
        if cursor:
            cursor.close()     
@app.route('/admin/delete/<itemid>',methods=['DELETE'])
def itemdelete(itemid):
    if not session.get('adminid'):
        return jsonify({"status":"failed","message":"No session found pls login"}),401
    cursor=None
    old_image_path=None
    try:
        mydb.ping(reconnect=True)
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select bin_to_uuid(itemid),itemname,item_description,item_about,item_price,item_stock,item_category,item_imagename from items where added_by=uuid_to_bin(%s) and itemid=uuid_to_bin(%s)',[session.get('adminid'),itemid])
        item_data=cursor.fetchone()
        print(item_data)
        if not item_data:
            return jsonify({"status":"failed","message":"No item found"}),400
        item_imgname=item_data[7]
        old_image_path=os.path.join(app.config['UPLOAD_FOLDER'],item_imgname)
        print(old_image_path)
        cursor.execute('delete from items where added_by=uuid_to_bin(%s) and itemid=uuid_to_bin(%s)',[session.get('adminid'),itemid])
        mydb.commit()
        if old_image_path:
            os.remove(old_image_path)
        return jsonify({"status":"success","message":"Item Deleted Successfully"}),200
    except Exception as e:
        mydb.rollback()
        return jsonify({"status":"failed","message":f"Could not delete item {str(e)} "}),500
    finally:
        if cursor:
            cursor.close()   
@app.route('/admin/update/<itemid>',methods=['PUT'])
def itemupdate(itemid):
    if not session.get('adminid'):
            return jsonify({"status":"failed","message":"No session found pls login"}),401
    cursor=None
    old_image_path=None
    new_image_path=None
    try:
        mydb.ping(reconnect=True)
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select bin_to_uuid(itemid),itemname,item_description,item_about,item_price,item_stock,item_category,item_imagename from items where added_by=uuid_to_bin(%s) and itemid=uuid_to_bin(%s)',[session.get('adminid'),itemid])
        item_data=cursor.fetchone()
        print(item_data)
        if not item_data:
            return jsonify({"status":"failed","message":"No item found"}),400
        old_image=item_data[7]
        #get all the updated details
        data=request.form
        if not data:
            return jsonify({"status":"failed","message":"No input was given"}),400
        updated_itemname=data.get('title').strip()
        updated_itemdesc=data.get('Description').strip()
        updated_itemabout=data.get('About_item').strip()
        updated_itemquantity=data.get('quantity')
        updated_itemprice=data.get('price')
        try:
            updated_itemprice=float(updated_itemprice)
            updated_itemquantity=int(updated_itemquantity)
        except ValueError:
            return jsonify({"status":"failed","message":"Invalid type for price or quantity"}),400
        updated_category=data.get('category')
        updated_filedata=request.files.get('file')
        print(updated_filedata)
        filename=item_data[7] #getting old image filename from DB
        if updated_filedata:
            filename=updated_filedata.filename
            if not updated_filedata.mimetype.startswith('image/'):
                return jsonify({"status":"failed","message":"Invalid filedata pls give image file"}),400
            if not allowed_filetype(filename):
                return jsonify({"status":"failed","message":f"Invalid filetype pls give jpg,jpeg,png,webp,gif"}),422
            sec_file=secure_filename(filename)
            ext=os.path.splitext(sec_file)
            filename=genotp()+ext[1] #"G6nE5g.png"
            new_image_path=os.path.join(app.config['UPLOAD_FOLDER'],filename)
            updated_filedata.save(new_image_path)
            old_image_path=os.path.join(app.config['UPLOAD_FOLDER'],old_image)
        cursor.execute("update items set itemname=%s,item_description=%s,item_about=%s,item_price=%s,item_stock=%s,item_imagename=%s,item_category=%s where added_by=uuid_to_bin(%s) and itemid=uuid_to_bin(%s)",[updated_itemname,updated_itemdesc,updated_itemabout,updated_itemprice,updated_itemquantity,filename,updated_category,session.get('adminid'),itemid])
        mydb.commit()
        if old_image_path and os.path.exists(new_image_path):
            os.remove(old_image_path)
        return jsonify({"status":"success","message":"Item Updated successfully"}),200
    except Exception as e:
        mydb.rollback()
        return jsonify({"status":"failed","message":f"Could not update item {str(e)} "}),500
    finally:
        if cursor:
            cursor.close() 
@app.route('/user/create',methods=['POST'])
def usercreate():
    cursor=None
    try:
        data=request.get_json() #dictinary data
        print(data)
        if not data:
            return jsonify({"status":"failed","message":"No input data given"}),401
        username=data.get('username').strip()
        if not username:
            return jsonify({"status":"failed","message":"username is required"}),401
        useremail=data.get('useremail').strip()
        if not useremail:
            return jsonify({"status":"failed","message":"Email required"}),401
        strg='^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        pattern=re.compile(strg,re.IGNORECASE)
        if not pattern.match(useremail):
            return jsonify({"status":"failed","message":"Invalid email"}),401
        userpassword=data.get('userpassword').strip()
        if not userpassword:
            return jsonify({"status":"failed","message":"password required"})
        hash_password=bcrypt.generate_password_hash(userpassword).decode('utf-8')
        useraddress=data.get('useraddress')
        if not useraddress:
            return jsonify({"status":"failed","message":"address required"})
        userphone=data.get('userphone')
        usergender=data.get('usergender')
        server_otp=genotp()
        otp_expiry_time=datetime.now()+timedelta(minutes=5)
        subject='User registration otp'
        body=f'Use the given otp {server_otp}'
        send_mail(to=useremail,subject=subject,body=body)
        mydb.ping(reconnect=True) #automatically restart mysql connection
        cursor=mydb.cursor()
        cursor.execute('select userid,account_status,otp_expiry_time from userdata where useremail=%s',[useremail])
        user_storeddata=cursor.fetchone()
        if user_storeddata:
            if user_storeddata[1]=='active':
                return jsonify({"status":"failed","message":"Useralready existed"})
            if user_storeddata[1]=='inactive' and user_storeddata[2]< datetime.now():
                cursor.execute('update userdata set username=%s,userpassword=%s,useraddress=%s,otp=%s,otp_expiry_time=%s,account_status=%s where useremail=%s',[username,hash_password,useraddress,server_otp,otp_expiry_time,'inactive',useremail])
            if user_storeddata[1]=='inactive' and user_storeddata[2]> datetime.now():
                return jsonify({"status":"success","message":"Pls verify otp"})
        else:
            cursor.execute('insert into userdata(userid,username,useremail,userpassword,useraddress,otp,otp_expiry_time,account_status,userphone,usergender) values(uuid_to_bin(uuid()),%s,%s,%s,%s,%s,%s,%s,%s,%s)',[username,useremail,hash_password,useraddress,server_otp,otp_expiry_time,'inactive',userphone,usergender])
        mydb.commit()
        return jsonify({"status":"success","useremail":useremail,"message":f"Otp has been sent to given mail"}),200
    except Exception as e:
        print('Error in user register',str(e))
        return jsonify({"status":"failed","message":f"{str(e)}"})
    finally:
        if cursor:
            cursor.close()
@app.route('/user/otpverify',methods=['POST'])
def user_otpverify():
    cursor=None
    try:
        data=request.get_json()
        if not data:
            return jsonify({"status":"failed","message":"No input data was given"})
        user_otp=data.get('otp')
        user_otp_time=datetime.now()
        useremail=data.get('userEmail')
        mydb.ping(reconnect=True) #automatically restart mysql connection
        cursor=mydb.cursor()
        cursor.execute('select userid,account_status,otp_expiry_time,otp from userdata where useremail=%s',[useremail])
        user_storeddata=cursor.fetchone()
        if user_storeddata:
            if user_storeddata[1]=='active':
                return jsonify({"status":"failed","message":"Useralready existed"})
            if user_storeddata[1]=='inactive' and user_storeddata[2]<user_otp_time:
                return jsonify({"status":"failed","message":"OTP Expiried"}),401
            if user_storeddata[1]=='inactive' and user_storeddata[2]>user_otp_time:
                if user_storeddata[3]==user_otp:
                    cursor.execute('update userdata set otp=null,otp_expiry_time=null,account_status="active" where useremail=%s',[useremail])
                    mydb.commit()
                    return jsonify({"status":"success","message":"otp verification successful"}),200
                else:
                    return jsonify({"status":"failure","message":"OTP invalid"}),404
        else:
            return jsonify({"status":"failed","message":"NO user found"})    
    except Exception as e:
        mydb.rollback()
        return jsonify({"status":"failed","message":f"Otp verification failed {str(e)}"}),500
    finally:
        if cursor:
            cursor.close()
@app.route('/user/login',methods=['POST'])
def userlogin():
    cursor=None
    try:
        data=request.get_json()
        if not data:
            return jsonify({"status":"failed","message":"NO input data was given"}),400
        login_useremail=data.get('email')
        if not login_useremail:
            return jsonify({"status":"failed","message":"Email required"}),401
        login_userpassword=data.get("password")
        if not login_userpassword:
            return jsonify({"status":"failed","message":"password required"}),401
        mydb.ping(reconnect=True) #automatically restart mysql connection
        cursor=mydb.cursor()
        cursor.execute('select bin_to_uuid(userid),account_status,userpassword,username from userdata where useremail=%s',[login_useremail])
        user_storeddata=cursor.fetchone() #(1,'inactive','hash')
        if not user_storeddata:
            return jsonify({"status":"failed","message":"No account found"}),400
        if user_storeddata[1]=='inactive':
            return  jsonify({"status":"failed","message":"User Not verified pls register"})
        if user_storeddata[1]=='active':
            if bcrypt.check_password_hash(user_storeddata[2],login_userpassword):
                session['userid']=user_storeddata[0]
                session['username']=user_storeddata[3]
                session['user_email']=login_useremail
                print(session,'after login')
                return jsonify({"status":"success","message":"Login successful","user":{"userid":session.get('userid'),"useremail":session.get('user_email'),"username":session.get('username')}}),200
            else:
                return jsonify({"status":"failed","message":"Invalid password"}),400
    except Exception as e:
        print('Error in login',str(e))
        return jsonify({"status":"failed","message":"Login verification failed"}),500
    finally:
        if cursor:
            cursor.close() 
@app.route('/products',methods=['GET'])
def products():
    cursor=None
    try:
        mydb.ping(reconnect=True)
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select bin_to_uuid(itemid),itemname,item_description,item_about,item_price,item_stock,item_category,item_imagename from items')
        itemsdata=cursor.fetchall()
        if not itemsdata:
            return jsonify({"status":"failed","message":"No items added"}),400
        products=[]
        for item in itemsdata:
            products.append({
                "itemid":item[0],
                "itemname":item[1],
                "item_desc":item[2],
                "item_about":item[3],
                "price":item[4],
                "quantity":item[5],
                "category":item[6],
                "image":url_for('static',filename=f'uploads/{item[7]}',_external=True)
            })
        return jsonify({"status":"success","message":"All products","products":products}),200
    except Exception as e:
        print('Error in products',str(e))
        return jsonify({"status":"failed","message":f"{str(e)}"}),500
    finally:
        if cursor:
            cursor.close()      
@app.route('/user/cart',methods=['POST'])
def addcart():
    if not session.get('userid'):
        return jsonify({"status":"failed","message":"No session found pls login"}),401
    try:
        data=request.get_json()
        if not data:
            return jsonify({"status":"failed","message":"No input given"}),401
        itemid=data.get('itemid')
        quantity=data.get('quantity')
        try:
            quantity=int(quantity)
        except ValueError:
            return jsonify({"status":"failed","message":"Invalid type for quantity"}),400
        mydb.ping(reconnect=True)
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select item_stock from items where itemid=uuid_to_bin(%s)',[itemid])
        item_data=cursor.fetchone()
        if not item_data:
            return jsonify({"status":"failed","message":"Item Not found"}),404
        available_stock=item_data[0] #5
        if quantity>available_stock:
            return jsonify({"status":"failed","message":"quantity exceeded than available stock"}),400
        #checking product already in cart or not
        cursor.execute('select quantity from cart where itemid=uuid_to_bin(%s) and userid=uuid_to_bin(%s)',[itemid,session.get('userid')])
        cart_quantity=cursor.fetchone()
        if cart_quantity:
            updated_quantity=cart_quantity[0]+1
            if updated_quantity>available_stock:
                return jsonify({"status":"failed","message":"Item quantity exceed than available stock"}),401
            cursor.execute('update cart set quantity=%s where userid=uuid_to_bin(%s) and itemid=uuid_to_bin(%s)',[updated_quantity,session.get('userid'),itemid])
            message="Item quantity updated in Cart"
            mydb.commit()
        else:
            cursor.execute('insert into cart(cart_id,itemid,userid,quantity) values(uuid_to_bin(uuid()),uuid_to_bin(%s),uuid_to_bin(%s),%s)',[itemid,session.get('userid'),quantity])
            message='Item Added to cart'
            mydb.commit()
        return jsonify({"status":"success","message":message}),200
    except Exception as e:
        mydb.rollback()
        print('Error in cart',str(e))
        return jsonify({"status":"failed","message":f"{str(e)}"}),500
    finally:
        if cursor:
            cursor.close()
@app.route('/user/cart/view',methods=['GET'])
def viewcart():
    if not session.get('userid'):
            return jsonify({"status":"failed","message":"No session found pls login"}),401
    cursor=None
    try:
        mydb.ping(reconnect=True)
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select bin_to_uuid(i.itemid),i.itemname,i.item_price,c.quantity,i.item_category,i.item_imagename from items i inner join cart c on i.itemid=c.itemid where c.userid=uuid_to_bin(%s)',[session.get('userid')])
        cart_items=cursor.fetchall()
        print(cart_items)
        if not cart_items:
            return jsonify({"status":"failed","message":"No cart items"}),401
        items_data=[]
        sub_total=0
        for item in cart_items:
            itemid=item[0]
            itemname=item[1]
            price=float(item[2])
            quantity=int(item[3])
            category=item[4]
            image_url=url_for('static',filename=f'uploads/{item[5]}',_external=True)
            total=price *quantity #200 400
            sub_total=sub_total+total
            items_data.append({
                "itemid":itemid,
                "itemname":itemname,
                "price":price,
                "quantity":quantity,
                "total":total,
                "category":category,
                "image":image_url,
                "sub_total":sub_total
            })
        delivery=40
        tax=round(sub_total*0.05,2)
        grand_total=delivery+tax+sub_total
        return jsonify({"status":"success","message":"cart_items","cart_items":items_data,
                        "summary":{"delivery":delivery,"tax":tax,"grand_total":grand_total,"subtotal":sub_total}}),200
    except Exception as e:
        print('Error in cart',str(e))
        return jsonify({"status":"failed","message":f"{str(e)}"}),500
    finally:
        if cursor:
            cursor.close()          
@app.route('/user/cart/update',methods=['PUT'])
def cartupdate():
    if not session.get('userid'):
        return jsonify({"status":"failed","message":"No session found pls login"}),401
    try:
        data=request.get_json()
        if not data:
            return jsonify({"status":"failed","message":"No input given"}),401
        itemid=data.get('itemid')
        quantity=data.get('quantity')
        try:
            quantity=int(quantity)
        except ValueError:
            return jsonify({"status":"failed","message":"Invalid type for quantity"}),400
        mydb.ping(reconnect=True)
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select item_stock from items where itemid=uuid_to_bin(%s)',[itemid])
        item_data=cursor.fetchone()
        if not item_data:
            return jsonify({"status":"failed","message":"Item Not found"}),404
        available_stock=item_data[0] #5
        if quantity>available_stock:
            return jsonify({"status":"failed","message":"quantity exceeded than available stock"}),400
        #checking product already in cart or not
        cursor.execute('select quantity from cart where itemid=uuid_to_bin(%s) and userid=uuid_to_bin(%s)',[itemid,session.get('userid')])
        cart_quantity=cursor.fetchone()
        if not cart_quantity:
            return  jsonify({"status":"failed","message":"No Item found in cart"}),400
        cursor.execute('update cart set quantity=%s where itemid=uuid_to_bin(%s) and userid=uuid_to_bin(%s)',[quantity,itemid,session.get('userid')])
        message='cart item updated successfully'
        mydb.commit()
        return jsonify({"ststus":"success","message":message}),200
    except Exception as e:
        mydb.rollback()
        print('Error in cart',str(e))
        return jsonify({"status":"failed","message":f"{str(e)}"}),500
    finally:
        if cursor:
            cursor.close()    
@app.route('/user/cart/remove/<itemid>',methods=['DELETE'])
def cartremove(itemid):
    if not session.get('userid'):
        return jsonify({"status":"failed","message":"No session found pls login"}),401
    try:
        mydb.ping(reconnect=True)
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select item_stock from items where itemid=uuid_to_bin(%s)',[itemid])
        item_data=cursor.fetchone()
        if not item_data:
            return jsonify({"status":"failed","message":"Item Not found"}),404
        #checking product already in cart or not
        cursor.execute('select quantity from cart where itemid=uuid_to_bin(%s) and userid=uuid_to_bin(%s)',[itemid,session.get('userid')])
        cart_quantity=cursor.fetchone()
        if not cart_quantity:
            return  jsonify({"status":"failed","message":"No Item found in cart"}),400
        cursor.execute('delete from cart where itemid=uuid_to_bin(%s) and userid=uuid_to_bin(%s)',[itemid,session.get('userid')])
        message='cart item removed successfully'
        mydb.commit()
        return jsonify({"ststus":"success","message":message}),200
    except Exception as e:
        mydb.rollback()
        print('Error in cart',str(e))
        return jsonify({"status":"failed","message":f"{str(e)}"}),500
    finally:
        if cursor:
            cursor.close()
@app.route('/payment',methods=['POST'])
def payment():
    if not session.get('userid'):
            return jsonify({"status":"failed","message":"No session found pls login"}),401
    cursor=None
    try:
        data=request.get_json()
        if not data:
            return jsonify({"status":"failed","message":"No input was given"}),401
        payment_type=data.get('type')
        mydb.ping(reconnect=True)
        cursor=mydb.cursor(buffered=True)
        if payment_type=='cart':
            cursor.execute('select bin_to_uuid(i.itemid),i.itemname,i.item_price,c.quantity,i.item_category,i.item_imagename from items i inner join cart c on i.itemid=c.itemid where c.userid=uuid_to_bin(%s)',[session.get('userid')])
            cart_items=cursor.fetchall()
        else:
            itemid=data.get('itemid')
            quantity=data.get('quantity')
            cursor.execute('select item_stock from items where itemid=uuid_to_bin(%s)',[itemid])
            item_data=cursor.fetchone()
            if not item_data:
                return jsonify({"status":"failed","message":"Item Not found"}),404
            available_stock=item_data[0] #5
            if quantity>available_stock:
                return jsonify({"status":"failed","message":"quantity exceeded than available stock"}),400
            cursor.execute('select bin_to_uuid(i.itemid),i.itemname,i.item_price,i.item_stock,i.item_category,i.item_imagename from items i where itemid=uuid_to_bin(%s)',[itemid])
            storeditem_data=cursor.fetchone()
            cart_items=[(storeditem_data[0],storeditem_data[1],storeditem_data[2],quantity,storeditem_data[4],storeditem_data[5])]
        if not cart_items:
            return jsonify({"status":"failed","message":"No items"}),400
        items_data=[]
        sub_total=0
        for item in cart_items:
            itemid=item[0]
            itemname=item[1]
            price=float(item[2])
            quantity=int(item[3])
            category=item[4]
            image_url=url_for('static',filename=f'uploads/{item[5]}',_external=True)
            total=price *quantity #200 400
            sub_total=sub_total+total
            items_data.append({
                    "itemid":itemid,
                    "itemname":itemname,
                    "price":price,
                    "quantity":quantity,
                    "total":total,
                    "category":category,
                    "image":image_url,
                    "sub_total":sub_total
                })
        delivery=40
        tax=round(sub_total*0.05,2)
        grand_total=delivery+tax+sub_total
        razorpay_amount=int(grand_total*100) #convert into paise
        order=client.order.create({
            "amount": razorpay_amount,
            "currency": "INR",
            "receipt": f"{session.get('username')}"  
            })
        print('order created',order)
        return jsonify({
            "status":"success","order":{"order_id":order['id'],"amount":order['amount'],"currency":order['currency']},
            "cart_items":items_data,
            "summary":{"delivery":delivery,"tax":tax,"grand_total":grand_total,"subtotal":sub_total},'razorpay_key':'rzp_test_U576tXlmdvMcg8'
        })
    except Exception as e:
        mydb.rollback()
        print('Error in order create',str(e))
        return jsonify({"status":"failed","message":f"{str(e)}"}),500
    finally:
        if cursor:
            cursor.close()  
@app.route('/payment/verify',methods=['POST'])
def paymentverify():
    cursor=None
    try:
        if not session.get('userid'):
            return jsonify({"status":"failed","message":"pls login first"}),401
        data=request.get_json()
        razorpay_orderid=data.get('razorpay_order_id')
        razorpay_paymentid=data.get('razorpay_payment_id')
        razorpay_signature=data.get('razorpay_signature')
        payment_type=data.get('mode')
        params_dict={
            "razorpay_order_id":razorpay_orderid,
            'razorpay_payment_id':razorpay_paymentid,
            "razorpay_signature":razorpay_signature
        }
        try:
            client.utility.verify_payment_signature(params_dict)
            print("Signature verified successfully")
        except razorpay.errors.SignatureVerificationError:
            print("Signature verification failed")
            return jsonify({"status":"failed","message":"Verification failed"}),500
        mydb.ping(reconnect=True)
        cursor=mydb.cursor(buffered=True)
        if payment_type=='cart':
            cursor.execute('select bin_to_uuid(i.itemid),i.itemname,i.item_price,c.quantity,i.item_category,i.item_imagename from items i inner join cart c on i.itemid=c.itemid where c.userid=uuid_to_bin(%s)',[session.get('userid')])
            cart_items=cursor.fetchall()
        else:
            itemid=data.get('itemid')
            quantity=data.get('quantity')
            cursor.execute('select item_stock from items where itemid=uuid_to_bin(%s)',[itemid])
            item_data=cursor.fetchone()
            if not item_data:
                return jsonify({"status":"failed","message":"Item Not found"}),404
            available_stock=item_data[0] #5
            if quantity>available_stock:
                return jsonify({"status":"failed","message":"quantity exceeded than available stock"}),400
            cursor.execute('select bin_to_uuid(i.itemid),i.itemname,i.item_price,i.item_stock,i.item_category,i.item_imagename from items i where itemid=uuid_to_bin(%s)',[itemid])
            storeditem_data=cursor.fetchone()
            cart_items=[(storeditem_data[0],storeditem_data[1],storeditem_data[2],quantity,storeditem_data[4],storeditem_data[5])]
        if not cart_items:
            return jsonify({"status":"failed","message":"No items"}),400
        order_items=[]
        sub_total=0
        for item in cart_items:
            price=float(item[2])
            quantity=int(item[3])        
            total=price *quantity #200 400
            sub_total=sub_total+total
        delivery=40
        tax=round(sub_total*0.05,2)
        grand_total=delivery+tax+sub_total
        
        cursor.execute('insert into orders(razorpay_ordid, razorpay_paymentid,grand_total,delivery,tax,userid,sub_total) values(%s,%s,%s,%s,%s,uuid_to_bin(%s),%s)',[razorpay_orderid,razorpay_paymentid,grand_total,delivery,tax,session.get('userid'),sub_total])
        ord_id=cursor.lastrowid
        inserting_orditems='''insert into order_items(orderid,itemid,itemname,itemprice,itemquantity,itemcategory,itemimage,total) values(%s,uuid_to_bin(%s),%s,%s,%s,%s,%s,%s)'''
        for item in cart_items:
            itemid=item[0]
            itemname=item[1]
            price=float(item[2])
            quantity=int(item[3])
            category=item[4]
            image=item[5]
            image_url=url_for('static',filename=f'uploads/{item[5]}',_external=True)
            total=price *quantity #200 400
            sub_total=sub_total+total
            order_items.append({
                "itemid":itemid,
                "itemname":itemname,
                "price":price,
                "quantity":quantity,
                "total":total,
                "category":category,
                "image":image_url,
                "sub_total":sub_total
            })
            cursor.execute(inserting_orditems,[ord_id,itemid,itemname,price,quantity,category,image,total])
            #quantity update
            cursor.execute('update items set item_stock=item_stock-%s where itemid=uuid_to_bin(%s)',[quantity,itemid])
            mydb.commit()
        #deleting items from cart after payment
        cursor.execute('delete from cart where userid=uuid_to_bin(%s)',[session.get('userid')])
        mydb.commit()
        return jsonify({
            "status":"success",
            "message":"payment verification successfull",
            "ordered_items":order_items,
            "payment":{"payment_id":razorpay_paymentid,"order_id":razorpay_orderid},
            "summary":{"delivery":delivery,"tax":tax,"grand_total":grand_total,"subtotal":sub_total}
        })
    except Exception as e:
        mydb.rollback()
        print('Error in payment verification',str(e))
        return jsonify({"status":"failed","message":f"{str(e)}"}),500
    finally:
        if cursor:
            cursor.close()

@app.route('/user/logout',methods=['GET'])      
def userlogout():
    session.clear()                     
    return jsonify({"status":"success","message":"user logout successfull"})   
@app.route('/user/orders',methods=['GET'])
def myorders():
    if not session.get('userid'):
        return jsonify({"status":"failed","message":"Pls login session not found"}),401
    cursor=None
    try:
        mydb.ping(reconnect=True)
        cursor=mydb.cursor()
        cursor.execute('select orderid,razorpay_paymentid,grand_total,delivery,tax,sub_total,status,created_at from orders where userid=uuid_to_bin(%s)',[session.get('userid')])
        myorders_list=cursor.fetchall()
        if not myorders_list:
            return jsonify({"status":"failed","message":"NO orders found"}),404
        print(myorders_list)
        orders=[]
        for item in myorders_list:
            orders.append({
                "orderid":item[0],
                "grand_total":float(item[2]),
                "total":float(item[5]),
                "status":item[6]
            }) 
        return jsonify({"status":"success","message":"Myorders","orders":orders})       
    except Exception as e:
        print('Error in Myorders',str(e))
        return jsonify({"status":"failed","message":"could not fetch orders"}),500
    finally:
        if cursor:
            cursor.close()
@app.route('/user/ord_details/<orderid>',methods=['GET'])
def order_details(orderid):
    if not session.get('userid'):
        return jsonify({"status":"failed","message":"Pls login session not found"}),401
    cursor=None
    try:
        mydb.ping(reconnect=True)
        cursor=mydb.cursor()
        cursor.execute('select orderid,razorpay_paymentid,grand_total,delivery,tax,sub_total,status,created_at from orders where userid=uuid_to_bin(%s) and orderid=%s',[session.get('userid'),orderid])
        order_data=cursor.fetchone()
        if not order_data:
            return jsonify({"status":"failed","message":"NO order found"}),404
        print(order_data)
        orders=[]
        orders.append({
                "orderid":order_data[0],
                "grand_total":float(order_data[2]),
                "total":float(order_data[5]),
                "status":order_data[6]
                }) 
        cursor.execute('select order_details_id,orderid,bin_to_uuid(itemid),itemname,itemprice,itemquantity,total,itemcategory,itemimage from order_items where orderid=%s',[orderid])
        ordered_items=cursor.fetchall()
        if not ordered_items:
            return jsonify({"status":"failed","message":"No Items found "}),400
        items=[]
        for i in ordered_items:
            items.append({
                "itemid":i[2],
                "item_name":i[3],
                "item_price":i[4],
                "item_quantity":i[5],
                "subtotal":i[6],
                "item_image":url_for('static',filename=f'uploads/{i[8]}',_external=True)
            })
        return jsonify({"status":"success","message":"order items","order":orders,"items":items}),200
    except Exception as e:
        print('Error in Myorder details',str(e))
        return jsonify({"status":"failed","message":"could not fetch orders"}),500
    finally:
        if cursor:
            cursor.close()  
@app.route(
    '/user/invoice/<int:ord_id>',
    methods=['GET']
)
def get_invoice(ord_id):

    cursor = None

    try:

        # ---------------- LOGIN CHECK ----------------
        if 'userid' not in session:

            return jsonify({

                'status': 'failed',

                'message': 'Please login first'

            }), 401


        # reconnect automatically if mysql connection lost
        mydb.ping(reconnect=True)

        cursor = mydb.cursor(buffered=True)


        userid = session.get('userid')


        # ---------------- GET ORDER ----------------
        cursor.execute(
            '''
            SELECT

                orderid,
                razorpay_ordid,
                razorpay_paymentid,
                sub_total,
                delivery,
                tax,
                grand_total,
                status

            FROM orders

            WHERE userid=uuid_to_bin(%s)
            AND orderid=%s
            ''',
            [userid, ord_id]
        )

        order_data = cursor.fetchone()


        if not order_data:

            return jsonify({

                'status': 'failed',

                'message': 'Order not found'

            }), 404


        # ---------------- GET ORDER ITEMS ----------------
        cursor.execute(
            '''
            SELECT
                itemname,
                itemprice,
                itemquantity,
                total,
                itemcategory

            FROM order_items

            WHERE orderid=%s
            ''',
            [ord_id]
        )

        order_items = cursor.fetchall()


        # ---------------- CREATE PDF BUFFER ----------------
        pdf_buffer = BytesIO()


        # ---------------- CREATE DOCUMENT ----------------
        doc = SimpleDocTemplate(

            pdf_buffer,

            pagesize=A4,

            rightMargin=30,

            leftMargin=30,

            topMargin=30,

            bottomMargin=20
        )


        styles = getSampleStyleSheet()

        elements = []


        # ---------------- TITLE ----------------
        title = Paragraph(

            "<b>BUYROUTE INVOICE</b>",

            styles['Title']
        )

        elements.append(title)

        elements.append(Spacer(1, 15))


        # ---------------- ORDER DETAILS ----------------
        order_info = f"""

        <b>Order ID:</b> {order_data[0]} <br/>

        <b>Razorpay Order ID:</b> {order_data[1]} <br/>

        <b>Payment ID:</b> {order_data[2]} <br/>

        <b>Order  status:</b> {order_data[7]} <br/>

        """


        order_para = Paragraph(

            order_info,

            styles['BodyText']
        )

        elements.append(order_para)

        elements.append(Spacer(1, 10))

        elements.append(HRFlowable(width="100%"))

        elements.append(Spacer(1, 15))


        # ---------------- TABLE DATA ----------------
        table_data = [[

            'Item Name',

            'Category',

            'Price',

            'Quantity',

            'Subtotal'
        ]]


        for item in order_items:

            table_data.append([

                item[0][0:20],

                item[4],

                f"₹{float(item[1])}",

                str(item[2]),

                f"₹{float(item[3])}"
            ])


        # ---------------- CREATE TABLE ----------------
        table = Table(

            table_data,

                              colWidths=[180, 100, 80, 70, 80]
        )


        # ---------------- TABLE STYLE ----------------
        table.setStyle(

            TableStyle([

                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0d6efd')),

                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),

                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),

                ('FONTSIZE', (0, 0), (-1, -1), 10),

                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),

                ('GRID', (0, 0), (-1, -1), 1, colors.black),

                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),

                ('ALIGN', (2, 1), (-1, -1), 'CENTER')
            ])
        )

        elements.append(table)

        elements.append(Spacer(1, 20))


        # ---------------- SUMMARY ----------------
        summary = f"""

        <b>Items Total:</b> ₹{float(order_data[3])}<br/><br/>

        <b>Delivery:</b> ₹{float(order_data[4])}<br/><br/>

        <b>Tax:</b> ₹{float(order_data[5])}<br/><br/>

        <b>Grand Total:</b> ₹{float(order_data[6])}

        """


        summary_para = Paragraph(

            summary,

            styles['Heading3']
        )

        elements.append(summary_para)

        elements.append(Spacer(1, 25))


        # ---------------- FOOTER ----------------
        footer = Paragraph(

            "Thank you for shopping with BUYROUTE",

            styles['Italic']
        )

        elements.append(footer)


        # ---------------- BUILD PDF ----------------
        doc.build(elements)

        pdf_buffer.seek(0)


        # ---------------- RESPONSE ----------------
        response = make_response(

            pdf_buffer.getvalue()
        )

        response.headers['Content-Type'] = 'application/pdf'

        response.headers['Content-Disposition'] = (

            f'attachment; filename=invoice_{ord_id}.pdf'
        )

        return response


    except Exception as e:

        print(f'Invoice Error: {e}')

        return jsonify({

            'status': 'failed',

            'message': str(e)

        }), 500


    finally:

        if cursor:
            cursor.close()   
@app.route('/user/forgotpassword',methods=['POST'])
def forgotpassword():
    cursor=None
    try:
        forgot_email=request.get_json()['email']
        if not forgot_email:
            return jsonify({"status":"failed","message":"email required"}),400
        mydb.ping(reconnect=True)
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select count(*) from userdata where useremail=%s',[forgot_email])
        count_email=cursor.fetchone() #(1,) or (0,)
        if not count_email:
            return  jsonify({"status":"failed","message":"email not verified"}),404
        if count_email[0]==1:
            #resetlink
            subject ='Reset link for User forgot password'
            token = endata(forgot_email)
            reset_link = f"http://localhost:5173/new-password?token={token}"
            body = f"""
            Click the below link to reset your password:
            {reset_link}"""
            send_mail(to=forgot_email,subject=subject,body=body)
            return jsonify({"status":"success","message":"Password reset link sent successfully!"}),200
        elif count_email[0]==0:
            return jsonify({"status":"failed","message":"User not registered"}),404
    except Exception as e:
        print('Forgot password error',str(e))
        return jsonify({"status":"failed","message":"error in forgotpassword"}),500

@app.route('/admin/forgotpassword', methods=['POST'])
def adminforgotpassword():
    cursor = None

    try:
        forgot_email = request.get_json()['email']

        if not forgot_email:
            return jsonify({
                "status": "failed",
                "message": "email required"
            }), 400

        mydb.ping(reconnect=True)
        cursor = mydb.cursor(buffered=True)

        cursor.execute(
            'select count(*) from admindata where admin_useremail=%s',
            [forgot_email]
        )

        count_email = cursor.fetchone()  # (1,) or (0,)

        if not count_email:
            return jsonify({
                "status": "failed",
                "message": "email not verified"
            }), 404

        if count_email[0] == 1:

            # reset link
            subject = 'Reset link for Admin forgot password'

            token = endata(forgot_email)
            reset_link = f"http://localhost:5173/new-password?token={token}"
            body = f"""
            Click the below link to reset your admin password:
            {reset_link}"""
            send_mail(
                to=forgot_email,
                subject=subject,
                body=body
            )

            return jsonify({
                "status": "success",
                "message": "Password reset link sent successfully!"
            }), 200

        elif count_email[0] == 0:
            return jsonify({
                "status": "failed",
                "message": "Admin not registered"
            }), 404

    except Exception as e:
        print('Admin Forgot password error', str(e))

        return jsonify({
            "status": "failed",
            "message": "error in admin forgotpassword"
        }), 500

    finally:
        if cursor:
            cursor.close()
@app.route('/newpassword/<token>', methods=['POST'])
def newpassword(token):
    cursor = None

    try:
        forgot_email = dndata(token)

        data = request.get_json()
        new_password = data.get('newpassword')

        if not new_password:
            return jsonify({
                "status": "failed",
                "message": "New password required"
            }), 400

        mydb.ping(reconnect=True)
        cursor = mydb.cursor(buffered=True)

        # Check admin email
        cursor.execute(
            'select count(*) from admindata where admin_useremail=%s',
            [forgot_email]
        )
        admin_count = cursor.fetchone()[0]

        # Check user email
        cursor.execute(
            'select count(*) from userdata where useremail=%s',
            [forgot_email]
        )
        user_count = cursor.fetchone()[0]

        hashed_password = bcrypt.generate_password_hash(
            new_password
        ).decode('utf-8')

        if admin_count == 1:
            cursor.execute(
                'update admindata set admin_userpassword=%s where admin_useremail=%s',
                [hashed_password, forgot_email]
            )

        elif user_count == 1:
            cursor.execute(
                'update userdata set userpassword=%s where useremail=%s',
                [hashed_password, forgot_email]
            )

        else:
            return jsonify({
                "status": "failed",
                "message": "Invalid email"
            }), 404

        mydb.commit()

        return jsonify({
            "status": "success",
            "message": "Password reset successfully"
        }), 200

    except Exception as e:
        mydb.rollback()
        print("New password error:", str(e))

        return jsonify({
            "status": "failed",
            "message": "Error in newpassword"
        }), 500

    finally:
        if cursor:
            cursor.close()                

if __name__=="__main__":
    app.run()