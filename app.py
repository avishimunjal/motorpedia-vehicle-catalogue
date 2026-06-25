from flask import Flask, request, render_template
from db import get_connection
from queries import inventory_query, image_query
from datetime import datetime

app = Flask(__name__)


# =========================
# HOME PAGE
# =========================
@app.route("/")
def home():
    return render_template("index.html")


# =========================
# SEARCH FILTER
# =========================
@app.route("/search", methods=["POST"])
def search():

    make = request.form.get("make")
    min_price = request.form.get("min_price")
    max_price = request.form.get("max_price")
    fuel = request.form.get("fuel")
    transmission = request.form.get("transmission")
    colour = request.form.get("colour")

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        # ✅ UPDATED QUERY WITH IMAGE + BASIC DETAILS
        query = """
        SELECT 
            cm.id,
            cm.car_price,
            cm.make_year,
            cm.km_driven,
            cm.fuel_type,
            cm.colour,

            (SELECT make FROM master_car_makes WHERE id = cm.brand_id) AS make,
            (SELECT group_name FROM master_car_models WHERE id = cm.model_id) AS model,

            (SELECT image_url 
             FROM used_car_image_mapper 
             WHERE usedcar_id = cm.id 
             AND status = '1'
             LIMIT 1) AS image_url

        FROM used_car cm
        WHERE cm.status = '1'
        """

        params = []

        # =========================
        # FILTERS (ALL OPTIONAL)
        # =========================

        if make:
            query += " AND cm.brand_id = %s"
            params.append(make)

        if min_price:
            query += " AND cm.car_price >= %s"
            params.append(min_price)

        if max_price:
            query += " AND cm.car_price <= %s"
            params.append(max_price)

        if fuel:
            query += " AND cm.fuel_type = %s"
            params.append(fuel)

        if transmission:
            query += " AND cm.transmission_id = %s"
            params.append(transmission)

        if colour:
            query += " AND cm.colour = %s"
            params.append(colour)

        # Execute
        cursor.execute(query, params)
        cars = cursor.fetchall()

        return render_template("results.html", cars=cars)

    except Exception as e:
        print("ERROR:", str(e))
        return str(e)

    finally:
        cursor.close()
        conn.close()


# =========================
# CAR DETAIL PAGE
# =========================
@app.route("/car/<int:car_id>")
def car_detail(car_id):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        # Full data
        cursor.execute(inventory_query, (car_id,))
        car = cursor.fetchone()

        if not car:
            return "Car not found"

        # Images
        cursor.execute(image_query, (car_id,))
        images = cursor.fetchall()

        all_images = []
        for img in images:
            if img.get("image_url"):
                all_images.append(img.get("image_url"))

        main_image = all_images[0] if all_images else None
        gallery_images = all_images[1:]

        return render_template(
            "car_detail.html",
            car=car,
            main_image=main_image,
            gallery_images=gallery_images
        )

    except Exception as e:
        print("ERROR:", str(e))
        return str(e)

    finally:
        cursor.close()
        conn.close()


# =========================
# PDF GENERATION (UNCHANGED)
# =========================
@app.route("/generate-pdf")
def generate_pdf():

    car_id = request.args.get("car_id")

    if not car_id:
        return "Please provide car_id"

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(inventory_query, (car_id,))
        car = cursor.fetchone()

        if not car:
            return "Car not found"

        cursor.execute(image_query, (car_id,))
        images = cursor.fetchall()

        all_images = []
        for img in images:
            if img.get("image_url"):
                all_images.append(img.get("image_url"))

        main_image = all_images[0] if all_images else None
        gallery_images = all_images[1:]

        return render_template(
            "car_template.html",
            car=car,
            main_image=main_image,
            gallery_images=gallery_images,
            current_date=datetime.now().strftime("%d %b %Y")
        )

    except Exception as e:
        print("ERROR:", str(e))
        return str(e)

    finally:
        cursor.close()
        conn.close()


# =========================
# RUN APP
# =========================
if __name__ == "__main__":
    app.run(debug=True, port=5001)