from dao.db_connection import supabase

class OrderDAO:
    @staticmethod
    def place_order(user_id: int, item_id: int, quantity: int):
        # 1. Check stock availability
        item_resp = supabase.table("menu").select("stock").eq("item_id", item_id).execute()
        if not item_resp.data:
            return f"❌ Item {item_id} not found."
        
        stock = item_resp.data[0]["stock"]
        if stock < quantity:
            return f"⚠️ Not enough stock available. Only {stock} left."

        # 2. Place order
        response = supabase.table("cafeorders").insert({
            "user_id": user_id,
            "item_id": item_id,
            "quantity": quantity,
            "status": "Pending"
        }).execute()

        # 3. Reduce stock
        supabase.table("menu").update({"stock": stock - quantity}).eq("item_id", item_id).execute()

        return f"✅ Order placed! {quantity} item(s) reserved."

    @staticmethod
    def get_orders_by_user(user_id: int):
        response = supabase.table("cafeorders").select("*").eq("user_id", user_id).execute()
        return response.data

    @staticmethod
    def get_all_orders():
        response = supabase.table("cafeorders").select("*").execute()
        return response.data

    @staticmethod
    def update_order_status(order_id: int, status: str):
        # Fetch the order
        order_resp = supabase.table("cafeorders").select("*").eq("order_id", order_id).execute()
        if not order_resp.data:
            return f"⚠️ Order {order_id} not found."

        order = order_resp.data[0]
        item_id = order["item_id"]
        quantity = order["quantity"]
        current_status = order["status"]

        # Rules for cancellation
        if status == "Cancelled":
            if current_status == "Completed":
                return f"🚫 Cannot cancel Order {order_id}, it is already Completed."
            if current_status == "Cancelled":
                return f"⚠️ Order {order_id} is already Cancelled."

            # Restore stock if cancelling
            item_resp = supabase.table("menu").select("stock").eq("item_id", item_id).execute()
            if item_resp.data:
                stock = item_resp.data[0]["stock"]
                supabase.table("menu").update({"stock": stock + quantity}).eq("item_id", item_id).execute()

        # Update the status
        response = (
            supabase.table("cafeorders")
            .update({"status": status})
            .eq("order_id", order_id)
            .execute()
        )

        if response.data:
            return f"✅ Order {order_id} status updated to {status}"
        else:
            return f"⚠️ Failed to update order {order_id}. Check if it exists."
