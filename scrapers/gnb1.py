import requests
from bs4 import BeautifulSoup
from cs50 import SQL

db = SQL("sqlite:///../promotions.db")

url = "https://www.beneficiosbancognb.com.py/beneficios/categorias/"

# Get bytes and use BeautifulSoup to get html
response = requests.get(url)
soup = BeautifulSoup(response.content, "html.parser")

# Mapping tags for better categorization. HTML was provided to Claude to find map tags faster.
mapping_tags = {
    "Combustible": "Fuel",
    "Supermercados": "Supermarkets",
    "Farmacias": "Pharmacies",
    "Moda": "Shopping",
    "Tiendas": "Shopping",
    "Joyería": "Shopping",
    "Entretenimiento": "Entertainment",
    "Viajes": "Travel",
}

# Define function for renaming tags
def rename_tags(tags):
    for tag in tags:
        if tag.strip() in mapping_tags:
            tag = mapping_tags[tag.strip()]
            return tag
    tag = "Others"
    return tag
    

# Initialize dictionary
promotions = []

# Use Beautiful Soup to find relevant elements for promotions
items = soup.find_all("div", class_="item")

# Loop through items found by Beautiful Soup
for item in items:
    # Find name of store
    name = item.find("h2")
    if name:
        name = name.text.strip()
    else:
        name = ""

    # Find the discount
    discount = item.find("div", class_="circulo")
    if discount:
        discount = discount.text.strip()
    else:
        discount = ""

    # Find the description
    description = item.find("p")
    if description:
        description = description.text.strip()
    else:
        description = ""

    # Initialize a dictionary to store GNB's tags
    tags = []
    # Append all tags to dictionary
    for div in item.find_all("div", style="display: none;"):
        if div.text.strip():
            tags.append(div.text.strip())
    # Use function to rename matching tag to predefined category
    category = rename_tags(tags)

    # Find the url
    link = item.find("a", class_="button")
    if link:
        url_complete = "https://beneficiosbancognb.com.py" + link["href"]
    else:
        url_complete = ""

    # Store information on dictionary
    promotions.append({
        "Name": name,
        "Discount": discount,
        "Description": description,
        "Category": category,
        "Url": url_complete
    })

# Delete information of previous promotions of GNB on the database
bank_id = 1
db.execute("DELETE FROM promotions WHERE bank_id = ?", bank_id)
# Loop through promotions dictionary and store information on the database
for promo in promotions:
    db.execute("INSERT INTO promotions (bank_id, store, discount, description, category, expiry, url) VALUES (?, ?, ?, ?, ?, ?, ?)", bank_id, promo["Name"], promo["Discount"], promo["Description"], promo["Category"], "", promo["Url"])

# Print promotions found for feedback on terminal
print(len(promotions))
