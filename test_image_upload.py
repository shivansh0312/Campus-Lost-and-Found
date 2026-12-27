import requests
import os

BASE_URL = "http://127.0.0.1:5000"

# Login details
email = input("Enter your registered email: ")
password = input("Enter your password: ")

session = requests.Session()

# Login
login_response = session.post(
    f"{BASE_URL}/api/login",
    json={
        "email": email,
        "password": password
    }
)

print("\nLogin Response:", login_response.text)

if login_response.status_code != 200:
    print("Login failed. Please check your credentials.")
    exit()

# Image path
image_path = input("\nEnter complete image path: ").strip().strip('"')

if not os.path.isfile(image_path):
    print("Image file not found!")
    exit()

# Item details
data = {
    "item_name": "Test Backpack",
    "description": "Testing image upload feature",
    "category": "Bags",
    "location": "College Library",
    "item_date": "2026-12-27",
    "item_type": "found"
}

# Upload image
with open(image_path, "rb") as image:
    files = {
        "image": (
            os.path.basename(image_path),
            image
        )
    }

    response = session.post(
        f"{BASE_URL}/api/items",
        data=data,
        files=files
    )

print("\nUpload Response:")
print(response.status_code)
print(response.text)