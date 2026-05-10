# Scraper developed with assistance from Claude (Anthropic)
# Used as a learning tool for pdfplumber and PDF parsing concepts
import pdfplumber
import requests
import io
import logging
import re
from cs50 import SQL

logging.getLogger("pdfminer").setLevel(logging.WARNING)

db = SQL("sqlite:///../promotions.db")

url = "https://www.bancobasa.com.py/storage/app/media/pdf/bases-condiciones/tarjetas-institucionales/byc%20mayo%20destacados%20y%20vencidas/catalogo-mayo-2026-basa.pdf"

# Mapping to categorize better
mapping_tags = {
    "Florerías": "Others",
    "Peluquerías": "Others",
    "Perfumerías": "Others",
    "Restaurantes": "Others",
    "Supermercados": "Supermarkets",
    "Farmacias": "Pharmacies",
    "Tiendas": "Shopping",
    "Boutiques": "Shopping",
    "Deportes": "Shopping",
    "Zapaterías": "Shopping",
    "Electrodomésticos": "Shopping",
    "Electrónica": "Shopping",
    "Tecnología": "Shopping",
    "Mueblerías": "Shopping",
    "Decoración": "Shopping",
    "Combustible": "Fuel",
    "Viajes": "Travel",
    "Hoteles": "Travel",
    "Educación": "Education",
    "Entretenimiento": "Entertainment",
    "Bienestar": "Pharmacies",
    "Automóviles": "Others",
    "Joyerías": "Shopping",
    "Jugueterías": "Shopping",
    "Mascotas": "Others",
    "Hogar": "Shopping",
    "Servicios": "Others",
}

# Download and open PDF from URL
response = requests.get(url)
pdf_bytes = io.BytesIO(response.content)

# Dictionary to store promotions
promotions = []
current_category = "Others"
current_discount = ""

with pdfplumber.open(pdf_bytes) as pdf:
    for page in pdf.pages[1:]:  # Skip page 1 (cover)
        text = page.extract_text()
        if not text:
            continue

        for line in text.split("\n"):
            line = line.strip()
            if not line:
                continue

            # Detect category
            is_category = False
            for cat in mapping_tags:
                if line.startswith(cat):
                    current_category = mapping_tags[cat]
                    is_category = True
                    break

            if is_category:
                continue

            # Detect discount
            elif re.search(r'\d+%', line) and "ahorro" in line.lower():
                current_discount = line

            # Detect store name
            elif (
                line[0].isupper()
                and "del" in line or "todos" in line.lower() or "+" in line
                and not any(x in line.lower() for x in ["hasta", "semana", "catálogo", "beneficios", "con tarjetas"])
            ):
                store = line.split("+")[0].split(" del ")[0].strip()
                if len(store) > 2:
                    promotions.append({
                        "Store": store,
                        "Discount": current_discount,
                        "Category": current_category,
                    })

# Clean database of all of Basa's previous promotions
db.execute("DELETE FROM promotions WHERE bank_id = ?", 3)

# Loop through scraped promotions and upload to database
for promotion in promotions:
    db.execute(
        "INSERT INTO promotions (bank_id, store, discount, description, category, expiry, url) VALUES (?, ?, ?, ?, ?, ?, ?)",
        3, promotion["Store"], promotion["Discount"], "", promotion["Category"], "", url
    )

# Print scraped promotions for feedback
print(f"\nTotal promotions found: {len(promotions)}")