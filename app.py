from flask import Flask,request,url_for,redirect,render_template,flash,session,make_response#for flsh maintain th esecreat key
from flask_session import Session
from otp import genotp
from werkzeug.utils import secure_filename #it check the filename for security purpose #it check wheather the file consists of special char or not
import bcrypt
from cmail import send_email
from stoken import endata,dndata  
from  mysql.connector import (connection)
#mydb=connection.MYSQLConnection(user='root',host='localhost',password='Admin',db='ecommer')
from xhtml2pdf import pisa 
from io import BytesIO

import os
import razorpay
client = razorpay.Client(auth=("rzp_test_RhD85xqgyfh89M", "5f5C7wbx2A8Ms58ew8uNDTMl"))

BASE_DIR=os.path.abspath(os.path.dirname(__file__)) #it will return the base directory of the project
print(BASE_DIR)
UPLOAD_FOLDER=os.path.join(BASE_DIR,'static','uploads')
print(UPLOAD_FOLDER)
ALLOWED_EXETENSIONS={"png","jpg","jpeg","gif","webp"}
MAX_CONTENT_LENGTH=6 *1024*1024 #6 MB
os.makedirs(UPLOAD_FOLDER,exist_ok=True)#it will create the upload folder if not exists or not
mydb = connection.MySQLConnection(user='root', host='localhost', password='Admin', database='ecommer')
#object
app=Flask(__name__)
app.secret_key="code@123"
app.config['SESSION_TYPE']='filesystem'
app.config['UPLOAD_FOLDER']=UPLOAD_FOLDER #configuring upload folder config is nothing but dictionary or folder path
app.config['MAX_CONTENT_LENGTH']=MAX_CONTENT_LENGTH 
Session(app)
  
@app.route('/')
def index():
    return render_template('welcome.html')
@app.route('/home')
def home(): 
    try:
        cursore=mydb.cursor(buffered=True)
        cursore.execute('select bin_to_uuid(item_id),item_name,item_description,price,quantity,item_category,item_img ,created_at from items ')
        allitems_data=cursore.fetchall()
    except Exception as e:
        app.logger.exception(f'could fetch db items data {e}')
        flash('Could not find any items')
        return redirect(url_for('index'))
    else:
        return render_template('index.html', allitems_data=allitems_data)

@app.route('/admincreate',methods=['GET','POST'])
def admincreate():
    if request.method=='POST':
        user_name=request.form['username']
        user_email=request.form['email']
        user_password=request.form['password']
        user_address=request.form['address']
        user_agree=request.form['agree']
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select count(*) from admindata where admin_email=%s',[user_email])
            count_email=cursor.fetchone()
            cursor.close()
        except Exception as e:
            print(e)
            flash('could not store user details')
            return redirect(url_for('admincreate'))
        else:
            if count_email[0]==0:
                gotp=genotp()
                userdata={'username':user_name,'useremail':user_email,'userpassword':user_password,'useraddress':user_address,'useragree':user_agree,'generated_otp':gotp}
                subject='otp verification for Admincreate in ECOM'
                body=f'Use the given otp for admin verification {gotp}'
                send_email(to=user_email,body=body,subject=subject)
                flash('OTP has sent to given mail')
                return redirect(url_for('otpverify',signed_userdata=endata(data=userdata)))
            elif count_email[0]==1:
                flash('Email already existed')
    return render_template('admincreate.html')

@app.route('/otpverify/<signed_userdata>',methods=['GET','POST'])
def otpverify(signed_userdata):  
    if request.method=='POST':
        user_otp=request.form['otp']
        try:
            de_data=dndata(data=signed_userdata)
        except Exception as e:
            print(e)
            flash("Could not  Verify otp")
            return redirect(url_for('otpverify',signed_userdata=signed_userdata))
        else:
            if user_otp==de_data['generated_otp']:
                try:
                    bytes_password=de_data['userpassword'].encode('utf-8')
                    hash_password=bcrypt.hashpw(bytes_password,bcrypt.gensalt())
                    cursor=mydb.cursor(buffered=True)
                    cursor.execute("INSERT INTO admindata(admin_username,admin_email,admin_password,admin_address,admin_agree) VALUES (%s,%s,%s,%s,%s)",(de_data['username'],de_data['useremail'],hash_password,de_data['useraddress'],de_data['useragree']))
                    mydb.commit()   
                    cursor.close()
                except Exception as e:
                    print(e)
                    flash("Could not store user details")
                    return redirect(url_for('otpverify',signed_userdata=signed_userdata))
                else:
                    flash("user details successfully stored")
                #return "Store User Data"
                    #return 'Login'
                    return redirect(url_for('adminlogin'))  
            else:
                flash('Given OTP is incorrect try again')
    return render_template('adminotp.html')

@app.route('/adminlogin',methods=['GET','POST'])
def adminlogin():
    if request.method=='POST':
        login_useremail=request.form['email']
        login_userpassword=request.form['password']
        try:
            cursor=mydb.cursor(buffered=True) 
            cursor.execute('select count(*) from admindata where admin_email=%s',[login_useremail])
            count_email=cursor.fetchone() #(0,) or (1,) 
            cursor.close() 
        except Exception as e:
            print(e)
            flash('Could not Find user details')
            return redirect(url_for('adminlogin')) 
        else:
                if count_email[0]==1:
                    cursor=mydb.cursor(buffered=True)
                    cursor.execute('select admin_password from admindata where admin_email=%s',[login_useremail])
                    stored_password=cursor.fetchone()
                    print(stored_password)
                    if bcrypt.checkpw(login_userpassword.encode('utf-8'),stored_password[0]):
                        session['admin']=login_useremail
                    return redirect(url_for('dashboard'))
                elif count_email[0]==0:
                    flash('worn useremail pls check')
    return render_template('adminlogin.html')


    #         if count_email[0]==1:
    #             cursor=mydb.cursor(buffered=True)
    #             cursor.execute('select admin_password from admindata where admin_email=%s',[login_useremail])
    #             stored_password=cursor.fetchone() 
    #             print(stored_password[0])
    #             if bcrypt.checkpw(login_userpassword.encode('utf-8'),stored_password[0]):
    #                 return 'dashboard' 
    #         elif count_email[0]==0:
    #             flash('Wrong useremail pls check')
    # return render_template('adminlogin.html')

