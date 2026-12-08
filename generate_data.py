
import csv
import random
import os

random.seed(42)

# Create data folder if it does not exist
os.makedirs("data", exist_ok=True)

# Synthetic sample data
names = [
    "Ashok Kumar", "Priya Sharma", "Rahul Verma",
    "Sneha Patel", "Arun Raj", "Divya S",
    "Karthik M", "Meena Devi", "Vijay Kumar",
    "Ananya Rao", "John Peter", "Kavya R"
]

cities = [
    "Chennai", "chennai", "CHENNAI", "Chenai",
    "Bangalore", "Bengaluru", "bangalore",
    "Mumbai", "mumbai", "Delhi", "delhi",
    "Hyderabad", "Hydrabad", "Coimbatore",
    "coimbatore", "Madurai"
]

emails = [
    "user@gmail.com",
    "student@yahoo.com",
    "contact@outlook.com",
    "invalid-email",
    "missing-at.com",
    "test@gmail",
    "person123@example.com"
]

phones = [
    "9876543210",
    "+91 9876543210",
    "98765-43210",
    "09876543210",
    "12345",
    "91-9876543210",
    "987 654 3210"
]

dates = [
    "2025-01-15",
    "15/02/2025",
    "03-25-2025",
    "2025/04/10",
    "May 20, 2025",
    "31/13/2025",
    "invalid-date"
]

data = []

for i in range(1, 121):

    name = random.choice(names)
    city = random.choice(cities)
    email = random.choice(emails)
    phone = random.choice(phones)
    signup_date = random.choice(dates)

    # Add extra spaces and mixed case
    if i % 4 == 0:
        name = "  " + name.upper() + "  "

    elif i % 5 == 0:
        name = name.lower()

    # Introduce missing values
    if i % 13 == 0:
        email = ""

    if i % 17 == 0:
        phone = ""

    if i % 19 == 0:
        city = ""

    if i % 23 == 0:
        signup_date = ""

    row = {
        "record_id": f"REC{i:03d}",
        "full_name": name,
        "phone": phone,
        "email": email,
        "city": city,
        "signup_date": signup_date
    }

    data.append(row)

# Add duplicate records
data.append(data[4].copy())
data.append(data[9].copy())
data.append(data[14].copy())

# Save CSV file
file_path = "data/messy_contacts.csv"

with open(file_path, "w", newline="", encoding="utf-8") as file:

    fieldnames = [
        "record_id",
        "full_name",
        "phone",
        "email",
        "city",
        "signup_date"
    ]

    writer = csv.DictWriter(file, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerows(data)

print("Dataset created successfully!")
print("File location:", file_path)
print("Total records:", len(data))
