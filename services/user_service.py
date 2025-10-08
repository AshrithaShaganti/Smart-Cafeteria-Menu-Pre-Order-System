from dao.user_dao import UserDAO

class UserService:
    @staticmethod
    def create_user(name: str, email: str, role: str):
        return UserDAO.add_user(name, email, role)

    @staticmethod
    def list_users():
        return UserDAO.get_all_users()

    @staticmethod
    def get_user_by_email(email: str):
        users = UserDAO.get_user_by_email(email)
        return users[0] if users else None