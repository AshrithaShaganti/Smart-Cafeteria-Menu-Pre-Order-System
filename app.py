import streamlit as st
from supabase import create_client, Client
from dotenv import load_dotenv
import os
import datetime

# ---------------------------
# Load environment variables
# ---------------------------
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    st.error("❌ Supabase credentials not found. Please check your .env file.")
    st.stop()

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# ---------------------------
# Helper functions
# ---------------------------
def get_menu_items():
    response = supabase.table("menu").select("*").execute()
    return response.data if response.data else []

def place_order(user_id, orders_dict):
    orders_to_insert = [
        {
            "user_id": user_id,
            "item_id": item_id,
            "quantity": qty,
            "status": "Pending",
            "order_date": datetime.datetime.now().isoformat()
        }
        for item_id, qty in orders_dict.items() if qty > 0
    ]
    if orders_to_insert:
        return supabase.table("cafeorders").insert(orders_to_insert).execute()
    return None

def get_user_orders(user_id):
    response = (
        supabase.table("cafeorders")
        .select("*, menu(name, price, image_url)")
        .eq("user_id", user_id)
        .order("order_date", desc=True)
        .execute()
    )
    return response.data if response.data else []

# ---------------------------
# Streamlit Page Setup
# ---------------------------
st.set_page_config(page_title="Smart Cafeteria", page_icon="🍽️", layout="wide")

st.markdown("""
<style>
.stApp {background-color: #FFFAF5; font-family: 'Poppins', sans-serif;}
.menu-card {display:flex;align-items:center;justify-content:space-between;background:white;border-radius:12px;padding:12px 18px;margin-bottom:12px;box-shadow:0 2px 8px rgba(0,0,0,0.08);}
.menu-left {display:flex;align-items:center;gap:15px;}
.menu-img {width:120px;height:120px;object-fit:cover;border-radius:12px;}
.menu-info {display:flex;flex-direction:column;justify-content:center;}
.menu-name {font-weight:600;font-size:17px;color:#222;}
.menu-weight {color:#777;font-size:13px;}
.menu-price {margin-top:4px;}
.old-price {text-decoration:line-through;color:#aaa;font-size:13px;margin-right:6px;}
.new-price {color:#111;font-weight:600;font-size:15px;}
.qty-box {display:flex;align-items:center;gap:5px;}
.qty-value {color:#007AFF;font-weight:700;font-size:16px;text-align:center;width:30px;}
div[data-testid="stButton"] button {font-size:18px;padding:4px 14px;border-radius:10px;color:#007AFF;}
</style>
""", unsafe_allow_html=True)

# ---------------------------
# Authentication
# ---------------------------
if "user" not in st.session_state:
    st.session_state.user = None

if st.session_state.user is None:
    st.markdown("<h1 style='text-align:center;color:#5A2D0C;'>🍴 Smart Cafeteria</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center;color:#8B5E34;font-size:18px;'>Tasty • Smart • Effortless</p>", unsafe_allow_html=True)
    email = st.text_input("Enter your email to continue 🍽️")
    if st.button("Login / Register"):
        if not email or "@" not in email:
            st.error("Please enter a valid email address.")
        else:
            user_resp = supabase.table("users").select("*").eq("email", email).single().execute()
            if not user_resp.data:
                supabase.table("users").insert({
                    "name": email.split("@")[0],
                    "email": email,
                    "role": "student"
                }).execute()
                user_resp = supabase.table("users").select("*").eq("email", email).single().execute()
            st.session_state.user = user_resp.data
            st.success(f"Welcome {st.session_state.user['name'].capitalize()} 👋")
            st.rerun()

else:
    user = st.session_state.user
    col1, col2 = st.columns([3,1])
    with col1:
        st.markdown(f"### 👋 Welcome, {user['name'].capitalize()}!")
    with col2:
        if st.button("Logout"):
            st.session_state.user = None
            st.rerun()

    show_orders = st.session_state.get("show_orders", False)
    
    if show_orders:
        # Only show orders
        st.markdown("### 📦 My Orders")
        orders = get_user_orders(user["user_id"])
        if not orders:
            st.info("No orders yet.")
        else:
            for order in orders:
                st.markdown(f"""
                <div class="menu-card">
                    <img src="{order['menu'].get('image_url','https://via.placeholder.com/80')}" class="menu-img"/>
                    <div>
                        <div class="menu-name">{order['menu']['name']}</div>
                        <div class="menu-weight">
                            Qty: {order['quantity']} | Status: {order['status']} | Ordered on: {order['order_date'][:10]}
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        if st.button("🔙 Back to Menu"):
            st.session_state.show_orders = False
            st.rerun()

    else:
        # Show menu
        menu_items = get_menu_items()
        orders_dict = {}

        col_menu, col_orders = st.columns([3,1])
        with col_orders:
            if st.button("📦 My Orders"):
                st.session_state.show_orders = True
                st.rerun()

        for item in menu_items:
            qty_key = f"qty_{item['item_id']}"
            if qty_key not in st.session_state:
                st.session_state[qty_key] = 0

            original_price = item.get("original_price", item["price"] + 30)

            st.markdown(
                f"""
                <div class="menu-card">
                    <div class="menu-left">
                        <img src="{item.get('image_url','https://via.placeholder.com/120')}" class="menu-img"/>
                        <div class="menu-info">
                            <div class="menu-name">{item['name']}</div>
                            <div class="menu-weight">200 g</div>
                            <div class="menu-price">
                                <span class="old-price">₹{original_price}</span>
                                <span class="new-price">₹{item['price']}</span>
                            </div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            st.markdown('<div class="qty-box">', unsafe_allow_html=True)
            col_minus, col_val, col_plus = st.columns([1,1,1])
            with col_minus:
                if st.button("➖", key=f"minus_{item['item_id']}"):
                    if st.session_state[qty_key] > 0:
                        st.session_state[qty_key] -= 1
                        st.rerun()
            with col_val:
                st.markdown(f"<div class='qty-value'>{st.session_state[qty_key]}</div>", unsafe_allow_html=True)
            with col_plus:
                if st.button("➕", key=f"plus_{item['item_id']}"):
                    st.session_state[qty_key] += 1
                    st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

            orders_dict[item['item_id']] = st.session_state[qty_key]
            st.markdown("</div>", unsafe_allow_html=True)

        if st.button("🛒 Place Order for Selected Items"):
            if sum(orders_dict.values()) == 0:
                st.warning("Please select at least one item before placing the order!")
            else:
                result = place_order(user["user_id"], orders_dict)
                if result:
                    st.success("✅ Orders placed successfully!")
                else:
                    st.error("Failed to place order. Please try again.")
