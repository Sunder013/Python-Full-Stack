from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask,request,render_template,redirect,url_for,flash,session,send_file
from flask_session import Session
from flask import send_file
from io import BytesIO
from otp import genotp
import flask_excel as excel
from datetime import datetime,timedelta
from mysql.connector import (connection)
import os
from io import BytesIO
mydb=connection.MySQLConnection(user=os.environ['DB_USER'],host=os.getenv('DB_HOST','localhost'),password=os.environ['DB_PASSWORD'],db=os.environ['DB_NAME'])

from cmail import send_mail
app=Flask(__name__)
excel.init_excel(app)
app.config['SESSION_TYPE']='filesystem'
app.secret_key=os.environ['FLASK_SECRET_KEY']
Session(app)
@app.route('/',methods=['GET'])
def home():
    return render_template("welcome.html")
@app.route('/register',methods=['GET','POST'])
def register():
    print(request.method)
    if request.method=='POST':
        username=request.form.get('name')
        useremail=request.form.get('email')
        userpassword=generate_password_hash(request.form['password'])
        useraddress=request.form.get('address')
        #duplicate validation
        server_otp=genotp()
        otp_expiry_time=datetime.now()+timedelta(minutes=5)
        #email automation
        subject='Use the OTP for SNM Verification'
        body=f'Use OTP :{server_otp}'
        send_mail(to=useremail,subject=subject,body=body)
        try:
            cursor=mydb.cursor()
            #validate user
            cursor.execute('select otp,otp_expiry_time,account_status from user where useremail=%s',[useremail])
            user_storeddata=cursor.fetchone() #('O6sM1o','2026-11-30 10:33:32',inactive) or ()
            if user_storeddata:
                if user_storeddata[2]=='active':
                    flash('User already existed')
                    return redirect(url_for('login'))
                if user_storeddata[2]=='inactive' and user_storeddata[1]<datetime.now():
                    cursor.execute('update user set otp=%s,otp_expiry_time=%s,usename=%s,userpassword=%s,useraddress=%s where useremail=%s',[server_otp,otp_expiry_time,username,userpassword,useraddress,useremail])
                    mydb.commit()
                    flash('New OTP has been sent to given mail')
                    return redirect(url_for('otpverify',useremail=useremail))
                if user_storeddata[2]=='inactive' and user_storeddata[1]> datetime.now():
                    otp_time=user_storeddata[1]
                    flash(f'OTP need to verify within {otp_time} pls check email')
                    return redirect(url_for('otpverify',useremail=useremail))
            else: 
                cursor.execute('insert into user(usename,useremail,userpassword,useraddress,otp,otp_expiry_time,account_status) values(%s,%s,%s,%s,%s,%s,%s)',[username,useremail,userpassword,useraddress,server_otp,otp_expiry_time,'inactive'])
                mydb.commit()
                flash('OTP has been sent to given mail')
                return redirect(url_for('otpverify',useremail=useremail))
                cursor.close()
        except Exception as e:
            print('insert error ',str(e))
            return 'could save register details'
    return render_template("register.html")
@app.route('/otpverify/<useremail>',methods=['GET','POST'])
def otpverify(useremail):
    if request.method=='POST':
        userotp=request.form['otp']
        user_otp_time=datetime.now()
        try:
            mydb.ping(reconnect=True)
            cursor=mydb.cursor()
            cursor.execute('select otp,otp_expiry_time,account_status from user where useremail=%s',[useremail])
            registered_data=cursor.fetchone()
            print(registered_data[1])
            if registered_data:
                if registered_data[2]=='active':
                    flash('User already verified pls login')
                    return redirect(url_for('login'))
                if (registered_data[2]=='inactive') and (registered_data[1]>=user_otp_time):
                    print('hello')
                    if registered_data[0]==userotp:
                        cursor.execute('update user set otp=null,otp_expiry_time=null,account_status=%s where useremail=%s',['active',useremail])
                        mydb.commit()
                        flash('user verified successfully')
                        return redirect(url_for('login'))
                    else:
                        flash(f'Invalid otp pls check within {registered_data[1]}')
                        return redirect(url_for('otpverify',useremail=useremail))
                else:
                    flash('otp expiried')
                    return redirect(url_for('otpverify',useremail=useremail))
            else:
                flash('user not found')
                return redirect(url_for('otpverify',useremail=useremail))
        except Exception as e:
            print('Error in otp verify',str(e))
            flash('could not verify otp')
            return redirect(url_for('otpverify',useremail=useremail))
    return render_template('otp.html')
@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        login_useremail=request.form['email']
        login_userpassword=request.form['password']
        try:
            mydb.ping(reconnect=True)
            cursor=mydb.cursor()
            cursor.execute('select userpassword,account_status from user where useremail=%s',[login_useremail])
            stored_data=cursor.fetchone()
            if stored_data:
                if stored_data[1]=='active':
                    #password validation
                    if check_password_hash(stored_data[0],login_userpassword):
                        session['user']=login_useremail
                        flash('User login successfull')
                        return redirect(url_for('dashboard'))
                    else:
                        flash('invalid password')
                        return redirect(url_for('login'))
                if stored_data[1]=='inactive':
                    flash('user not verified')
                    return redirect(url_for('register'))
            else:
                flash('user not registered')
                return redirect(url_for('register'))
        except Exception as e:
            print('Error in login',str(e))
            flash('could not verify login')
            return redirect(url_for('login'))
    return render_template('login.html')
