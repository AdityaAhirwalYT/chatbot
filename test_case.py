import requests

def ask_question(query: str):
    url = "http://127.0.0.1:8000/ask"
    headers = {"accept": "application/json", "Content-Type": "application/json"}
    payload = {"query": query}

    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()  
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}


# Example usage
if __name__ == "__main__":
    query = "what is our Solutions"
    answer = ask_question(query)
    print(answer)
