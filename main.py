
import csv
import json
import os
from datetime import datetime

CSV_FILE = "products.csv"
INVENTORY_FILE = "inventory.json"
TRANSACTIONS_FILE = "transactions.json"


def load_inventory():
    if os.path.exists(INVENTORY_FILE):
        with open(INVENTORY_FILE, "r") as file:
            return json.load(file)

    products = []

    try:
        with open(CSV_FILE, "r") as file:
            reader = csv.DictReader(file)

            for row in reader:
                products.append({
                    "product_id": row["product_id"],
                    "product_name": row["product_name"],
                    "price": float(row["price"]),
                    "stock": int(row["stock"])
                })

    except FileNotFoundError:
        print("Products file not found.")

    return products


def load_transactions():
    if os.path.exists(TRANSACTIONS_FILE):
        try:
            with open(TRANSACTIONS_FILE, "r") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            print("Error loading transactions.")

    return []


def save_data(products, transactions):
    with open(INVENTORY_FILE, "w") as file:
        json.dump(products, file, indent=4)

    with open(TRANSACTIONS_FILE, "w") as file:
        json.dump(transactions, file, indent=4)


def display_products(products):
    print("\n========== AVAILABLE PRODUCTS ==========")
    print(f"{'ID':<10}{'Product':<20}{'Price':<12}{'Stock'}")

    for p in products:
        print(f"{p['product_id']:<10}{p['product_name']:<20}₱{p['price']:<11,.2f}{p['stock']}")


def calculate_discount(total):
    if total >= 10000:
        return 0.15
    elif total >= 5000:
        return 0.10
    elif total >= 2000:
        return 0.05
    return 0


def process_purchase(products, transactions):
    cart = []

    try:
        while True:
            display_products(products)

            product_id = input("\nEnter Product ID (DONE to finish): ").upper()

            if product_id == "DONE":
                break

            product = next(
                (p for p in products if p["product_id"] == product_id),
                None
            )

            if product is None:
                print("Invalid Product ID.")
                continue

            quantity = int(input("Enter quantity: "))

            if quantity <= 0 or quantity > product["stock"]:
                print("Invalid quantity or insufficient stock.")
                continue

            item = next(
                (i for i in cart if i["product_id"] == product_id),
                None
            )

            if item:
                if item["quantity"] + quantity > product["stock"]:
                    print("Insufficient stock.")
                    continue

                item["quantity"] += quantity
                item["subtotal"] = item["quantity"] * product["price"]

            else:
                cart.append({
                    "product_id": product_id,
                    "product_name": product["product_name"],
                    "price": product["price"],
                    "quantity": quantity,
                    "subtotal": product["price"] * quantity
                })

            print("Product added to cart!")

        if not cart:
            print("No products purchased.")
            return

        total = sum(item["subtotal"] for item in cart)
        discount_rate = calculate_discount(total)
        discount = total * discount_rate
        final_total = total - discount

        for item in cart:
            for p in products:
                if p["product_id"] == item["product_id"]:
                    p["stock"] -= item["quantity"]

        transaction = {
            "transaction_id": "TRX-" + datetime.now().strftime("%Y%m%d%H%M%S"),
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "items": cart,
            "total": total,
            "discount_rate": discount_rate,
            "discount_amount": discount,
            "final_total": final_total
        }

        transactions.append(transaction)
        save_data(products, transactions)

        generate_receipt(transaction)

    except ValueError:
        print("Invalid input. Please try again.")


def generate_receipt(transaction):
    print("\n========== STORE RECEIPT ==========")
    print("Transaction ID:", transaction["transaction_id"])
    print("Date:", transaction["date"])

    for item in transaction["items"]:
        print(
            item["product_name"],
            "x", item["quantity"],
            "=", f"₱{item['subtotal']:,.2f}"
        )

    print("-----------------------------------")
    print(f"Total: ₱{transaction['total']:,.2f}")
    print(f"Discount: ₱{transaction['discount_amount']:,.2f}")
    print(f"FINAL TOTAL: ₱{transaction['final_total']:,.2f}")
    print("===================================")
    print("Thank you for shopping!")


def restock_product(products):
    product_id = input("Enter Product ID: ").upper()

    product = next(
        (p for p in products if p["product_id"] == product_id),
        None
    )

    if product is None:
        print("Product not found.")
        return

    try:
        quantity = int(input("Enter quantity to add: "))

        if quantity <= 0:
            print("Quantity must be greater than zero.")
            return

        product["stock"] += quantity

        with open(INVENTORY_FILE, "w") as file:
            json.dump(products, file, indent=4)

        print("Stock successfully updated!")
        print("New stock:", product["stock"])

    except ValueError:
        print("Invalid quantity.")


def sales_summary(transactions):
    if not transactions:
        print("No sales recorded.")
        return

    total_sales = sum(t["final_total"] for t in transactions)
    total_discount = sum(t["discount_amount"] for t in transactions)

    print("\n========== SALES SUMMARY ==========")
    print("Total Transactions:", len(transactions))
    print(f"Total Revenue: ₱{total_sales:,.2f}")
    print(f"Total Discounts: ₱{total_discount:,.2f}")

    product_sales = {}

    for t in transactions:
        for item in t["items"]:
            name = item["product_name"]

            if name not in product_sales:
                product_sales[name] = 0

            product_sales[name] += item["quantity"]

    print("\n========== PRODUCTS SOLD ==========")

    for name, quantity in product_sales.items():
        print(name, "- Quantity Sold:", quantity)


def main():
    products = load_inventory()
    transactions = load_transactions()

    while True:
        print("\n===== COMPUTER ACCESSORIES STORE =====")
        print("[1] Display Products")
        print("[2] Purchase Products")
        print("[3] Restock Products")
        print("[4] Sales Summary")
        print("[5] Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            display_products(products)

        elif choice == "2":
            process_purchase(products, transactions)

        elif choice == "3":
            restock_product(products)

        elif choice == "4":
            sales_summary(transactions)

        elif choice == "5":
            print("Thank you for using the system!")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
