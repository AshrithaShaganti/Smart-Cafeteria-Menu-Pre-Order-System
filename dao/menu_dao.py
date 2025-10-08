from dao.db_connection import supabase

class MenuDAO:
    @staticmethod
    def add_item(name: str, price: float, stock: int):
        response = supabase.table("menu").insert({
            "name": name,
            "price": price,
            "stock": stock
        }).execute()
        return response.data
    @staticmethod
    def get_menu():
        response = supabase.table("menu").select("*").execute()
        return response.data

    @staticmethod
    def update_stock(item_id: int, quantity: int):
        response = supabase.table("menu").update({
            "stock": quantity
        }).eq("id", item_id).execute()
        return response.data
