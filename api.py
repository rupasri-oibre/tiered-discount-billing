
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import csv
from pathlib import Path

app = FastAPI()

# Inventory CSV file location
CSV_FILE = Path(__file__).parent / "inventory.csv"

# Product input format
class Product(BaseModel):
    product_id: int
    product_name: str
    unit_price: float
    stock_quantity: int


# Read products from CSV
def read_products():
    with open(CSV_FILE, "r", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)


# Write products into CSV
def write_products(products):
    fieldnames = [
        "product_id",
        "product_name",
        "unit_price",
        "stock_quantity"
    ]

    with open(CSV_FILE, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(products)


# CREATE - Add a new product
@app.post("/products")
def create_product(product: Product):
    products = read_products()

    for item in products:
        if int(item["product_id"]) == product.product_id:
            raise HTTPException(status_code=400, detail="Product ID already exists")

    new_product = product.model_dump()
    products.append(new_product)
    write_products(products)

    return {
        "message": "Product created successfully",
        "product": new_product
    }


# READ - Get all products
@app.get("/products")
def get_products():
    products = read_products()

    return {
        "message": "Products fetched successfully",
        "products": products
    }


# UPDATE - Update an existing product
@app.put("/products/{product_id}")
def update_product(product_id: int, product: Product):
    products = read_products()

    for item in products:
        if int(item["product_id"]) == product_id:
            if product.product_id != product_id:
                raise HTTPException(status_code=400, detail="Product ID cannot be changed")

            updated_product = product.model_dump()
            products[products.index(item)] = updated_product
            write_products(products)

            return {
                "message": "Product updated successfully",
                "product": updated_product
            }

    raise HTTPException(status_code=404, detail="Product not found")


# DELETE - Delete an existing product
@app.delete("/products/{product_id}")
def delete_product(product_id: int):
    products = read_products()

    for item in products:
        if int(item["product_id"]) == product_id:
            products.remove(item)
            write_products(products)

            return {
                "message": "Product deleted successfully",
                "deleted_product": item
            }

    raise HTTPException(status_code=404, detail="Product not found")