@app.route('/dashboard')
def dashboard():
    if session.get('admin'):
        return render_template('adminpanel.html')
    else:
        flash('pls login first')
        return redirect(url_for('adminlogin'))
def allowed_file(filename:str)->bool: 
    return "." in filename and filename.rsplit('.',1)[1].lower() in ALLOWED_EXETENSIONS #for checking file extension capital or small

@app.route('/additem',methods=['GET','POST'])
def additem():
    if session.get('admin'):
        if request.method=='POST':
            item_name=request.form['title']
            item_desc=request.form['Description']
            item_quantity=request.form['quantity']
            item_price=request.form['price']
            item_category=request.form['category']
            item_img=request.files['file']
            print(item_img)
            filename=None
            if item_img and item_img.filename:
                if not allowed_file(item_img.filename):
                    flash("File type not allowed:png,jpg,gif,webp")
                    return redirect(url_for("additem"))
                orig_secure=secure_filename(item_img.filename)
                ext=os.path.splitext(orig_secure)[1]
                print(ext,'ext')
                filename=genotp()+ext
                save_path=os.path.join(app.config["UPLOAD_FOLDER"],filename)
                try:
                    item_img.save(save_path)
                except Exception as e:
                    app.logger.exception ("Failed to save upload file")
                    falsh('Could not save image')
                    return rediret(url_for('additem'))
            #insert into db
            try:
                cursor=mydb.cursor(buffered=True)
                cursor.execute('select adminid from admindata where admin_email=%s',[session.get('admin')])
                user_id=cursor.fetchone()[0] 
                cursor.execute('insert into items(item_id,item_name,item_description,price,quantity,item_category,item_img,added_by)values(uuid_to_bin(uuid()),%s,%s,%s,%s,%s,%s,%s)',[item_name,item_desc,item_price,item_quantity,item_category,filename,user_id])

                # cursor.execute('insert into items(item_id,item_name,item_description,price,quantity,item_category,item_img_name,added_by)values(uuid_to_bin(uuid()),%s,%s,%s,%s,%s,%s,%s)',[item_name,item_desc,item_price,item_quantity,item_category,filename,user_id])
                mydb.commit()
                cursor.close()
            except Exception as e:
                app.logger.exception(f'DB insert failed{e}')
                flash('Could not add item details','error')
                if filename:
                    try:
                        os.remove(save_path)
                    except Exception:
                        flash("could not remove image")
                return redirect(url_for('additem'))
            else:
                flash(f'Item details stored successfully','Success')
                return redirect(url_for('additem'))
        return render_template('additem.html')
    else:
        flash('pls login first')
        return redirect(url_for('adminlogin'))
