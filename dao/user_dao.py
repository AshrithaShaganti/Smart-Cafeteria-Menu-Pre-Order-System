from dao.db_connection import supabase

class UserDAO:
    @staticmethod
    def add_user(name: str, email: str, role: str):
        response = supabase.table("users").insert({
            "name": name,
            "email": email,
            "role": role
        }).execute()
        return response.data

    @staticmethod
    def get_all_users():
        response = supabase.table("users").select("*").execute()
        return response.data

    @staticmethod
    def get_user_by_email(email: str):
        response = supabase.table("users").select("*").eq("email", email).execute()
        return response.data
