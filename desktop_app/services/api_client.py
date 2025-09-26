import requests
from utils.config import API_URL

class APIClient:
    def login(self, username, password):
        try:
            res = requests.post(f"{API_URL}/auth/login", json={
                "username": username,
                "password": password
            })
            if res.status_code == 200:
                return True, res.json()
            else:
                return False, res.json().get("error", res.text)
        except Exception as e:
            return False, str(e)