import requests
from bs4 import BeautifulSoup
from cs50 import SQL

db = SQL("sqlite:///../promotions.db")

url = "https://www.interfisa.com.py/beneficios"

# Get bytes from html and use BeautifulSoup to get html
response = requests.get(url)
soup = BeautifulSoup(response.content, "html.parser")

# Mapping to categorize better. HTML was provided to Claude to find mapping tags faster
mapping_tags = {
    "PROMOS ESPECIALES": "Others",
    "TIENDAS DE MODA": "Shopping",
    "SOMMIERS": "Shopping",
    "GASTRONOMIA": "Others",
    "ELECTRONICA": "Shopping",
    "SUPERMERCADOS": "Supermarkets",
    "SHOPPINGS Y TIENDAS": "Shopping",
    "HOTEL": "Travel",
    "AUTOMOTRICES": "Others",
    "ENTRETENIMIENTO": "Entertainment",
    "SALUD Y BIENESTAR": "Pharmacies",
    "OPTICA": "Shopping",
    "EDUCACION": "Education",
    "AGENCIAS DE VIAJES": "Travel",
    "ADELANTO DE EFECTIVO": "Others",
    "PAGO DE IMPUESTOS MUNICIPALES": "Others",
    "FERRETERIAS": "Shopping",
    "ESTACIONES DE SERVICIO": "Fuel",
    "CLUB SOCIAL": "Entertainment",
    "VETERINARIA": "Others",
    "JUGUETERIAS": "Shopping",
    "LIBRERIAS": "Shopping",
    "SERVICIOS": "Others",
}

# Find all relevant items
items = soup.find_all(["div", "h1"])

# Dictionary to store promotions
promotions = []
current_category = "Others"

# Loop through items to find and store information on promotions
for item in items:
    current_section = item.get("class", [])
    # Check if it is a section title to update category
    if "banner-con-titulo" in current_section:
        current_section = item.get_text().strip().upper()
        current_section = " ".join(current_section.split())
        current_category = mapping_tags.get(current_section, "Others")

    # Else check if it is a promotion card
    elif "cards-con-modal-item" in current_section:
        # Find name of the promotion
        name = item.find("p", class_="text-uppercase")
        if name:
            name = name.text.strip()
        else:
            name = ""

        # Find description and discount, they are the same in this case
        paragraphs_found = item.find_all("p", class_="fw-bold")
        if paragraphs_found:
            discount = paragraphs_found[1].text.strip()
        else:
            discount = ""

        # Find url
        link = item.find("a")
        if link:
            url_complete = link["href"]
        else:
            url_complete = ""

        # Store information on dictionary
        promotions.append({
            "Name": name,
            "Discount": discount,
            "Description": discount,
            "Category": current_category,
            "Url": url_complete
        })

# Delete information of previous promotions from Interfisa
bank_id = 2
db.execute("DELETE FROM promotions WHERE bank_id = ?", bank_id)

# Store information of promotions on database
for promo in promotions:
    db.execute("INSERT INTO promotions (bank_id, store, discount, description, category, expiry, url) VALUES (?, ?, ?, ?, ?, ?, ?)", bank_id, promo["Name"], promo["Discount"], promo["Description"], promo["Category"], "", promo["Url"])

# Print on terminal number of promotions found for feedback
print(len(promotions))