from dao.order_dao import OrderDAO

class OrderService:
    @staticmethod
    def place_order(user_id: int, item_id: int, quantity: int):
        return OrderDAO.place_order(user_id, item_id, quantity)  # ✅ fixed here

    @staticmethod
    def get_orders_by_user(user_id: int):
        return OrderDAO.get_orders_by_user(user_id)

    @staticmethod
    def get_all_orders():
        return OrderDAO.get_all_orders()

    @staticmethod
    def update_order_status(order_id: int, status: str):
        return OrderDAO.update_order_status(order_id, status)
