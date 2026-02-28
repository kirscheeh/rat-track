import requests
from datetime import datetime
import streamlit as st

def get_happening_overview(url_base: str) -> list[dict[str,str]]:
    response = requests.get(f"{url_base}/happenings/all")
    
    if not response.ok:
        response.raise_for_status()

    data = []

    # transformation for nicer presentation
    for note in response.json():
        note['written_at'] = datetime.strptime(note['written_at'], "%Y-%m-%dT%H:%M:%S").strftime("%Y-%m-%d, %H:%M")
        
        del note['id']
        del note['rat_id']
        
        data.append(note)
    
    return data
    
def get_rat_names(url_base: str) -> list[dict[str, int]]:
    response = requests.get(f"{url_base}/rats/alive")

    response.raise_for_status()

    data = {}

    for rat in response.json():
        data[rat['name']] = rat['id']

    return data

def add_new_happening(url_base: str, rat_id: int, data: dict):
    update = data.copy()
    del update['rat_name']

    # Format the 'written_at' field back into the original ISO format string
    if 'written_at' in update and isinstance(update['written_at'], str):
        try:
            dt = datetime.strptime(update['written_at'], "%Y-%m-%d, %H:%M")
            update['written_at'] = dt.strftime("%Y-%m-%dT%H:%M:%S")
        except ValueError:
            pass

    response = requests.post(f"{url_base}/happenings/rat/{rat_id}", json=update)

    response.raise_for_status()

    #return response.json()
