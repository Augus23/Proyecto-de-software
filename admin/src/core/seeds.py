from src.core import auth   

def run():
    user1 = auth.create_user(surname="Doe", name="John", email="example@a.com", password="123")
    user2 = auth.create_user(surname="Roe", name="Jane", email="example2@a.com", password="123", role="moderator")
    user3 = auth.create_user(surname="Moe", name="Jim", email="example3@a.com", password="123", role="admin")
    user4 = auth.create_user(surname="Smith", name="Will", email="example4@a.com", password="123",is_admin=True)

    print(f"Issues creados :\n {user1}\n {user2}\n {user3}\n{user4}")


