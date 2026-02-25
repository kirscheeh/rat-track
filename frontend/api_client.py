import requests
import streamlit as st 
import os


class BaseAPI:
    def __init__(self):
        self.base_url = os.getenv("API_URL", "http://localhost:8000")

    def _make_request(self, method, endpoint, json_data=None):
        """Hilfsfunktion für API-Requests mit Fehlerbehandlung"""
        try:
            url = f"{self.base_url}/{endpoint}"
            response = requests.request(method, url, json=json_data)
            
            if response.status_code in [200, 201]:
                return response.json() if method == "GET" else True
            else:
                st.error(f"API error: {response.status_code}")
                return [] if method == "GET" else False
                
        except Exception as e:
            st.error(f"Connection to API failed!: {e}")
            return [] if method == "GET" else False

class RatAPI(BaseAPI):
       
    def get_rats(self):
        return self._make_request("GET", "rats")
    
    def get_rat_by_name(self, name: str):
        return self._make_request("GET", f"rats/search/{name}")
    
    def get_age(self, rat_id: int) -> str:
        age_months = self._make_request("GET", f"rats/age/{rat_id}")
        years = age_months // 12
        months = age_months % 12
        if years > 0:
            return f"{years}y, {months}m"
        else:
            return f"{months}m"
    
    def add_rat(self, data):
        return self._make_request("POST", "rats", data)
    
    def update_rat(self, rat_id: int, data):
        return self._make_request("PATCH", f"rats/{rat_id}", data)
        
    
class WeightAPI(BaseAPI):

    def get_weights(self, rat_id: int):
        return self._make_request("GET", f"weights/rats/{rat_id}")
    
    def add_weight(self, rat_id, data):
        return self._make_request("POST", f"weights/rats/{rat_id}", data)

rat_api = RatAPI()
weight_api = WeightAPI()