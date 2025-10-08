from dao.menu_dao import MenuDAO
from services.user_service import UserService

class MenuService:
    @staticmethod
    def add_menu_item(user_email: str, name: str, price: float, stock: int):
        user = UserService.get_user_by_email(user_email)
        if not user:
            return "User not found."

        if user["role"] not in ("staff", "admin"):
            return "Permission denied. Only staff or admin can modify the menu."

        return MenuDAO.add_item(name, price, stock)


    @staticmethod
    def view_menu():
        return MenuDAO.get_menu()

    @staticmethod
    def update_stock(item_id: int, new_stock: int):
        return MenuDAO.update_stock(item_id, new_stock)
