import datetime

#  Product Class 
class Product:
    def __init__(self, name, price, quantity):
        self.name = name.lower()
        self.price = price
        self.quantity = quantity

    def display_info(self):
        print(f"Product Name : {self.name.capitalize()}")
        print(f"Price        : {self.price}")
        print(f"Quantity     : {self.quantity}")

    def update_stock(self, qty):
        if self.quantity + qty < 0:
            print("Error: Stock cannot be negative!")
            return False
        self.quantity += qty
        print("Stock updated successfully!")
        print("New Quantity:", self.quantity)
        return True


# Inventory Class 
class Inventory:
    def __init__(self):
        self.products = []
        self.load_from_file()

    # ADD PRODUCT 
    def add_product(self, product):
        # Check duplicate
        for p in self.products:
            if p.name == product.name:
                print("Product already exists! Updating stock instead.")
                p.update_stock(product.quantity)
                self.save_to_file()
                return

        self.products.append(product)

        with open("products.txt", "a") as file:
            file.write(f"{product.name},{product.price},{product.quantity}\n")

        print("Product added successfully!")

    #  UPDATE PRODUCT 
    def update_product(self, name, qty):
        name = name.lower()
        for product in self.products:
            if product.name == name:
                if product.update_stock(qty):
                    self.save_to_file()
                return
        print("Product not found!")

    #  DELETE PRODUCT 
    def delete_product(self, name):
        name = name.lower()
        for product in self.products:
            if product.name == name:
                self.products.remove(product)
                self.save_to_file()
                print("Product deleted successfully!")
                return
        print("Product not found!")

    #  SEARCH PRODUCT 
    def search_product(self, name):
        name = name.lower()
        for product in self.products:
            if product.name == name:
                print("\nProduct Found:")
                product.display_info()
                return
        print("Product not found!")

    #  VIEW INVENTORY 
    def view_inventory(self):
        if not self.products:
            print("Inventory is empty!")
            return

        print("\n===== INVENTORY =====")
        for product in self.products:
            print("-------------------")
            product.display_info()

    #  TOTAL VALUE 
    def total_value(self):
        total = sum(p.price * p.quantity for p in self.products)
        print("Total Inventory Value:", total)

    #  SAVE FILE 
    def save_to_file(self):
        with open("products.txt", "w") as file:
            for product in self.products:
                file.write(f"{product.name},{product.price},{product.quantity}\n")

        print("Data saved at:", datetime.datetime.now())

    #  LOAD FILE 
    def load_from_file(self):
        try:
            with open("products.txt", "r") as file:
                for line in file:
                    try:
                        name, price, quantity = line.strip().split(",")
                        product = Product(name, float(price), int(quantity))
                        self.products.append(product)
                    except:
                        print("Skipping invalid line in file.")

        except FileNotFoundError:
            print("No previous data found. Starting fresh.")

    #  BACKUP FILE 
    def backup_file(self):
        try:
            with open("products.txt", "r") as original:
                data = original.read()

            with open("backup.txt", "w") as backup:
                backup.write(data)

            print("Backup created successfully!")

        except FileNotFoundError:
            print("No file found to backup!")


#  MAIN MENU
def main():
    inventory = Inventory()

    while True:
        print("\n===== INVENTORY MANAGEMENT SYSTEM =====")
        print("1. Add Product")
        print("2. Update Product Stock")
        print("3. View Inventory")
        print("4. Total Inventory Value")
        print("5. Search Product")
        print("6. Delete Product")
        print("7. Backup File")
        print("8. Exit")

        choice = input("Enter your choice: ")

        try:
            if choice == "1":
                name = input("Enter product name: ")
                price = float(input("Enter price: "))
                quantity = int(input("Enter quantity: "))

                product = Product(name, price, quantity)
                inventory.add_product(product)

            elif choice == "2":
                name = input("Enter product name: ")
                qty = int(input("Enter quantity to update (+/-): "))
                inventory.update_product(name, qty)

            elif choice == "3":
                inventory.view_inventory()

            elif choice == "4":
                inventory.total_value()

            elif choice == "5":
                name = input("Enter product name to search: ")
                inventory.search_product(name)

            elif choice == "6":
                name = input("Enter product name to delete: ")
                inventory.delete_product(name)

            elif choice == "7":
                inventory.backup_file()

            elif choice == "8":
                print("Exiting program...")
                break

            else:
                print("Invalid choice! Try again.")

        except ValueError:
            print("Invalid input! Please enter correct data types.")


# RUN PROGRAM 
if __name__ == "__main__":
    main()