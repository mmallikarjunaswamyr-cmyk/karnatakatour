import csv
import io
import os
import json
from datetime import datetime
from flask import Flask, render_template, request, session, redirect, url_for, flash, make_response
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'karnataka_tour_secret_key'  # Needed for session management

# File-based storage settings
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
USERS_FILE = os.path.join(DATA_DIR, 'users.json')
TRIPS_FILE = os.path.join(DATA_DIR, 'trips.json')

def ensure_data_files():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump([], f)
    if not os.path.exists(TRIPS_FILE):
        with open(TRIPS_FILE, 'w', encoding='utf-8') as f:
            json.dump([], f)

def load_users():
    with open(USERS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

def load_trips():
    with open(TRIPS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_trips(trips):
    with open(TRIPS_FILE, 'w', encoding='utf-8') as f:
        json.dump(trips, f, ensure_ascii=False, indent=2)

def next_user_id(users):
    if not users:
        return 1
    return max(u['id'] for u in users) + 1

def next_trip_id(trips):
    if not trips:
        return 1
    return max(t['id'] for t in trips) + 1

# Sample Karnataka Data
places_data = {
    "Coorg": {
        "rating": 4.8,
        "best_time": "October to March",
        "distance": 500,
        "map_url": "https://www.google.com/maps/search/?api=1&query=Coorg+Tourism",
        "coords": {"lat": 12.4244, "lng": 75.7382},
        "places": [
            {"name": "Abbey Falls", "entry_fee": 50, "vehicle": "Bike/Car"},
            {"name": "Raja Seat", "entry_fee": 20, "vehicle": "Bike/Car"},
            {"name": "Dubare Elephant Camp", "entry_fee": 100, "vehicle": "Car"}
        ],
        "food": {
            "veg": [("Kadumbuttu", 200), ("Bamboo Curry", 250)],
            "non-veg": [("Pandi Curry", 350)],
            "seafood": [("Fish Fry", 300)]
        },
        "stay_cost": {
            "hotel": 2500,
            "resort": 5000,
            "homestay": 1800
        },
        "restaurants": ["Coorg Cuisine", "Raintree Restaurant", "Taste of Coorg"],
        "stay_names": {
            "hotel": ["Hotel Madikeri Heritage", "Treebo Trend"],
            "resort": ["Evolve Back", "Purple Palms Resort"],
            "homestay": ["Gowri Nivas", "Coorg Coffee Camp"]
        }
    },

    "Mysuru": {
        "rating": 4.6,
        "best_time": "October to March",
        "distance": 400,
        "map_url": "https://www.google.com/maps/search/?api=1&query=Mysuru+Tourism",
        "coords": {"lat": 12.2958, "lng": 76.6394},
        "places": [
            {"name": "Mysore Palace", "entry_fee": 100, "vehicle": "Bike/Car"},
            {"name": "Chamundi Hills", "entry_fee": 0, "vehicle": "Bike/Car"},
            {"name": "Zoo", "entry_fee": 100, "vehicle": "Car"}
        ],
        "food": {
            "veg": [("Mysore Masala Dosa", 150)],
            "non-veg": [("Chicken Biryani", 250)],
            "seafood": [("Fish Curry", 300)]
        },
        "stay_cost": {
            "hotel": 2000,
            "resort": 4500,
            "homestay": 1500
        },
        "restaurants": ["Vinayaka Mylari", "RRR Restaurant", "Oyster Bay"],
        "stay_names": {
            "hotel": ["Hotel Roopa", "Grand Mercure"],
            "resort": ["Silent Shores", "Windflower"],
            "homestay": ["Tulips Homestay", "Hillside Stay"]
        }
    },

    "Chikmagalur": {
        "rating": 4.7,
        "best_time": "September to March",
        "distance": 480,
        "map_url": "https://www.google.com/maps/search/?api=1&query=Chikmagalur+Tourism",
        "coords": {"lat": 13.3153, "lng": 75.7754},
        "places": [
            {"name": "Mullayanagiri", "entry_fee": 0, "vehicle": "Bike/Car"},
            {"name": "Jhari Falls", "entry_fee": 100, "vehicle": "Jeep/Car"},
            {"name": "Baba Budangiri", "entry_fee": 0, "vehicle": "Bike/Car"}
        ],
        "food": {
            "veg": [("Akki Roti", 150), ("Jackfruit Idli", 100)],
            "non-veg": [("Chicken Curry", 250)],
            "seafood": [("Fish Fry", 280)]
        },
        "stay_cost": {
            "hotel": 2200,
            "resort": 4500,
            "homestay": 1600
        },
        "restaurants": ["Town Canteen", "Vishnu Delicacy", "Siri Coffee"],
        "stay_names": {
            "hotel": ["Hotel Aadrika", "Treebo Sunrise"],
            "resort": ["The Serai", "Trivik Hotels"],
            "homestay": ["Thotadhahalli", "Nature Craft"]
        }
    },

    "Hampi": {
        "rating": 4.9,
        "best_time": "October to February",
        "distance": 700,
        "map_url": "https://www.google.com/maps/search/?api=1&query=Hampi+Tourism",
        "coords": {"lat": 15.3350, "lng": 76.4600},
        "places": [
            {"name": "Virupaksha Temple", "entry_fee": 50, "vehicle": "Auto/Walk"},
            {"name": "Vittala Temple", "entry_fee": 50, "vehicle": "Auto/Walk"},
            {"name": "Lotus Mahal", "entry_fee": 30, "vehicle": "Auto"}
        ],
        "food": {
            "veg": [("Mango Curry", 200), ("Thali", 150)],
            "non-veg": [("Chicken Masala", 280)],
            "seafood": [("Not Common", 0)]
        },
        "stay_cost": {
            "hotel": 1500,
            "resort": 3500,
            "homestay": 1200
        },
        "restaurants": ["Mango Tree", "Laughing Buddha", "Chillout Cafe"],
        "stay_names": {
            "hotel": ["Clarks Inn", "Hotel Malligi"],
            "resort": ["Heritage Resort", "Evolve Back Hampi"],
            "homestay": ["Mowgli Guest House", "Rocky Guest House"]
        }
    },

    "Gokarna": {
        "rating": 4.5,
        "best_time": "October to March",
        "distance": 980,
        "map_url": "https://www.google.com/maps/search/?api=1&query=Gokarna+Tourism",
        "coords": {"lat": 14.5479, "lng": 74.3188},
        "places": [
            {"name": "Om Beach", "entry_fee": 0, "vehicle": "Bike/Car"},
            {"name": "Mahabaleshwar Temple", "entry_fee": 0, "vehicle": "Walk"},
            {"name": "Kudle Beach", "entry_fee": 0, "vehicle": "Walk"}
        ],
        "food": {
            "veg": [("Gadbad Icecream", 100)],
            "non-veg": [("Chicken Ghee Roast", 350)],
            "seafood": [("Prawns Masala", 400), ("Crab Curry", 450)]
        },
        "stay_cost": {
            "hotel": 2000,
            "resort": 4000,
            "homestay": 1500
        },
        "restaurants": ["Namaste Cafe", "Chez Christophe", "Mantra Cafe"],
        "stay_names": {
            "hotel": ["Hotel Gokarna International", "Sanskruti Quality Resort"],
            "resort": ["Kahani Paradise", "Stone Wood Nature Resort"],
            "homestay": ["Zostel", "Trippr Gokarna"]
        }
    },

    "Dandeli": {
        "rating": 4.4,
        "best_time": "October to May",
        "distance": 920,
        "map_url": "https://www.google.com/maps/search/?api=1&query=Dandeli+Tourism",
        "coords": {"lat": 15.2476, "lng": 74.6251},
        "places": [
            {"name": "River Rafting", "entry_fee": 1500, "vehicle": "Jeep"},
            {"name": "Syntheri Rocks", "entry_fee": 50, "vehicle": "Jeep"},
            {"name": "Jungle Safari", "entry_fee": 400, "vehicle": "Jeep"}
        ],
        "food": {
            "veg": [("North Karnataka Meal", 150)],
            "non-veg": [("Chicken Sukka", 250)],
            "seafood": [("Fish Thali", 200)]
        },
        "stay_cost": {
            "hotel": 1800,
            "resort": 3500,
            "homestay": 2000
        },
        "restaurants": ["Erappa Khanavali", "Dandeli Food Court"],
        "stay_names": {
            "hotel": ["Dandeli Chalet", "Magenta Resort"],
            "resort": ["Whistling Woodzs", "Old Magazine House"],
            "homestay": ["Dandeli Jungle Camp", "River Edge"]
        }
    },

    "Udupi": {
        "rating": 4.6,
        "best_time": "October to March",
        "distance": 400,
        "map_url": "https://www.google.com/maps/search/?api=1&query=Udupi+Tourism",
        "coords": {"lat": 13.3409, "lng": 74.7421},
        "places": [
            {"name": "Krishna Matha", "entry_fee": 0, "vehicle": "Walk"},
            {"name": "Malpe Beach", "entry_fee": 0, "vehicle": "Auto/Car"},
            {"name": "St. Mary's Island", "entry_fee": 300, "vehicle": "Boat"}
        ],
        "food": {
            "veg": [("Masala Dosa", 100), ("Goli Baje", 50)],
            "non-veg": [("Chicken Sukka", 250)],
            "seafood": [("Fish Curry", 300), ("Prawns Fry", 350)]
        },
        "stay_cost": {
            "hotel": 2500,
            "resort": 5000,
            "homestay": 1800
        },
        "restaurants": ["Mitra Samaj", "Diana Restaurant", "Thimmappa Fish Hotel"],
        "stay_names": {
            "hotel": ["Hotel Kidiyoor", "White Lotus"],
            "resort": ["Paradise Isle Beach Resort", "Palm Grove"],
            "homestay": ["Malpe Sea Front", "Thonse Par"]
        }
    },

    "Murudeshwar": {
        "rating": 4.7,
        "best_time": "October to March",
        "distance": 450,
        "map_url": "https://www.google.com/maps/search/?api=1&query=Murudeshwar+Tourism",
        "coords": {"lat": 14.0940, "lng": 74.4899},
        "places": [
            {"name": "Shiva Statue", "entry_fee": 0, "vehicle": "Walk"},
            {"name": "Murudeshwar Temple", "entry_fee": 0, "vehicle": "Walk"},
            {"name": "Netrani Island", "entry_fee": 1500, "vehicle": "Boat"}
        ],
        "food": {
            "veg": [("South Indian Thali", 150)],
            "non-veg": [("Chicken Kebab", 200)],
            "seafood": [("Fish Fry", 250)]
        },
        "stay_cost": {
            "hotel": 2000,
            "resort": 4000,
            "homestay": 1500
        },
        "restaurants": ["Naveen Beach Restaurant", "Kamat Upachar"],
        "stay_names": {
            "hotel": ["RNS Residency", "Naveen Beach Hotel"],
            "resort": ["RNS Golf Resort"],
            "homestay": ["Sea View Stay"]
        }
    },

    "Jog Falls": {
        "rating": 4.5,
        "best_time": "July to December",
        "distance": 380,
        "map_url": "https://www.google.com/maps/search/?api=1&query=Jog+Falls+Tourism",
        "coords": {"lat": 14.2294, "lng": 74.8109},
        "places": [
            {"name": "Jog Falls Viewpoint", "entry_fee": 50, "vehicle": "Walk"},
            {"name": "Sharavathi Valley", "entry_fee": 100, "vehicle": "Car"},
            {"name": "Linganamakki Dam", "entry_fee": 0, "vehicle": "Car"}
        ],
        "food": {
            "veg": [("Rice Sambar", 100)],
            "non-veg": [("Chicken Curry", 200)],
            "seafood": [("Not Common", 0)]
        },
        "stay_cost": {
            "hotel": 1500,
            "resort": 3000,
            "homestay": 1200
        },
        "restaurants": ["Mayura Gerusoppa", "Local Dhabas"],
        "stay_names": {
            "hotel": ["KSTDC Mayura", "Hotel Sharavathi"],
            "resort": ["Matthuga", "Hills View"],
            "homestay": ["Gundi Mane"]
        }
    },

    "Bandipur": {
        "rating": 4.6,
        "best_time": "October to May",
        "distance": 220,
        "map_url": "https://www.google.com/maps/search/?api=1&query=Bandipur+Tourism",
        "coords": {"lat": 11.6660, "lng": 76.6270},
        "places": [
            {"name": "Jungle Safari", "entry_fee": 500, "vehicle": "Jeep/Bus"},
            {"name": "Gopalaswamy Betta", "entry_fee": 50, "vehicle": "Bus"}
        ],
        "food": {
            "veg": [("Buffet", 300)],
            "non-veg": [("Buffet", 400)],
            "seafood": [("Not Available", 0)]
        },
        "stay_cost": {
            "hotel": 3000,
            "resort": 6000,
            "homestay": 2500
        },
        "restaurants": ["JLR Restaurant", "Pugmark"],
        "stay_names": {
            "hotel": ["Bandipur Plaza"],
            "resort": ["The Serai", "Windflower"],
            "homestay": ["Dhole's Den"]
        }
    },

    "Badami": {
        "rating": 4.5,
        "best_time": "October to March",
        "distance": 450,
        "map_url": "https://www.google.com/maps/search/?api=1&query=Badami+Tourism",
        "coords": {"lat": 15.9186, "lng": 75.6767},
        "places": [
            {"name": "Badami Caves", "entry_fee": 50, "vehicle": "Walk"},
            {"name": "Pattadakal", "entry_fee": 50, "vehicle": "Car"},
            {"name": "Aihole", "entry_fee": 50, "vehicle": "Car"}
        ],
        "food": {
            "veg": [("Jolada Roti Meal", 150)],
            "non-veg": [("Chicken Curry", 220)],
            "seafood": [("Not Common", 0)]
        },
        "stay_cost": {
            "hotel": 2000,
            "resort": 4000,
            "homestay": 1500
        },
        "restaurants": ["Banashree", "Heritage Restaurant"],
        "stay_names": {
            "hotel": ["Clarks Inn", "Hotel Badami Court"],
            "resort": ["Krishna Heritage"],
            "homestay": ["Local Guest Houses"]
        }
    },

    "Mangaluru": {
        "rating": 4.4,
        "best_time": "September to April",
        "distance": 350,
        "map_url": "https://www.google.com/maps/search/?api=1&query=Mangaluru+Tourism",
        "coords": {"lat": 12.9141, "lng": 74.8560},
        "places": [
            {"name": "Panambur Beach", "entry_fee": 0, "vehicle": "Car"},
            {"name": "St Aloysius Chapel", "entry_fee": 0, "vehicle": "Car"},
            {"name": "Pilikula Nisargadhama", "entry_fee": 100, "vehicle": "Car"}
        ],
        "food": {
            "veg": [("Goli Baje", 50), ("Neer Dosa", 100)],
            "non-veg": [("Chicken Ghee Roast", 300)],
            "seafood": [("Fish Thali", 250), ("Crab Ghee Roast", 400)]
        },
        "stay_cost": {
            "hotel": 2500,
            "resort": 4500,
            "homestay": 1800
        },
        "restaurants": ["Giri Manja's", "Machali", "Pabbas"],
        "stay_names": {
            "hotel": ["Ocean Pearl", "Goldfinch"],
            "resort": ["Summer Sands"],
            "homestay": ["Urban Retreat"]
        }
    }
}

fuel_price = 105
bike_mileage = 40
car_mileage = 15
traveller_mileage = 9

@app.route('/')
def home():
    return render_template("index.html")

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = load_users()
        if any(u['username'] == username for u in users):
            flash('Username already exists.')
            return render_template('register.html')
        hashed_password = generate_password_hash(password)
        user = {
            'id': next_user_id(users),
            'username': username,
            'password': hashed_password
        }
        users.append(user)
        save_users(users)
        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = load_users()
        user = next((u for u in users if u['username'] == username), None)

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('home'))
        flash('Invalid username or password')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@app.route('/save_trip', methods=['POST'])
def save_trip():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    destination = request.form['destination']
    people = request.form['people']
    days = request.form['days']
    total_cost = request.form['total_cost']
    trips = load_trips()
    trip = {
        'id': next_trip_id(trips),
        'user_id': session['user_id'],
        'destination': destination,
        'people': int(people),
        'days': int(days),
        'total_cost': int(total_cost),
        'date': datetime.now().isoformat()
    }
    trips.append(trip)
    save_trips(trips)
    flash('Trip saved successfully!')
    return redirect(url_for('my_trips'))

@app.route('/my_trips')
def my_trips():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    search_query = request.args.get('q')
    sort_by = request.args.get('sort', 'date_desc')
    
    order_query = "date DESC"
    if sort_by == 'date_asc':
        order_query = "date ASC"
    elif sort_by == 'cost_desc':
        order_query = "total_cost DESC"
    elif sort_by == 'cost_asc':
        order_query = "total_cost ASC"

    trips_all = load_trips()
    # filter by user
    trips = [t for t in trips_all if t['user_id'] == session['user_id']]
    if search_query:
        trips = [t for t in trips if search_query.lower() in t['destination'].lower()]

    if order_query == 'date DESC':
        trips.sort(key=lambda t: t.get('date', ''), reverse=True)
    elif order_query == 'date ASC':
        trips.sort(key=lambda t: t.get('date', ''))
    elif order_query == 'total_cost DESC':
        trips.sort(key=lambda t: t.get('total_cost', 0), reverse=True)
    elif order_query == 'total_cost ASC':
        trips.sort(key=lambda t: t.get('total_cost', 0))

    return render_template('my_trips.html', trips=trips)

@app.route('/delete_trip/<int:trip_id>', methods=['POST'])
def delete_trip(trip_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    trips = load_trips()
    new_trips = [t for t in trips if not (t['id'] == trip_id and t['user_id'] == session['user_id'])]
    save_trips(new_trips)
    flash('Trip deleted successfully!')
    return redirect(url_for('my_trips'))

@app.route('/export_trips')
def export_trips():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    trips = load_trips()
    user_trips = [t for t in trips if t['user_id'] == session['user_id']]
    user_trips.sort(key=lambda t: t.get('date', ''), reverse=True)

    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(['Destination', 'People', 'Days', 'Total Cost', 'Date'])

    for trip in user_trips:
        cw.writerow([trip.get('destination', ''), trip.get('people', ''), trip.get('days', ''), trip.get('total_cost', ''), trip.get('date', '')])

    output = make_response(si.getvalue())
    output.headers["Content-Disposition"] = "attachment; filename=my_trips.csv"
    output.headers["Content-type"] = "text/csv"
    return output

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        old_password = request.form['old_password']
        new_password = request.form['new_password']
        users = load_users()
        user = next((u for u in users if u['id'] == session['user_id']), None)

        if user and check_password_hash(user['password'], old_password):
            hashed_new_password = generate_password_hash(new_password)
            user['password'] = hashed_new_password
            save_users(users)
            flash('Password updated successfully!')
        else:
            flash('Incorrect old password.')
            
    return render_template('profile.html')

@app.route('/result', methods=["POST"])
def result():
    people = int(request.form["people"])
    days = int(request.form["days"])
    destination = request.form["destination"]
    food_type = request.form["food"]
    stay_type = request.form["stay"]
    vehicle = request.form["vehicle"]
    trips = int(request.form["trips"])

    data = places_data[destination]

    # Entry Fee Calculation
    total_entry = sum(p["entry_fee"] for p in data["places"]) * people

    # Food Cost
    food_items = data["food"][food_type]
    food_cost = sum(item[1] for item in food_items) * people * days

    # Stay Cost
    stay_cost = data["stay_cost"][stay_type] * (days - 1)

    # Travel Cost
    distance = data["distance"]
    if vehicle == "bike":
        travel_cost = (distance / bike_mileage) * fuel_price
    elif vehicle == "car":
        travel_cost = (distance / car_mileage) * fuel_price
    elif vehicle == "traveller":
        travel_cost = (distance / traveller_mileage) * fuel_price
    elif vehicle == "bus":
        # Approx 1.8 Rs per km per person for round trip
        travel_cost = distance * 1.8 * people

    # Total Cost
    total_cost = total_entry + food_cost + stay_cost + travel_cost
    per_person = total_cost / people
    annual_cost = total_cost * trips

    return render_template("result.html",
                           destination=destination,
                           best_time=data.get("best_time", "All Year Round"),
                           rating=data.get("rating", 4.5),
                           map_url=data["map_url"],
                           coords=data["coords"],
                           people=people,
                           days=days,
                           places=data["places"],
                           food_items=food_items,
                           restaurants=data["restaurants"],
                           stay_names=data["stay_names"][stay_type],
                           stay_type=stay_type,
                           food_cost=food_cost,
                           stay_cost=stay_cost,
                           travel_cost=round(travel_cost),
                           entry_cost=total_entry,
                           total_cost=round(total_cost),
                           per_person=round(per_person),
                           annual_cost=round(annual_cost))

def init_db():
    ensure_data_files()

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
