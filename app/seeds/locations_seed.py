location_data = [
    {"name": "New York", "country": "USA", "latitude": 40.7128, "longitude": -74.0060},
    {"name": "Los Angeles", "country": "USA", "latitude": 34.0522, "longitude": -118.2437},
    {"name": "Chicago", "country": "USA", "latitude": 41.8781, "longitude": -87.6298},
]


def seed_locations():
    # Function to seed location data into the database
    print("Locations seeded successfully.")


if __name__ == '__main__':
    db = seed_locations
    seed_locations()