@app.route('/viewall_items')
def viewall_items():
    if session.get('admin'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select adminid from admindata where admin_email=%s',[session.get('admin')])
            user_id=cursor.fetchone()[0]
            cursor.execute('select bin_to_uuid(item_id),item_name,item_description,price,quantity,item_category,item_img ,created_at from items where added_by=%s',[user_id])
            allitems_data=cursor.fetchall()
            cursor.close()
        except Exception as e:
            app.logger.exception(f'could fetch db items data {e}')
            flash('Could not items')
            return redirect(url_for('dashboard'))
        else:
            return render_template('viewall_items.html',allitems_data=allitems_data)
    else:
        flash('pls login to all items view')
        return redirect(url_for('adminlogin'))
@app.route('/delete_item/<itemid>')
def delete_item(itemid):
    if session.get('admin'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select adminid from admindata where admin_email=%s',[session.get('admin')])
            user_id=cursor.fetchone()[0]
            cursor.execute('select item_img  from items where item_id=uuid_to_bin(%s) and added_by=%s',[itemid,user_id])
            img_name=cursor.fetchone()[0]
            delete_path=os.path.join(app.config["UPLOAD_FOLDER"],img_name)
            os.remove(delete_path)
            cursor.close()
        except Exception as e:
            app.logger.exception(f'could not delete filename {e}')
            flash('Could not delete filename')
            return redirect(url_for('viewall_items'))
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select adminid from admindata where admin_email=%s',[session.get('admin')])
            user_id=cursor.fetchone()[0]
            cursor.execute('delete from items where item_id=uuid_to_bin(%s)and added_by=%s',[itemid,user_id])
            mydb.commit()
            cursor.close()
        except Exception as e:
            app.logger.exception(f"could delete in DB {e}")
            flash('could delete the item')
            return redirect(url_for("viewall_items"))
        else:
            flash('item delete successfully')
            return redirect(url_for("viewall_items"))
    else:
         flash('pls login to delete item')
         return redirect(url_for('adminlogin'))
@app.route('/view_item/<itemid>')
def view_item(itemid):
    if session.get('admin'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select adminid from admindata where admin_email=%s',[session.get('admin')])
            user_id=cursor.fetchone()[0]
            cursor.execute('select bin_to_uuid(item_id),item_name,item_description,price,quantity,item_category,item_img ,created_at from items where added_by=%s and item_id=uuid_to_bin(%s)',[user_id,itemid])
            storeditem_data=cursor.fetchone()
            cursor.close()
        except Exception as e:
            app.logger.exception(f'could fetch db items data {e}')
            flash('Could not find item')
            return redirect(url_for('viewall_items'))
        else:
            return render_template('view_item.html',storeditem_data=storeditem_data)
    else:
        flash('pls login to view item')
        return redirect(url_for('adminlogin'))


@app.route('/updateitem/<itemid>',methods=['GET','POST'])
def updateitem(itemid):
    if session.get('admin'):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select adminid from admindata where admin_email=%s',[session.get('admin')])
            user_id=cursor.fetchone()[0]
            cursor.execute('select bin_to_uuid(item_id),item_name,item_description,price,quantity,item_category,item_img  ,created_at from items where added_by=%s and item_id=uuid_to_bin(%s)',[user_id,itemid])
            storeditem_data=cursor.fetchone()
            cursor.close()
        except Exception as e:
            app.logger.exception(f'colud fetch db item data {e}')
            flash('Could not find item ')
            return redirect(url_for('viewall_items'))
        else:
            if request.method=='POST':
                updateditem_name=request.form['title']
                updateditem_desc=request.form['Description']
                updateditem_quantity=request.form['quantity']
                updateditem_price=request.form['price']
                updateditem_category=request.form['category']
                updateditem_img=request.files['file']
                print(updateditem_img.filename)
                
                if updateditem_img.filename=='':
                    filename=storeditem_data[6]

                else:
                    if updateditem_img and updateditem_img.filename:
                        if not allowed_file(updateditem_img.filename):
                            flash("File type not allowed: png,jpg,gif,webp")
                            return redirect(url_for("viewall_items"))
                        orig_secure=secure_filename(updateditem_img.filename)
                        ext=os.path.splitext(orig_secure)[1] # 'anusha.txt'-->.txt
                        print(ext,'ext')
                        filename=genotp()+ext
                        save_path=os.path.join(app.config["UPLOAD_FOLDER"],filename) #C:\Users\Admin\Desktop\pfs016_ev1_ev2\ecom\static\uploads\G7uD9k.png
                        try:
                            updateditem_img.save(save_path)
                        except Exception as e:
                            app.logger.exception("Failed to save upload file")
                            flash('Could not save image')
                            return redirect(url_for('viewall_items'))
                        #removing old filedata from static/uploads
                        try:
                            print(storeditem_data[6])
                            remove_path=os.path.join(app.config["UPLOAD_FOLDER"],storeditem_data[6])
                            os.remove(remove_path)
                        except Exception as e:
                            app.logger.exception("Failed to remove old  file")
                            flash('Could not save image')
                            return redirect(url_for('viewall_items'))
                # Update into db
                try:
                    print(filename,'final ')
                    cursor=mydb.cursor(buffered=True)
                    cursor.execute('select adminid from admindata where admin_email=%s',[session.get('admin')])
                    user_id=cursor.fetchone()[0]
                    cursor.execute('update items set item_name=%s,item_description=%s,price=%s,quantity=%s,item_category=%s,item_img  =%s where item_id=uuid_to_bin(%s) and added_by=%s ',[updateditem_name,updateditem_desc,updateditem_price,updateditem_quantity,updateditem_category,filename,itemid,user_id])
                    mydb.commit()
                    cursor.close()
                except Exception as e:
                    app.logger.exception(f'DB insert failed{e}')
                    flash('COULd not update item details','error')
                    if filename:
                        try:
                            os.remove(save_path)
                        except Exception:
                            flash('could not remove image')
                            return redirect(url_for('viewall_items'))
                else:
                    flash(f'Item details updated successfully','success')
                    return redirect(url_for('updateitem',itemid=itemid))
            return render_template('updateitem.html',storeditem_data=storeditem_data)
    else:
        flash('pls login to view item')
        return redirect(url_for('adminlogin'))


@app.route('/adminupdate', methods=['GET', 'POST'])
def adminupdate():
    if session.get('admin'):
        try:
            cursor = mydb.cursor(buffered=True)
            cursor.execute('select admin_username, admin_address, admin_phone, profile_pic from admindata where admin_email=%s', [session.get('admin')])
            admindata = cursor.fetchone()
            cursor.close()
        except Exception as e:
            app.logger.exception('Db error')
            print(e)
            flash('Could not fetch admin details')
            return redirect(url_for('dashboard'))
        else:
            if request.method == 'POST':
                updated_adminusername = request.form['adminname']
                updated_adminaddress = request.form['address']
                updated_adminphone = request.form['ph_no']
                updated_profilepic = request.files['file']

                
                if updated_profilepic.filename == '':
                    filename = admindata[3]
                else:
                    if updated_profilepic and updated_profilepic.filename:
                        if not allowed_file(updated_profilepic.filename):
                            flash("File type not allowed: png, jpg, gif, webp")
                            return redirect(url_for("adminupdate"))
                        orig_secure = secure_filename(updated_profilepic.filename)
                        ext = os.path.splitext(orig_secure)[1]
                        filename = genotp() + ext
                        save_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
                        try:
                            updated_profilepic.save(save_path)
                        except Exception as e:
                            app.logger.exception("Failed to save upload file")
                            flash('Could not save image')
                            return redirect(url_for('dashboard'))
                        
                        '''try:
                            print(admin_data[3])
                            remove_path=os.path.join(app.config["UPLOAD_FOLDER"],admin_data[3])
                            os.remove(remove_path)
                        except Exception as e:
                            app.logger.exception("Failed to remove old  file")
                            flash('Could not save image')
                            return redirect(url_for('dashboard'))'''

                
                try:
                    cursor = mydb.cursor(buffered=True)
                    cursor.execute('update admindata set admin_username=%s, admin_address=%s, admin_phone=%s, profile_pic=%s where admin_email=%s',
                                   [updated_adminusername, updated_adminaddress, updated_adminphone, filename, session.get('admin')])
                    mydb.commit()
                    cursor.close()
                except Exception as e:
                    app.logger.exception(f'DB update failed {e}')
                    flash('Could not update admin details', 'error')
                    if filename:
                        try:
                            os.remove(save_path)
                        except Exception:
                            flash('Could not remove image')
                    return redirect(url_for('dashboard'))
                else:
                    flash('Admin details updated successfully', 'success')
                    return redirect(url_for('adminupdate'))

            return render_template('adminupdate.html', admin_data=admindata)
    else:
        flash('Please login first')
        return redirect(url_for('adminlogin'))

@app.route('/adminlogout')
def adminlogout():
    if session.get('admin'):
        session.pop('admin')
        return redirect(url_for('adminlogin'))
    else:
        flash('pls login first to logout')
        return redirect(url_for('adminlogin'))  




        
@app.route('/addcart/<itemid>')
def addcart(itemid):
    if session.get('user'):
        print(session)
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute("select bin_to_uuid(item_id),item_name,item_description ,price,quantity,item_category ,item_img,created_at from items where item_id=uuid_to_bin(%s)",[itemid])
            item_data=cursor.fetchone() 
        except Exception as e:
            app.logger.exception(f'could not fetch items data:{e}')
            flash("could not fetch items from database",'error')
            return redirect(url_for('home'))
        else:
            if itemid not in session[session.get('user')]:
                session[session.get('user')][itemid]=[item_data[1],item_data[3],1,item_data[5],item_data[6]]
                session.modified=True
                print(session)
                flash(f'item added to cart {item_data[1][0:20]}')
                return redirect(url_for('home'))
            else:
                session[session.get('user')][itemid][2]+=1
                session.modified=True
                print(session)
                return redirect(url_for('home'))
    else:
        flash('pls login frist')
        return redirect(url_for('userlogin'))


@app.route('/userlogout')
def userlogout():
    if session.get('user'):
        session.get('user')
        return redirect(url_for('userlogin'))
    else:
        flash('pls login first to logout')
        return redirect(url_For('userlogin'))


@app.route('/viewcart')
def viewcart():
    if session.get('user'):
        if "single_buy" in session:
            session.pop("single_buy")
            session.modified=True
        items=session[session.get('user')]
        print(items)
        items_total =0 
        items_for_display=[]

        for itemid, data in items. items():
            name = data[0]
            price = float(data[1])
            qty = int(data[2])
            img = data[4] if len(data) > 3 else None
            category = data[3] if len(data) > 4 else None 

            subtotal = price * qty
            items_total += subtotal 

            items_for_display.append({
                'id': itemid,
                'name': name,
                'price': price,
                'qty': qty,
                'subtotal': subtotal,
                'img': img,
                'category': category,
            })
        delivery = 40 
        tax = round(items_total * 0.05, 2) 
        grand_total = items_total + delivery + tax 
        return render_template('cart.html',items=items,delivery=delivery,tax=tax,grand_total=grand_total,items_total=items_total)

    else:
        flash('pls login frist ti view cart items')
        return redirect(url_for('userlogin'))

@app.route('/usercreate',methods=['GET','POST'])
def usercreate():
    if request.method=='POST':
        user_name=request.form['name']
        user_email=request.form['email']
        user_password=request.form['password']
        user_address=request.form['address']
        # user_phone=request.form['phone_no']
        # user_phno=request.form['phno'] 
        user_phno = request.form['phone_no']

        user_gender=request.form['usergender']
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select count(*) from userdata where useremail=%s',[user_email])
            count_email=cursor.fetchone()
            cursor.close()
        except Exception as e:
            print(e)
            flash('could not store user details')
            return redirect(url_for('usercreate'))
        else:
            if count_email[0]==0:
                gotp=genotp()
                userdata={'username':user_name,'useremail':user_email,'userpassword':user_password,'useraddress':user_address,'usergender':user_gender,'userphno':user_phno,'generated_otp':gotp}
                subject='otp verification for Usercreate in ECOMMER'
                body=f'Use the given otp for user verification {gotp}'
                send_email(to=user_email,body=body,subject=subject)
                flash('OTP has sent to given mail')
                return redirect(url_for('userotpverify',signed_userdata=endata(data=userdata)))
            elif count_email[0]==1:
                flash('Email already existed')
    return render_template('usersignup.html')


@app.route('/userotpverify/<signed_userdata>',methods=['GET','POST'])
def userotpverify(signed_userdata):  
    if request.method=='POST':
        user_otp=request.form['otp']
        try:
            de_data=dndata(data=signed_userdata)
        except Exception as e:
            print(e)
            flash("Could not  Verify otp")
            return redirect(url_for('userotpverify',signed_userdata=signed_userdata))
        else:
            if user_otp==de_data['generated_otp']:
                try:
                    bytes_password=de_data['userpassword'].encode('utf-8')
                    hash_password=bcrypt.hashpw(bytes_password,bcrypt.gensalt())
                    cursor=mydb.cursor(buffered=True)
                    cursor.execute("INSERT INTO userdata(userid,username,useremail,userpassword,useraddress,usergender, user_phno) VALUES (%s,%s,%s,%s,%s,%s,%s)",[genotp(),de_data['username'],de_data['useremail'],hash_password,de_data['useraddress'],de_data['usergender'],de_data['userphno']])
                    mydb.commit()   
                    cursor.close()
                except Exception as e:
                    print(e)
                    flash("Could not store user details")
                    return redirect(url_for('otpverify',signed_userdata=signed_userdata))
                else:
                    flash("user details successfully stored")
                #return "Store User Data"
                    #return 'Login'
                    return redirect(url_for('adminlogin'))  
            else:
                flash('Given OTP is incorrect try again')
    return render_template('adminotp.html')

# @app.route('/userlogin', methods=['GET','POST'])
# def userlogin():
#     if request.method=='POST':
#         login_useremail = request.form['email']
#         login_userpassword = request.form['password']

#         try:
#             cursor = mydb.cursor(buffered=True)
#             cursor.execute('select count(*) from userdata where useremail=%s',[login_useremail])
#             count_email = cursor.fetchone()
#             cursor.close()
#         except Exception as e:
#             flash('Could not Find user details')
#             return redirect(url_for('userlogin'))

#         if count_email[0] == 1:
#             cursor = mydb.cursor(buffered=True)
#             cursor.execute('select user_password from userdata where useremail=%s',[login_useremail])
#             stored_password = cursor.fetchone()
            
#             if bcrypt.checkpw(login_userpassword.encode('utf-8'), stored_password[0]):
#                 session['user'] = login_useremail
                
#                 if 'cart' not in session:
#                     session['cart'] = {}

#                 session.modified = True
#                 return redirect(url_for('home'))

#         flash('wrong useremail or password')
    
#     return render_template('userlogin.html')

@app.route('/userlogin',methods=['GET','POST'])
def userlogin():
    if request.method == 'POST':
        login_useremail = request.form['email']
        login_userpassword = request.form['password']
        try:
            cursor = mydb.cursor(buffered=True)
            cursor.execute('select count(*) from userdata where useremail=%s',[login_useremail])
            count_email = cursor.fetchone() #(0,) / (1,)
            cursor.close()
        except Exception as e:
            print(e)
            flash('could not store user details')
            return redirect(url_for('userlogin'))
        else:
            if count_email[0] == 1:
                cursor = mydb.cursor(buffered=True)
                cursor.execute('select userpassword from userdata where useremail=%s',[login_useremail])
                stored_password = cursor.fetchone()
                print(stored_password[0])
                if bcrypt.checkpw(login_userpassword.encode('utf-8'),stored_password[0]):
                    session['user'] = login_useremail
                    if not session.get(login_useremail):
                        session[session.get('user')] = {}
                    return redirect(url_for('home'))
            elif count_email[0] == 0:
                flash('wrong useremail pls check once')
    return render_template('userlogin.html')

# @app.route('/userlogin',methods=['GET','POST'])
# def userlogin():
#     if request.method == 'POST':
#         login_useremail = request.form['email']
#         login_userpassword = request.form['password']
#         try:
#             cursor = mydb.cursor(buffered=True)
#             cursor.execute('select count(*) from userdata where useremail=%s',[login_useremail])
#             count_email = cursor.fetchone() #(0,) / (1,)
#             cursor.close()
#         except Exception as e:
#             print(e)
#             flash('could not store user details')
#             return redirect(url_for('userlogin'))
#         else:
#             if count_email[0] == 1:
#                 cursor = mydb.cursor(buffered=True)
#                 cursor.execute('select userpassword from userdata where useremail=%s',[login_useremail])
#                 stored_password = cursor.fetchone()
#                 print(stored_password[0])
#                 if bcrypt.checkpw(login_userpassword.encode('utf-8'),stored_password[0]):
#                     session['user'] = login_useremail
#                     if not session.get(login_useremail):
#                         session[session.get('user')] = {}
#                     return redirect(url_for('home'))
#             elif count_email[0] == 0:
#                 flash('wrong useremail pls check once')
#     return render_template('userlogin.html')

# @app.route('/userlogin',methods=['GET','POST'])
# def userlogin(): 
#     if request.method=='POST':
#         login_useremail=request.form['email']
#         login_userpassword=request.form['password']
#         try:
#             cursor=mydb.cursor(buffered=True) 
#             cursor.execute('select count(*) from userdata where useremail=%s',[login_useremail])
#             count_email=cursor.fetchone() #(0,) or (1,) 
#             cursor.close() 
#         except Exception as e:
#             print(e)
#             flash('Could not Find user details')
#             return redirect(url_for('userlogin')) 
#         else:
#                 if count_email[0]==1:
#                     cursor=mydb.cursor(buffered=True)
#                     cursor.execute('select user_password from userdata where useremail=%s',[login_useremail])
#                     stored_password=cursor.fetchone()
#                     print(stored_password)
#                     if bcrypt.checkpw(login_userpassword.encode('utf-8'),stored_password[0]):
#                         session['admin']=login_useremail
#                         if not session.get[login_useremail]:
#                             session[session.get('user')]={}
#                     return redirect(url_for('home'))
#                 elif count_email[0]==0:
#                     flash('wrong useremail pls check')
#     return render_template('userlogin.html')

@app.route('/pay_cart', methods=['GET','POST'])
def pay_cart(): 
    if not session.get('user'):
        flash('pls login first')        
        return redirect(url_for('userlogin')) 
    try:
        cart = session[session.get('user'),{}]

        if 'single_buy' in session:
            cart=session['single_buy']

        if not cart:
            flash('Your cart is empty')
            return redirect(url_for('home'))

        items_total =0 
        items_for_display=[]

        
        
        for itemid, data in cart.items():
            name = data[0]
            price = float(data[1])
            qty = int(data[2])
            img = data[4] if len(data) > 3 else None
            category = data[3] if len(data) > 4 else None 

            subtotal = price * qty
            items_total += subtotal 

            items_for_display.append({
                'id': itemid,
                'name': name,
                'price': price,
                'qty': qty,
                'subtotal': subtotal,
                'img': img,
                'category': category,
            })
        delivery = 40 
        tax = round(items_total * 0.05, 2) 

        grand_total = items_total + delivery + tax 
        razorpay_amount = int(grand_total * 100) #converting into paise 

        #creating order in razorpay
        order = client.order.create({
            "amount": razorpay_amount,
            "currency": "INR",
            "receipt": f"receipt_cart_{session['user']}", 
            "payment_capture": "1"
        })

        print("Created cart order:", order) 

        return render_template(
            "pay.html",
            order=order,
            cart_items=items_for_display,
            items_total=items_total,
            delivery=delivery,
            tax=tax,
            # grand_total=grand_total
            grand_total=grand_total,
        )

    except Exception as e:
        app.logger.exception(f'payment error: {e}')
        flash('Could not start payment')
        return redirect(url_for("home")) 

# @app.route('/success_cart', methods=['POST'])
# def success_cart():
#     try:
#         payment_id = request.form['razorpay_payment_id']
#         order_id = request.form['razorpay_order_id']
#         signature = request.form['razorpay_signature']
#         amount = request.form['grand_total']

#         #verify payment signature

#         params_dict = {
#             'razorpay_order_id': order_id,
#             'razorpay_payment_id': payment_id,
#             'razorpay_signature': signature
#         }

#         # Verify the payment signature
#         try:
#             client.utility.verify_payment_signature(params_dict)
#         except Exception as e: 
#             print(e)
#             flash('Payment failed')
#             return redirect(url_for('home'))  

#         #Clear cart after successful payment
#         cart =session.get(session.get('user'))

#         if not cart:
#             flash('Your cart is empty')
#             return redirect(url_for('home'))
#         items_total =sum(float(v[1]) * int(v[2]) for v in cart.values())

#         #Delivery + Tax (your values)


#         delivery = 40 
#         tax = round(items_total * 0.05, 2) 

#         grand_total = items_total + delivery + tax 
        

#         #--------- save order in orders table -------------
#         try:
#             cursor=mydb.cursor(buffered=True)
#             cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
#             user=cursor.fetchone()[0]
#             cursor.execute('insert into orders(order_id,payment_id, user,total_amount,delivery,tax,grand_total) values(%s,%s,%s,%s,%s,%s,%s)',[order_id,payment_id,user,items_total,delivery,tax,grand_total])
#             mydb.commit() 
#             order_table_id=cursor.lastrowid 

#             insert_item='''insert into order_items(order_id,itemid,item_name,price,quantity,subtotal,category) values(%s,uuid_to_bin(%s),%s,%s,%s,%s,%s)'''

#             for itemid, data in cart.items():
#                 name = data[0]
#                 price = float(data[1])
#                 qty = int(data[2])
#                 img = data[4] if len(data) > 3 else None
#                 category = data[3] if len(data) > 4 else None 
#                 subtotal = price * qty
#                 cursor.execute(insert_item, [order_table_id, itemid, name, price, qty, subtotal, category])
#             mydb.commit()
#             cursor.close()
#         except Exception as e:
#             app.logger.exception(f'Error order storage {e}')
#             flash('Could not store order details')
#             return redirect(url_for('pay_cart'))

#         #clear cart after successful payment
#         session[session.get('user')] = {}    

#         flash('Payment Successfull')
#         return redirect(url_for('home')) 

#     except Exception as e:
#         app.logger.exception(f'Payment verification failed')
#         flash("Payment Failed!")
#         return redirect(url_for('home'))


@app.route('/success_cart', methods=['POST'])
def success_cart():
    try:
        payment_id = request.form['razorpay_payment_id']
        order_id = request.form['razorpay_order_id']
        signature = request.form['razorpay_signature']
        amount = request.form['grand_total']

        # Verify payment signature
        params_dict = {
            'razorpay_order_id': order_id,
            'razorpay_payment_id': payment_id,
            'razorpay_signature': signature
        }
        try:
            client.utility.verify_payment_signature(params_dict)
        except Exception as e:
            print(e)
            flash('payment failed')
            return redirect(url_for('home'))
        cart = session.get(session.get('user'), {})  
        # cart = { item_id : [name, price, qty, img, category] }

        if 'single_buy' in session:
            cart=session['single_buy']

        if not cart:
            flash("Your cart is empty")
            return redirect(url_for("home"))

        items_total = sum(float(v[1]) * int(v[2]) for v in cart.values())

        # Delivery + Tax (your values)
        delivery = 40
        tax = round(items_total * 0.05, 2)

        grand_total = items_total + delivery + tax
       
      
        #--------- save order in orders table-------
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
            user=cursor.fetchone()[0]
            cursor.execute('insert into orders(order_id,payment_id,user,total_amount,delivery,tax,grand_total) values(%s,%s,%s,%s,%s,%s,%s)',[order_id,payment_id,user,items_total,delivery,tax,grand_total])
            order_table_id=cursor.lastrowid

            insert_item='''insert into order_items(orders_id,itemid,item_name,item_price,quantity,subtotal,category,img_name) values(%s,uuid_to_bin(%s),%s,%s,%s,%s,%s,%s)'''
            for itemid, data in cart.items():
                name = data[0]
                price = float(data[1])
                qty = int(data[2])
                img = data[4] if len(data) > 3 else None
                category = data[3] if len(data) > 4 else None
                subtotal = price * qty
                cursor.execute(insert_item,[order_table_id,itemid,name,price,qty,subtotal,category,img])
            mydb.commit()
            cursor.close()
        except Exception as e:
            app.logger.exception(f'Error order storage {e}')
            flash('could not store order details')
            return redirect(url_for('pay_cart'))

        # Clear cart after successful payment
        session[session.get('user')] = {}

        #............... Remove temp single item data...
        if 'single_buy' in session:
            session.pop('single_buy') 

        flash("Payment Successful!")
        return redirect(url_for("home"))

    except Exception as e:
        app.logger.exception("Payment verification failed")
        flash("Payment Failed!")
        return redirect(url_for("home"))


@app.route('/remove_cart/<itemid>')
def remove_cart(itemid):
    if session.get('user'):
        session[session.get('user')].pop(itemid)
        session.modified=True 
        flash('item removed from cart')
        return redirect(url_for('viewcart')) 
        # try:
        #     del session[session.get('user')][itemid]
        #     session.modified=True
        #     flash('item removed from cart')
        #     return redirect(url_for('viewcart'))
        # except Exception as e:
        #     app.logger.exception(f'could not remove item from cart: {e}')
        #     flash('Could not remove item from cart')
        #     return redirect(url_for('viewcart'))
    else:
        flash('pls login frist to remove item from cart')
        return redirect(url_for('userlogin'))

@app.route('/update_cart/<itemid>', methods=['POST'])
def update_cart(itemid):
    if session.get('user'):
        cart_qty=int(request.form['quantity'])
        if itemid in session[session.get('user')]:
            session[session.get('user')][itemid][2]=cart_qty 
            session.modified=True 
            print(session)
            flash(f'item quantity updated to cart')
            return redirect(url_for('viewcart')) 
        else:
            flash('item not in cart')
            return redirect(url_for('viewcart'))
    else:
        flash('Please login first to update cart')
        return redirect(url_for('userlogin'))


# @app.route('/myorders')
# def myorders():
#     if not session.get('user'):
#         flash('Please login first')
#         return redirect(url_for('userlogin')) 
#     try:
#         cursor=mydb.cursor(buffered=True)
#         cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
#         user=cursor.fetchone()[0]
#     except Exception as e:
#         app.logger.exception("Could not find user details")
#         flash("Could find user")
#         return redirect(url_for('home'))
#     else:
#         if user:
#             cursor.execute('select * from orders where user=%s order by created_at desc',[user])
#             order_data=cursor.fetchall()
#             cursor.close()
#             return render_template('myorders.html', order_data=order_data)
#         else:
#             flash('user not found')
#             return redirect(url_for('home'))
        

# @app.route('/myorders_orderdetails/<order_id>')
# def myorders_orderdetails(order_id):
#     if not session.get('user'):
#         flash('Please login first')
#         return redirect(url_for('userlogin')) 
#     try:
#         cursor=mydb.cursor(buffered=True)
#         cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
#         user=cursor.fetchone()[0]
#     except Exception as e:
#         app.logger.exception("Could not find user details")
#         flash("Could find user")
#         return redirect(url_for('home'))
#     else:
#         if user:
#             cursor.execute('select * from orders where user=%s order by created_at desc',[user,ordid])
#             order_data=cursor.fetchall()
#             cursor.execute('select * from order_items where orders_id=%s',[ordid])
#             order_items_data=cursor.fetchall()
#             cursor.close()
#             return render_template('order_details.html', order_data=order_data, order_items_data=order_items_data)
#         else:
#             flash('user not found')
#             return redirect(url_for('home'))


# @app.route('/myorders')
# def myorders():
#     if not session.get('user'):
#         flash("Please login first")
#         return redirect(url_for("userlogin"))
#     try:
#         cursor=mydb.cursor(buffered=True)
#         cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
#         user=cursor.fetchone()[0]
#     except Exception as e:
#         app.logger.exception("could not find user details")
#         flash('could find user')
#         return redirect(url_for('home'))
#     else:
#         if user:
            # cursor.execute('select * from orders where user=%s andorder by created_at desc',[user])
            # order_data=cursor.fetchall()
            # cursor.close()
            # return render_template('myorders.html',order_data=order_data)
#             cursor.execute('select * from orders where user=%s and id=%s order by created_at desc',[user,ordid])
#             order_data=cursor.fetchoone()
#             cursor.close()
#             return render_template('myorders.html',order_data=order_data)
#         else:
#             flash('user not found')
#             return redirect(url_for('home'))
# @app.route('/myorders_details')
# def myorder_details():
#     if not session.get('user'):
#         flash("Please login first")
#         return redirect(url_for("userlogin"))
#     try:
#         cursor=mydb.cursor(buffered=True)
#         cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
#         user=cursor.fetchone()[0]
#     except Exception as e:
#         app.logger.exception("could not find user details")
#         flash('could find user')
#         return redirect('home')
#     else:
#         if user:
#             cursor.execute('select * from orders where user=%s and id=%s order by created_at desc',[user,ord_id])
#             order_data=cursor.fetchone()
#             cursor.execute('select * from order_items where order_id=%s',[ord_id])
#             order_itemsdata=cursor.fetchall()
#             cursor.close()
#             return render_template('order_details.html',order_data=order_data,orders_itemsdata=orders_itemsdata)
#         else:
#             flash('user not found')
#             return redirect(url_for('home'))

@app.route('/myorders')
def myorders():
    if not session.get('user'):
        flash("Please login first")
        return redirect(url_for("userlogin"))
    try:
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
        user=cursor.fetchone()[0]
    except Exception as e:
        app.logger.exception("Could not find user details")
        flash('Could find user ')
        return redirect(url_for('home'))
    else:
        if user:
            cursor.execute('select * from orders where user=%s order by created_at desc',[user])
            order_data=cursor.fetchall()
            cursor.close()
            return render_template('myorders.html',order_data=order_data)
        else:
            flash('user not found')
            return redirect(url_for('home'))
@app.route('/myorders_details/<ordid>')
def myorders_details(ordid):
    if not session.get('user'):
        flash("Please login first")
        return redirect(url_for("userlogin"))
    try:
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
        user=cursor.fetchone()[0]
    except Exception as e:
        app.logger.exception("Could not find user details")
        flash('Could find user ')
        return redirect(url_for('home'))
    else:
        if user:
            cursor.execute('select * from orders where user=%s and id=%s order by created_at desc',[user,ordid])
            order_data=cursor.fetchone()
            cursor.execute('select id,orders_id,bin_to_uuid(itemid),item_name,item_price,quantity,subtotal,category,img_name from order_items where orders_id=%s',[ordid])
            orders_itemsdata=cursor.fetchall()            
            cursor.close()
            return render_template('order_details.html',order_data=order_data,orders_itemsdata=orders_itemsdata)
        else:
            flash('user not found')
            return redirect(url_for('home'))
                    
@app.route('/get_invoice/<int:ord_id>')
def get_invoice(ord_id):
    if not session.get('user'):
        flash("Please login first")
        return redirect(url_for("userlogin"))
    try:
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
        user=cursor.fetchone()[0]
    except Exception as e:
        app.logger.exception("could not find user details")
        flash('could find user')
        return redirect('home')
    else:
        if user:
            cursor.execute('select * from orders where user=%s and id=%s order by created_at desc',[user,ord_id])
            order_data=cursor.fetchone()
            cursor.execute('select * from order_items where order_id=%s',[ord_id])
            order_itemsdata=cursor.fetchall()
            cursor.close()
            return render_template('invoice.html',order_data=order_data,orders_itemdata=orders_itemsdata)
            #generate pdf 
            pdf=BytesIO()
            pisa_status=pisa.CreatePDF(rendered, dest=pdf) 
            if pisa_status.err:
                return "Error generating  pdf"
            response=make_response(pdf.getvalue()) 
            response.headers['Content-Type']='application/pdf' 
            response.headers['Content-Disposition']=f'attachment; filename=invoice_order_{ord_id}.pdf'
            return response  

@app.route('/desc_item/<itemid>')
def desc_item(itemid):    
    if session.get('user'):
        try:
            cursor=mydb.cursor(buffered=True)
            
            cursor.execute('select bin_to_uuid(item_id),item_name,item_description,price,quantity,item_category,item_img ,created_at from items where added_by=%s and item_id=uuid_to_bin(%s)',[itemid])
            storeditem_data=cursor.fetchone()
            cursor.close()
        except Exception as e:
            app.logger.exception(f'could fetch db items data {e}')
            flash('Could not find item')
            return redirect(url_for('home'))
        else:
            return render_template('desc.html',storeditem_data=storeditem_data)
    else:
        flash('pls login to view item')
        return redirect(url_for('adminlogin'))

@app.route('/addreview/<itemid>', methods=['GET','POST'])
def addreview(itemid):
    if session.get('user'):
        return render_template('addreview.html')
        if request.method=='POST':
            item_rating=request.form['rating']
            item_review_text=request.form['review_text'] 
            try:
                cursor=mydb.cursor(buffered=True)
                cursor.execute('select userid from userdata where useremail=%s',[session.get('user')])
                user=cursor.fetchone()[0]
                cursor.execute('insert into reviews(rating,review_text,itemid,added_by) values(%s,%s,uuid_to_bin(%s),%s)',[item_rating,item_review_text,itemid,user])
                mydb.commit()
                cursor.close()
            except Exception as e:
                app.logger.exception(f'could not store review data {e}')
                flash('Could not add item review')
                return redirect(url_for('home'))
            else:
                flash('Review added successfully')
                return redirect(url_for('desc_item',itemid=itemid))
        return render_template('addreview.html')
    else:
        flash('pls login to give review')
        return redirect(url_for('userlogin'))

@app.route('/search',methods=['GET','POST'])
def search():
    search_data=request.form['query'] #'python' 
    strg=['A-Za-z0-9']
    pattern=re.compile(f'^{strg}',re.IGNORECASE)
    if pattern.match(search_data):
        try:
            cursor=mydb.cursor(buffered=True)
            cursor.execute('select bin_to_uuid(iteam_id), item_name, item_description, price,quantity,item_category, item_img,created_at from items,create_at from items where item_name like %s or item_description like %s or price like %s or item_category like %s',['%'+search_data+'%','%'+search_data+'%','%'+search_data+'%','%' + search_data])
            sitem_data=cursor.fetchall()
            cursor.close() 
        except Exception as e:
            print(e)
            flash('Could not fetch notes details')
            return redirect(url_for('home'))
        else:
            return render_template('dashboard.html',categoryitems_data=sitem_data)
    else:
        flash('Invalid search data')
        return redirect(url_for('home'))

@app.route('/buy_now',methods=['POST'])
def buy_now():
    if session.get('user'):
        itemid=request.form['itemid']
        print(session)
        try:
            cursor=mydb.cursor('select bin_to_uuid(item_id),item_name,item_description,price,quantity,item_category,item_img,created_at from items where item_id=uuid_to_bin(%s)',[itemid])
            item_data=cursor.fetchone()
        except Exception as e:
            app.logger.exception(f'Coluld fetch db item data {e}')
            flash('Could not find item')
            return redirect(url_for('home'))
        else:
            session['single_buy']={itemid:[item_data[1],item_data[3],1,item_data[5],item_data[6]]}
            session.modified=True
            print(session)
            return redirect(url_for('pay_single'))
    else:
        flash('Pls login first')
        return redirect(url_for('userlogin'))



if __name__=='__main__':
    app.run(debug=True,use_reloader=True)