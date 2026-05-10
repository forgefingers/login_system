from bson.objectid import ObjectId
from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi
from flask import Flask, render_template, request, redirect, flash, session
from dotenv import load_dotenv
import os
import random
from passlib.hash import sha256_crypt
load_dotenv()
uri = os.getenv("MONGO_URI")
client = MongoClient(uri, server_api=ServerApi('1'))
app=Flask('loginsystem')
app.config['SECRET_KEY']=os.getenv('SECRET_KEY')
db=client.login_system
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/signup', methods=["POST"])
def signup():
    first=request.form["first"]
    last=request.form["last"]
    email=request.form["email"]
    password=sha256_crypt.hash(request.form["password"])
    user=db.users.find_one({"email":email})
    if user:
        flash("Email already exists!")
        return redirect('/')
    else:
        db.users.insert_one({"first":first, "last":last, "email":email, "password":password})
        flash("Signup Successful!")
        return redirect('/')

@app.route('/login', methods=["POST"])
def login():
    email=request.form["email"]
    password=request.form["password"]
    user=db.users.find_one({"email":email})
    if user:
        if sha256_crypt.verify(password, user["password"]):
            session['email']=email
            name=db.users.find_one({"email":email})
            session['first']=name['first']
            return redirect('/main')
        else:
            flash("Incorrect Password!")
            return redirect('/')
    else:
        flash("User not found!")
        return redirect('/')

@app.route('/main', methods=['GET', 'POST'])
def main():
    if 'email' not in session:
        flash("Not logged in!")
        return redirect('/')
    else:
        if request.method=='POST':
            if 'logout' in request.form:
                return redirect('/')
        return render_template('main.html')
app.run(debug=True)