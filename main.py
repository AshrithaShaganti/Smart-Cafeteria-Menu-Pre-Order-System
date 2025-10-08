from services.user_service import UserService
from services.menu_service import MenuService
from services.order_service import OrderService

def main():
    while True:
        print("\n=== Smart Cafeteria Menu & Pre-Order System ===")
        print("1. Add User")
        print("2. List Users")
        print("3. Add Menu Item")
        print("4. View Menu")
        print("5. Place Order")
        print("6. View User Orders")
        print("7. View All Orders (Admin)")
        print("8. Update Order Status (Admin)")
        print("0. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            name = input("Enter name: ")
            email = input("Enter email: ")
            role = input("Enter role (student/staff/admin): ")
            print(UserService.create_user(name, email, role))

        elif choice == "2":
            print(UserService.list_users())


        elif choice == "3":
            email = input("Enter your email: ")
            user = UserService.get_user_by_email(email)
            if not user:
                print("User not found.")
                continue

            if user["role"] not in ("staff", "admin"):
                print("Permission denied. Only staff or admin can modify the menu.")
                continue

            # only ask for details if user has permission
            name = input("Enter item name: ")
            price = float(input("Enter price: "))
            stock = int(input("Enter stock: "))
            print(MenuService.add_menu_item(email, name, price, stock))

        elif choice == "4":
            menu = MenuService.view_menu()
            for item in menu:
                print(f"{item['item_id']}: {item['name']} - ₹{item['price']} (Stock: {item['stock']})")

        elif choice == "5":
            email = input("Enter your email: ")
            user = UserService.get_user_by_email(email)
            if not user:
                print("User not found.")
                continue
            #user = user[0]  # Get the first (and only) user dict
            item_id = int(input("Enter item ID: "))
            quantity = int(input("Enter quantity: "))
            print(OrderService.place_order(user['user_id'], item_id, quantity))


        elif choice == "6":
            email = input("Enter your email: ")
            user = UserService.get_user_by_email(email)
            if not user:
                print("User not found.")
                continue
            #user = user[0]  # take first element
            orders = OrderService.get_orders_by_user(user['user_id'])
            for order in orders:
                print(f"Order ID: {order['order_id']}, Item ID: {order['item_id']}, "
                f"Quantity: {order['quantity']}, Status: {order['status']}, Date: {order['order_date']}")


        elif choice == "7":
            print(OrderService.get_all_orders())
        
        elif choice=="8":
            email=input("Enter your email:")
            user = UserService.get_user_by_email(email)
            if not user:
                print("User not found.")
                continue
            if user["role"] not in ("staff", "admin"):
                print("Permission denied. Only staff or admin can update orders.")
                continue

            order_id = int(input("Enter Order ID: "))
            status = input("Enter new status (Pending/In Progress/Completed/Cancelled): ")
            valid_statuses = {
                "pending": "Pending",
                "in progress": "In Progress",
                "completed": "Completed",
                "cancelled": "Cancelled"
            }
            #print(OrderService.update_order_status(order_id, status))
            normalized_status = valid_statuses.get(status.strip().lower())

            if not normalized_status:
                print("⚠️ Invalid status entered. Please try again.")
            else:
                print(OrderService.update_order_status(order_id, normalized_status))

        elif choice == "0":
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Try again.")

if __name__ == "__main__":
    main()
