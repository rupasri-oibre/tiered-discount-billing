
import os
import psycopg

from psycopg.rows import dict_row
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

# Load database password from .env
load_dotenv()

app = FastAPI()


# PostgreSQL database connection
def get_db_connection():
    return psycopg.connect(
        host="localhost",
        port=5432,
        dbname="inventory_db",
        user="postgres",
        password=os.getenv("DB_PASSWORD")
    )


# Model for creating a product
class ProductCreate(BaseModel):
    product_id: int
    product_name: str
    price: float = Field(ge=0)
    stock: int = Field(ge=0)


# Model for updating selected product fields
class ProductUpdate(BaseModel):
    product_name: str | None = None
    price: float | None = Field(default=None, ge=0)
    stock: int | None = Field(default=None, ge=0)


# Home API
@app.get("/")
def home():
    return {"message": "Inventory API is running"}


# GET API - Fetch all products
@app.get("/products")
def get_products():
    conn = get_db_connection()

    try:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                "SELECT * FROM products ORDER BY product_id"
            )
            products = cur.fetchall()

        return products

    finally:
        conn.close()


# POST API - Add a new product
@app.post("/products", status_code=201)
def create_product(product: ProductCreate):
    conn = get_db_connection()

    try:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                INSERT INTO products
                (product_id, product_name, price, stock)
                VALUES (%s, %s, %s, %s)
                RETURNING *
                """,
                (
                    product.product_id,
                    product.product_name,
                    product.price,
                    product.stock
                )
            )

            new_product = cur.fetchone()

        conn.commit()
        return new_product

    except psycopg.errors.UniqueViolation:
        conn.rollback()
        raise HTTPException(
            status_code=409,
            detail="Product ID already exists"
        )

    finally:
        conn.close()


# PUT API - Update complete product details
@app.put("/products/{product_id}")
def update_product(product_id: int, product: ProductCreate):
    conn = get_db_connection()

    try:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                UPDATE products
                SET product_name = %s,
                    price = %s,
                    stock = %s
                WHERE product_id = %s
                RETURNING *
                """,
                (
                    product.product_name,
                    product.price,
                    product.stock,
                    product_id
                )
            )

            updated_product = cur.fetchone()

        conn.commit()

        if updated_product is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        return updated_product

    finally:
        conn.close()


# PATCH API - Update selected product fields
@app.patch("/products/{product_id}")
def modify_product(product_id: int, product: ProductUpdate):
    updates = product.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="Provide at least one field to update"
        )

    conn = get_db_connection()

    try:
        with conn.cursor(row_factory=dict_row) as cur:
            set_clause = ", ".join(
                f"{field} = %s" for field in updates
            )

            values = list(updates.values())
            values.append(product_id)

            cur.execute(
                f"""
                UPDATE products
                SET {set_clause}
                WHERE product_id = %s
                RETURNING *
                """,
                values
            )

            updated_product = cur.fetchone()

        conn.commit()

        if updated_product is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        return updated_product

    finally:
        conn.close()


# DELETE API - Delete a product
@app.delete("/products/{product_id}")
def delete_product(product_id: int):
    conn = get_db_connection()

    try:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                DELETE FROM products
                WHERE product_id = %s
                RETURNING *
                """,
                (product_id,)
            )

            deleted_product = cur.fetchone()

        conn.commit()

        if deleted_product is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        return {
            "message": "Product deleted successfully",
            "deleted_product": deleted_product
        }

    finally:
        conn.close()
