import csv
from discount import get_discount_percentage

cart = []
inventory = []

# Inventory CSV file nunchi products load cheyyadam
with open("inventory.csv", "r") as file:
    reader = csv.DictReader(file)

    for product in reader:
        product["unit_price"] = float(product["unit_price"])
        product["stock_quantity"] = int(product["stock_quantity"])

        inventory.append(product)


# Customer cart create cheyyadam
while True:
    product_name = input("Enter product name: ").strip()

    selected_product = None

    # Inventory lo product name search cheyyadam
    for product in inventory:
        if product["product_name"].lower() == product_name.lower():
            selected_product = product
            break

    # Product dorakakapothe
    if selected_product is None:
        print("Product not found. Try again.")
        continue

    quantity = int(input("Enter quantity: "))

    # Quantity validation
    if quantity <= 0:
        print("Quantity must be greater than zero.")
        continue

    if quantity > selected_product["stock_quantity"]:
        print("Not enough stock available.")
        continue

    # Product and quantity cart lo add cheyyadam
    cart.append({
        "product": selected_product,
        "quantity": quantity
    })

    print("Product added to cart!")

    another = input("Add another product? (yes/no): ")

    if another.lower() not in ["yes", "y"]:
        break


# Bill calculate cheyyadam
if len(cart) == 0:
    print("\nCart is empty. No bill to calculate.")

else:
    subtotal = 0
    total_savings = 0

    print("\nYour Bill:")
    print("-" * 50)

    for item in cart:
        product = item["product"]
        quantity = item["quantity"]

        price = product["unit_price"]
        discount_percentage = get_discount_percentage(price)

        discount_amount = price * discount_percentage / 100
        discounted_price = price - discount_amount

        original_total = price * quantity
        line_total = discounted_price * quantity
        savings = original_total - line_total

        subtotal += original_total
        total_savings += savings

        print("Product:", product["product_name"])
        print("Quantity:", quantity)
        print("Original Unit Price: Rs.", price)
        print("Discount:", discount_percentage, "%")
        print("Discounted Unit Price: Rs.", round(discounted_price, 2))
        print("Line Total: Rs.", round(line_total, 2))
        print("-" * 50)

    final_amount = subtotal - total_savings

    print("Subtotal: Rs.", round(subtotal, 2))
    print("Total Savings: Rs.", round(total_savings, 2))
    print("Final Amount to Pay: Rs.", round(final_amount, 2))