from flask import Flask,render_template,request,redirect,session,url_for,flash
import hashlib
from datetime import datetime
import os
import json

app=Flask(__name__)
app.secret_key='supersecretkey'

USER_FILE='users.json'
OREDERS_FILE='orders.json'
MENU_FILE='menu.json'

with open(MENU_FILE) as f:
    menu=json.load(f)

def load_users():
    if not os.path.exists(USER_FILE):
        return []
    try:
        with open(USER_FILE) as f:
            data=json.load(f)
            if isinstance(data,list):
                return data
            else:
                return[]
    except:
        return []
    
         
    
def save_order(order):
    if not os.path.exists(OREDERS_FILE):
        orders=[]
    else:
        with open(OREDERS_FILE) as f:
            orders=json.load(f)
    orders.append(order)
    with open(OREDERS_FILE,'w') as f:
        json.dump(orders,f,indent=4)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()



@app.route("/",methods=['GET','POST'])
def register():
    if request.method=="POST":
        name=request.form['name']
        email=request.form['email']
        password=request.form['password']

        if len(name)<3 or name.isnumeric():
            flash("Name must be atleast 3 character and not numeric")
            return redirect(url_for('register'))
        if len(password)<6:
            flash("password should be atleast 6 digit")
            return redirect(url_for('register'))
        
        users=load_users()
        hashed_pw=hash_password(password)

        user = next((u for u in users if isinstance(u, dict) and u['email'] == email), None)
        user_exists=any(isinstance(u,dict) and u.get('email')==email for u in users)


        if user_exists:
            flash("Email already registered. Please login.")
            return redirect(url_for('login'))
        
        users.append({
            'email': email,
            'name': name,
            'password': hashed_pw
        })

        with open(USER_FILE, 'w') as f:
            json.dump(users, f, indent=4)

        session['email'] = email
        session['name'] = name
        return redirect(url_for('menu_page'))

    return render_template('register.html')


@app.route("/login",methods=['GET','POST'])
def login():
    if request.method=='POST':
        email=request.form['email']
        name=request.form['name']
        password=request.form['password']


        users=load_users()
        hashed_pw=hash_password(password)

        user = next((u for u in users if isinstance(u, dict) and u['email'] == email), None)
        if user and user['password'] == hashed_pw:
            session['email'] = email
            session['name'] = user['name']
            return redirect(url_for('menu_page'))
        else:
            flash("Invalid credentials. Please try again.")
            return redirect(url_for('login'))

    return render_template('login.html')
            

@app.route("/menu")
def menu_page():
    if 'email' not in session:
        return redirect(url_for('login'))
    menu_images = {
    "Pizza": "pizza.jpg",
    "Burger": "burger.jpg",
    "Pasta": "pasta.jpg",
    "Grilled Chicken": "grilled_chicken.jpg",
    "Briyani": "briyani.jpg",
    "coffee": "coffee.jpg",
    "Bread": "bread.jpg",
    "Spring Roll": "spring_roll.jpg",
    "Jalebi": "jalebi.jpg"
   }

    return render_template('menu.html',menu=menu, menu_images=menu_images,name=session.get('name'))

def get_item_price(item_name):
    for category_items in menu.values():
        if item_name in category_items:
            return category_items[item_name]
    return None

@app.route('/order/<item>')
def order(item):
    if 'email' not in session:
        return redirect(url_for('login'))
    
    price=get_item_price(item)
    if price is None:
        flash("item does not exist in menu")
        redirect(url_for('menu.html'))

    order_info={
        'email':session['email'],
        'item':item,
        'price':price,
        
    }
    save_order(order_info)
    return render_template('confirmation.html',item=item,price=price)

@app.route("/logout")
def logout():
    session.pop('email',None)
    session.pop('name',None)
    return redirect(url_for('login'))

def load_orders():
    try:
        with open('orders.json') as f:
            return json.load(f)
    except:
        return []
    


    
@app.route('/order')
def order_item():
    if 'email' not in session:
        return redirect('/')
    
    item = request.args.get('item')
    if not item:
        return "No item specified"
    
    price=get_item_price(item)
    if price is None:
        flash("item does not exist in menu")
        redirect(url_for('menu.html'))

    order_info={
        'email':session['email'],
        'item':item,
        'price':price,
    }
    save_order(order_info)
    return render_template('confirmation.html', item=item,price=price)

@app.route("/orders")
def orders_page():
    if 'email' not in session:
        return redirect("/")
    all_orders=load_orders()

    user_orders=[o for o in all_orders if o['email']==session['email']]

    total_bill=sum(o.get('price',0) for o in user_orders)
    return render_template('orders.html',orders=user_orders,total_bill=total_bill)




if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)