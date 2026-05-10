from flask import Flask, render_template, request
from cs50 import SQL
import random

app = Flask(__name__)

db = SQL("sqlite:///promotions.db")

@app.route("/")
def index():
    # Define categories for filtering 
    categories = ["Fuel", "Supermarkets", "Pharmacies", "Shopping", "Entertainment", "Travel", "Education", "Others"]
    
    # See if user selected a category to filter by
    selected_category = request.args.get("category")
    
    # If user selected a category, query database for promotions in that category and join with banks to get the bank name
    if selected_category:
        promotions = db.execute(
            "SELECT promotions.*, banks.name AS bank FROM promotions JOIN banks ON promotions.bank_id = banks.id WHERE category = ?",
            selected_category
        )
    # Else query database for all promotions without filtering by categories and join with banks to get the bank name
    else:
        promotions = db.execute("SELECT promotions.*, banks.name AS bank FROM promotions JOIN banks ON promotions.bank_id = banks.id")
    
    # Shuffle promotions to show different ones on top every time
    random.shuffle(promotions)
    # Render the index html and pass the values
    return render_template("index.html", promotions=promotions, categories=categories, selected_category=selected_category)