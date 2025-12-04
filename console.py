"""
console.py
Console UI for MySQL-based Zakat System.
Runs the application and calls api.py functions only.
Admin registration is disabled (Option B). A seeded admin exists.
"""

import getpass
import api

def clear_screen():
    print("\n" * 2)

# ----- Entry menu -----
def entry_menu():
    clear_screen()
    print("================ Zakat System ================")
    print("1. Login as User")
    print("2. Login as Admin")
    print("3. Register as User")
    print("0. Exit")
    return input("Select an option: ").strip()

# ----- Admin menu -----
def admin_menu(username):
    clear_screen()
    print(f"============= Admin Dashboard ({username}) =============")
    print("1. Add User")
    print("2. Update User")
    print("3. Delete User")
    print("4. View All Users")
    print("5. View All Assets")
    print("6. Set Gold Price")
    print("7. Set Silver Price")
    print("8. View Current Prices")
    print("9. Logout")
    return input("Select an option: ").strip()

# ----- User menu -----
def user_menu(username):
    clear_screen()
    print(f"============= User Dashboard ({username}) =============")
    print("1. View Profile")
    print("2. Update Username")
    print("3. Add / Update Assets")
    print("4. View Assets")
    print("5. Calculate Zakat")
    print("6. Generate Zakat Pie Chart")
    print("7. Delete My Assets")
    print("8. Logout")
    return input("Select an option: ").strip()

# ----- Entry flows -----
def do_register_user():
    clear_screen()
    print("---- Register (User) ----")
    username = input("Choose username: ").strip()
    password = getpass.getpass("Choose password: ").strip()
    success, msg = api.register_user(username, password)
    print(msg)

def do_login_user():
    clear_screen()
    print("---- User Login ----")
    username = input("Username: ").strip()
    password = getpass.getpass("Password: ").strip()
    success, user_id, msg = api.login_user(username, password)
    print(msg)
    if success:
        user_loop(user_id)
    else:
        input("Press Enter to continue...")

def do_login_admin():
    clear_screen()
    print("---- Admin Login ----")
    username = input("Admin username: ").strip()
    password = getpass.getpass("Admin password: ").strip()
    success, admin_id, msg = api.login_admin(username, password)
    print(msg)
    if success:
        admin_loop(admin_id, username)
    else:
        input("Press Enter to continue...")

# ----- Admin flows -----
def admin_add_user_flow():
    clear_screen()
    print("---- Admin: Add User ----")
    username = input("New username: ").strip()
    password = getpass.getpass("New user password: ").strip()
    success, msg = api.admin_add_user(username, password)
    print(msg)

def admin_update_user_flow():
    clear_screen()
    print("---- Admin: Update User ----")
    try:
        user_id = int(input("User ID to update: ").strip())
    except ValueError:
        print("Invalid ID.")
        return
    new_username = input("New username: ").strip()
    success, msg = api.admin_update_user(user_id, new_username)
    print(msg)

def admin_delete_user_flow():
    clear_screen()
    print("---- Admin: Delete User ----")
    try:
        user_id = int(input("User ID to delete: ").strip())
    except ValueError:
        print("Invalid ID.")
        return
    confirm = input("Are you sure? This will delete user's assets too. (y/n): ").strip().lower()
    if confirm != "y":
        print("Cancelled.")
        return
    success, msg = api.admin_delete_user(user_id)
    print(msg)

def admin_view_users_flow():
    clear_screen()
    print("---- Admin: All Users ----")
    users = api.admin_list_users()
    if not users:
        print("No users found.")
        return
    for u in users:
        print(f"ID: {u['user_id']}  Username: {u['username']}")

def admin_view_assets_flow():
    clear_screen()
    print("---- Admin: All Assets ----")
    rows = api.admin_list_all_assets()
    if not rows:
        print("No assets found.")
        return
    for r in rows:
        print(f"UserID: {r['user_id']} | Username: {r['username']} | Gold(g):{r['gold']} Silver(g):{r['silver']} Cash:{r['cash']} Business:{r['business']} Savings:{r['savings']}")

def admin_set_gold_flow():
    clear_screen()
    print("---- Admin: Set Gold Price ----")
    try:
        val = float(input("Gold rate per gram: ").strip())
    except ValueError:
        print("Invalid number.")
        return
    success, msg = api.set_gold_rate(val)
    print(msg)

def admin_set_silver_flow():
    clear_screen()
    print("---- Admin: Set Silver Price ----")
    try:
        val = float(input("Silver rate per gram: ").strip())
    except ValueError:
        print("Invalid number.")
        return
    success, msg = api.set_silver_rate(val)
    print(msg)

def admin_view_prices_flow():
    clear_screen()
    rates = api.get_rates()
    print("---- Current Rates ----")
    print(f"Gold rate per gram  : {rates['gold_rate']}")
    print(f"Silver rate per gram: {rates['silver_rate']}")

