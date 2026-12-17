import requests

url = 'http://127.0.0.1:5000/emp/create'
data = {
    "Empid": 103,
    "Name": "Demo Employee",
    "Salary": 20000,
    "Role": "Python trainer"
}

response = requests.post(url, json=data)
print(response.json())