@app.route('/dashboard',methods=['GET'])
def dashboard():
    if not session.get('user'):
        return redirect(url_for('login'))
    query = request.args.get('q', '').strip()
    notes, files = [], []
    if query:
        mydb.ping(reconnect=True)
        cursor = mydb.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT notesid, title FROM notes
                WHERE added_by=(SELECT userid FROM user WHERE useremail=%s)
                AND (INSTR(title, %s) OR INSTR(description, %s))
                ORDER BY created_at DESC
            """, (session['user'], query, query))
            notes = cursor.fetchall()
            cursor.execute("""
                SELECT filesid, filename FROM files
                WHERE added_by=(SELECT userid FROM user WHERE useremail=%s)
                AND INSTR(filename, %s) ORDER BY created_at DESC
            """, (session['user'], query))
            files = cursor.fetchall()
        finally:
            cursor.close()
    return render_template('dashboard.html', query=query, notes=notes, files=files)
@app.route('/logout',methods=['GET'])
def logout():
    if session.get('user'):
        session.pop('user')
        flash('logout successfull')
        return redirect(url_for('login'))
    else:
        flash('pls login to logout')
        return redirect(url_for('login'))
@app.route('/addnotes',methods=['GET','POST'])
def addnotes():
    if not session.get('user'):
        flash('pls login first')
        return redirect(url_for('login'))
    if request.method=='POST':
        title=request.form['title']
        desc=request.form['description']
        useremail=session.get('user')
        try:
            mydb.ping(reconnect=True)
            cursor=mydb.cursor(buffered=True)
            cursor.execute('insert into notes(title,description,added_by) values(%s,%s,(select userid from user where useremail=%s))',[title,desc,useremail])
            mydb.commit()
        except Exception as e:
            print(str(e))
            flash('could add notes',str(e))
            return redirect(url_for('addnotes'))
        else:
            flash('notes added successfully')
            return redirect(url_for('addnotes'))
        finally:
            if cursor:
                cursor.close()
    return render_template('addnotes.html')

@app.route('/viewnotes')
def viewnotes():
    if not session.get('user'):
        flash('Please login first')
        return redirect(url_for('login'))

    cursor = mydb.cursor(dictionary=True)

    cursor.execute("""
        SELECT notes.notesid, notes.title,
               notes.description, notes.created_at AS date
        FROM notes
        JOIN user ON notes.added_by = user.userid
        WHERE user.useremail = %s
    """, [session.get('user')])

    data = cursor.fetchall()
    cursor.close()

    return render_template('viewnotes.html', notes=data)

@app.route('/viewnote/<int:notesid>', methods=['GET'])
def view(notesid):
    if not session.get('user'):
        flash('Please login first')
        return redirect(url_for('login'))

    cursor = mydb.cursor(dictionary=True)

    cursor.execute("""
        SELECT notes.notesid, notes.title,
               notes.description, notes.created_at
        FROM notes
        JOIN user ON notes.added_by = user.userid
        WHERE user.useremail = %s
        AND notes.notesid = %s
    """, [session.get('user'), notesid])

    data = cursor.fetchone()
    cursor.close()

    if not data:
        flash('Note not found')
        return redirect(url_for('viewnotes'))

    return render_template('view.html', notes=data)

@app.route('/deletenotes/<int:notesid>',methods=['POST'])
def deletenotes(notesid):
    cursor=None
    if not session.get('user'):
        flash('pls login to delete notes')
        return redirect(url_for('login'))
    try:
        mydb.ping(reconnect=True)
        cursor=mydb.cursor(buffered=True)
        cursor.execute('delete from notes where added_by=(select userid from user where useremail=%s) and notesid=%s',[session.get('user'),notesid])
        mydb.commit()
    except Exception as e:
        print(e)
        flash('Could not delete notes')
        return redirect(url_for('viewnotes'))
    else:
        flash(f'Notes deleted successfully {notesid}')
        return redirect(url_for('viewnotes'))
    finally:
        if cursor:
            cursor.close()

@app.route('/updatenotes/<int:notesid>', methods=['GET','POST'])
def updatenotes(notesid):
    if not session.get('user'):
        return redirect(url_for('login'))
    mydb.ping(reconnect=True)
    cursor = mydb.cursor(dictionary=True)
    try:
        owner = (notesid, session['user'])
        cursor.execute("""SELECT title, description FROM notes WHERE notesid=%s
            AND added_by=(SELECT userid FROM user WHERE useremail=%s)""", owner)
        note = cursor.fetchone()
        if not note:
            flash('Note not found')
            return redirect(url_for('viewnotes'))
        if request.method == 'POST':
            cursor.execute("""UPDATE notes SET title=%s, description=%s WHERE notesid=%s
                AND added_by=(SELECT userid FROM user WHERE useremail=%s)""",
                (request.form['title'], request.form['description'], *owner))
            mydb.commit()
            flash('Note updated')
            return redirect(url_for('viewnotes'))
        return render_template('addnotes.html', note=note)
    finally:
        cursor.close()

@app.post('/deletefile/<int:filesid>')
def deletefile(filesid):
    if not session.get('user'):
        return redirect(url_for('login'))
    mydb.ping(reconnect=True)
    cursor = mydb.cursor()
    try:
        cursor.execute("""DELETE FROM files WHERE filesid=%s
            AND added_by=(SELECT userid FROM user WHERE useremail=%s)""",
            (filesid, session['user']))
        mydb.commit()
        flash('File deleted' if cursor.rowcount else 'File not found')
    finally:
        cursor.close()
    return redirect(url_for('viewfiles'))

@app.route('/uploadfile',methods=['GET','POST'])
def uploadfile():
    if not session.get('user'):
        flash("pls login to uploadfile")
        return redirect(url_for('login'))
    if request.method=='POST':
        try:
            filedata=request.files.get('Filedata')
            fdata=filedata.read()
            fname=filedata.filename
            mydb.ping(reconnect=True)
            cursor=mydb.cursor(buffered=True)
            cursor.execute('insert into files(filename,filedata,added_by) values(%s,%s,(select userid from user where useremail=%s))',[fname,fdata,session.get('user')])
            mydb.commit()
        except Exception as e:
            print(e)
            flash('Could not save file')
            return redirect(url_for('uploadfile'))
        else:
            flash('File uploaded successfully')
            return redirect(url_for('uploadfile'))
    return render_template('uploadfile.html')

@app.route('/viewfiles')
def viewfiles():

    if not session.get('user'):
        flash('Please login first')
        return redirect(url_for('login'))

    cursor = mydb.cursor(dictionary=True)

    cursor.execute("""
        SELECT filesid, filename, created_at
        FROM files
        WHERE added_by = (
            SELECT userid
            FROM user
            WHERE useremail = %s
        )
    """, [session.get('user')])

    data = cursor.fetchall()
    cursor.close()

    return render_template('viewfiles.html', files=data)


@app.route('/downloadfile/<int:filesid>')
def downloadfile(filesid):

    if not session.get('user'):
        flash('Please login first')
        return redirect(url_for('login'))

    cursor = mydb.cursor(dictionary=True)

    cursor.execute("""
        SELECT filename, filedata
        FROM files
        WHERE filesid = %s
        AND added_by = (
            SELECT userid
            FROM user
            WHERE useremail = %s
        )
    """, (filesid, session.get('user')))

    data = cursor.fetchone()
    cursor.close()

    if data is None:
        flash('File not found')
        return redirect(url_for('viewfiles'))

    return send_file(
        BytesIO(data['filedata']),
        as_attachment=True,
        download_name=data['filename']
    )

@app.route('/viewfile/<fileid>',methods=['GET'])
def viewfile(fileid):
    if not session.get('user'):
        flash('pls login to view file')
        return redirect(url_for('login'))
    try:
        mydb.ping(reconnect=True)
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select * from files where filesid=%s and added_by=(select userid from user where useremail=%s)',[fileid,session.get('user')])
        file_data=cursor.fetchone()
        pass
        #ext=os.path.splitext(file_data[1])[1]
        #print(ext,'extension of the file')
        #fname=genotp()+ext
        #f=open(fname,'wb)
        #f.write(file_data[2])
        #f.close()
        farray_data=BytesIO(file_data[2])
    except Exception as e:
        print(e)
        flash('Could not view the file')
        return redirect(url_for('viewfiles'))
    else:
        return send_file(farray_data,as_attachment=True,download_name=file_data[1])

@app.route('/getexcel',methods=['GET'])
def getexcel():
    if not session.get('user'):
        flash('pls login to getexcel')
        return redirect(url_for('login'))
    cursor = None
    try:
        mydb.ping(reconnect=True)
        cursor=mydb.cursor(buffered=True)
        cursor.execute('select notesid, title, description, created_at from notes where added_by=(select userid from user where useremail=%s)',[session.get('user')])
        notes_data=cursor.fetchall()#[()]

    except Exception as e:
        print(str(e))
        flash('could not fetch all notes')
        return redirect(url_for('dashboard'))
    else:
        columns=['Notes ID','Title','Description','Created At']
        array_data=[list(i) for i in notes_data]
        array_data.insert(0,columns)
        # Keep formula-like note text literal in Excel.
        for row in array_data[1:]:
            for index in (1, 2):
                if isinstance(row[index], str) and row[index].startswith('='):
                    row[index] = "'" + row[index]
        return excel.make_response_from_array(array_data,'xlsx',file_name='notes')
    finally:
        if cursor is not None:
            cursor.close()

if __name__=="__main__":
    app.run(debug=False)