# ----- User flows -----
def view_profile_flow(user_id):
    clear_screen()
    details = api.get_user_details(user_id)
    if details:
        print("User ID :", details["user_id"])
        print("Username:", details["username"])
    else:
        print("User not found.")

def update_profile_flow(user_id):
    clear_screen()
    new_username = input("New username: ").strip()
    success, msg = api.update_username(user_id, new_username)
    print(msg)

def add_or_update_assets_flow(user_id):
    clear_screen()
    print("Enter asset values (zero if not applicable).")
    try:
        gold = float(input("Gold (grams): ").strip() or "0")
        silver = float(input("Silver (grams): ").strip() or "0")
        cash = float(input("Cash amount: ").strip() or "0")
        business = float(input("Business asset value: ").strip() or "0")
        savings = float(input("Savings amount: ").strip() or "0")
    except ValueError:
        print("Invalid numeric input.")
        return
    success, msg = api.add_or_update_assets(user_id, gold, silver, cash, business, savings)
    print(msg)

def view_assets_flow(user_id):
    clear_screen()
    assets = api.get_assets(user_id)
    if assets is None:
        print("No assets found.")
    else:
        print("--- Your Assets ---")
        print(f"Gold (g):   {assets['gold']}")
        print(f"Silver (g): {assets['silver']}")
        print(f"Cash:       {assets['cash']}")
        print(f"Business:   {assets['business']}")
        print(f"Savings:    {assets['savings']}")

def calculate_zakat_flow(user_id):
    clear_screen()
    result, msg = api.calculate_zakat(user_id)
    if result is None:
        print(msg)
        return
    print("--- Zakat Calculation ---")
    print(f"Gold rate used : {result['gold_rate']}")
    print(f"Silver rate used: {result['silver_rate']}")
    print(f"Gold value    : {result['gold_value']:.2f}")
    print(f"Silver value  : {result['silver_value']:.2f}")
    print(f"Cash          : {result['cash']:.2f}")
    print(f"Business value: {result['business']:.2f}")
    print(f"Savings       : {result['savings']:.2f}")
    print(f"Total assets  : {result['total_assets']:.2f}")
    print(f"Nisab (gold)  : {result['nisab']:.2f}")
    if result['zakat_due'] > 0:
        print(f"Zakat due (2.5%): {result['zakat_due']:.2f}")
    else:
        print("Zakat due: 0 (below nisab)")

def generate_chart_flow(user_id):
    clear_screen()
    filename, msg = api.generate_zakat_chart(user_id)
    if filename is None:
        print(msg)
    else:
        print(f"Chart saved to: {filename}")

def delete_assets_flow(user_id):
    clear_screen()
    ok = input("Are you sure you want to delete your assets? (y/n): ").strip().lower()
    if ok != "y":
        print("Cancelled.")
        return
    success, msg = api.delete_assets(user_id)
    print(msg)

# ----- Loops -----
def admin_loop(admin_id, admin_username):
    while True:
        choice = admin_menu(admin_username)
        if choice == "1":
            admin_add_user_flow()
        elif choice == "2":
            admin_update_user_flow()
        elif choice == "3":
            admin_delete_user_flow()
        elif choice == "4":
            admin_view_users_flow()
        elif choice == "5":
            admin_view_assets_flow()
        elif choice == "6":
            admin_set_gold_flow()
        elif choice == "7":
            admin_set_silver_flow()
        elif choice == "8":
            admin_view_prices_flow()
        elif choice == "9":
            print("Logging out.")
            break
        else:
            print("Invalid option.")
        input("Press Enter to continue...")

def user_loop(user_id):
    user = api.get_user_details(user_id)
    if user is None:
        print("User not found. Returning to main menu.")
        return
    username = user["username"]
    while True:
        choice = user_menu(username)
        if choice == "1":
            view_profile_flow(user_id)
        elif choice == "2":
            update_profile_flow(user_id)
            user = api.get_user_details(user_id)
            username = user["username"]
        elif choice == "3":
            add_or_update_assets_flow(user_id)
        elif choice == "4":
            view_assets_flow(user_id)
        elif choice == "5":
            calculate_zakat_flow(user_id)
        elif choice == "6":
            generate_chart_flow(user_id)
        elif choice == "7":
            delete_assets_flow(user_id)
        elif choice == "8":
            print("Logging out.")
            break
        else:
            print("Invalid option.")
        input("Press Enter to continue...")

def main():
    while True:
        choice = entry_menu()
        if choice == "1":
            do_login_user()
        elif choice == "2":
            do_login_admin()
        elif choice == "3":
            do_register_user()
        elif choice == "0":
            print("Exiting.")
            break
        else:
            print("Invalid option.")
        input("Press Enter to continue...")

if __name__ == "__main__":
    main()
