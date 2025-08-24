from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import os
import PyPDF2
import pandas as pd

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
INVOICE_FOLDER = os.path.join(UPLOAD_FOLDER, 'invoices')
CATALOG_FOLDER = os.path.join(UPLOAD_FOLDER, 'catalogs')

os.makedirs(INVOICE_FOLDER, exist_ok=True)
os.makedirs(CATALOG_FOLDER, exist_ok=True)

app.config['INVOICE_FOLDER'] = INVOICE_FOLDER
app.config['CATALOG_FOLDER'] = CATALOG_FOLDER

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///brands.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Define Brand model
class Brand(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    model = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)

with app.app_context():
    db.create_all()

@app.route('/')
def home():
    invoice_files = os.listdir(app.config['INVOICE_FOLDER'])
    return render_template('index.html', invoice_files=invoice_files)

@app.route('/invoices')
def invoices():
    invoice_files = os.listdir(app.config['INVOICE_FOLDER'])
    return render_template('invoices.html', invoice_files=invoice_files)

@app.route('/products')
def products():
    products = Brand.query.all()
    return render_template('products.html', products=products)

@app.route('/add_product')
def add_product():
    # Implement logic to manage products
    return render_template('manage_products.html')

@app.route('/comparison')
def comparison():
    invoice_files = os.listdir(app.config['INVOICE_FOLDER'])
    return render_template('comparison.html', invoice_files=invoice_files)

@app.route('/upload', methods=['POST'])
def upload_file():
    invoice = request.files.get('invoice', None)
    catalog = request.files.get('catalog', None)

    if invoice and invoice.filename != '':
        invoice_path = os.path.join(app.config['INVOICE_FOLDER'], invoice.filename)
        invoice.save(invoice_path)
    
    if catalog and catalog.filename != '':
        catalog_path = os.path.join(app.config['CATALOG_FOLDER'], catalog.filename)
        catalog.save(catalog_path)
    
    return jsonify(success=True)

@app.route('/parse', methods=['POST'])
def parse_file():
    filename = request.json.get('filename')
    file_path = os.path.join(app.config['INVOICE_FOLDER'], filename)
    parsed_content = parse_invoice(file_path)
    return jsonify(content=parsed_content)

def parse_invoice(file_path):
    content = ""
    if file_path.endswith('.pdf'):
        with open(file_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                content += page.extract_text()
    elif file_path.endswith(('.xls', '.xlsx')):
        data = pd.read_excel(file_path)
        content = data.to_string()
    return content

@app.route('/add_brand', methods=['GET', 'POST'])
def add_brand():
    if request.method == 'POST':
        brand_name = request.form['brand_name']
        model = request.form['model']
        price = request.form['price']
        
        new_brand = Brand(name=brand_name, model=model, price=price)
        db.session.add(new_brand)
        db.session.commit()
        
        return redirect(url_for('list_brands'))
    
    return render_template('add_brand.html')

@app.route('/list_brands')
def list_brands():
    brands = Brand.query.all()
    return render_template('list_brands.html', brands=brands)

if __name__ == '__main__':
    app.run(debug=True)