import streamlit as st
import requests
import time
from datetime import datetime

# Configuration
DRONE_API_URL = "https://httpbin.org"
NOTIFICATION_API_URL = "https://httpbin.org/post"
ORDER_SYSTEM_URL = "https://httpbin.org/put"
SHOP_GPS = {"latitude": 24.7136, "longitude": 46.6753}

# Flower catalog
FLOWERS = {
    "Roses": {
        "price": 300,
        "image": "https://ts3.mm.bing.net/th?id=OIP.HNvhofktIhYzGJF1hMn1eQHaHa&pid=15.1",
        "eta": "15–30 minutes"
    },
    "Tulips": {
        "price": 200,
        "image": "https://ts1.mm.bing.net/th?id=OIP.Qj_rPjKYdEI_rN1SqneV6QHaHa&pid=15.1",
        "eta": "20–35 minutes"
    },
    "Lilies": {
        "price": 150,
        "image": "https://ts2.mm.bing.net/th?id=OIP.g3J6ZZqdoJbleFq8j0lsGwHaHa&pid=15.1",
        "eta": "25–40 minutes"
    },
    "Orchids": {
        "price": 100,
        "image": "https://ts1.mm.bing.net/th?id=OIP.RBtEAospgbHdWfVyjXFvwwHaLG&pid=15.1",
        "eta": "30–45 minutes"
    }
}

st.set_page_config(page_title="Drone Flower Delivery", page_icon="🌸")
st.title("🌸 Drone Flower Delivery System")

# Step 1: Receive Order
with st.form("order_form"):
    flower_type = st.selectbox("Choose Your Flower Bundle", list(FLOWERS.keys()))
    quantity = st.number_input("Quantity (bundles)", min_value=1, step=1)
    customer_email = st.text_input("Customer Email")
    customer_phone = st.text_input("Customer Phone")
    customer_lat = st.number_input("Customer Latitude", format="%.6f")
    customer_lon = st.number_input("Customer Longitude", format="%.6f")
    submitted = st.form_submit_button("Place Order")

if submitted:
    order_id = f"ORD-{int(time.time())}"
    flower_info = FLOWERS[flower_type]
    total_price = flower_info["price"] * quantity

    st.image(flower_info["image"], caption=f"{flower_type} Bundle", width=200)
    st.write(f"💐 Price per bundle: ${flower_info['price']}")
    st.write(f"🧾 Total price: ${total_price}")
    st.write(f"⏱️ Estimated delivery time: {flower_info['eta']}")
    st.success(f"Order ID: {order_id}")

    # Step 2: Assign Drone
    assign_payload = {
        "orderId": order_id,
        "flowerType": flower_type,
        "quantity": quantity
    }
    try:
        assign_response = requests.post(f"{DRONE_API_URL}/post", json=assign_payload)
        assign_response.raise_for_status()
        drone_id = assign_response.json().get("json", {}).get("orderId", "DRONE-001")
        st.write(f"🚁 Assigned Drone ID: {drone_id}")
    except requests.exceptions.RequestException as e:
        st.error(f"🚨 Failed to assign drone: {e}")
        st.stop()

    # Step 3: Send Pickup Command
    pickup_payload = {
        "droneId": drone_id,
        "orderId": order_id,
        "pickupLocation": SHOP_GPS
    }
    try:
        requests.post(f"{DRONE_API_URL}/post", json=pickup_payload)
        st.write("📦 Pickup command sent to drone.")
    except requests.exceptions.RequestException as e:
        st.error(f"🚨 Pickup failed: {e}")
        st.stop()

    # Step 4: Simulate Pickup Confirmation
    with st.spinner("Waiting for pickup confirmation..."):
        time.sleep(3)
    st.success("✅ Flowers picked up by drone.")

    # Step 5: Send Delivery Command
    delivery_payload = {
        "droneId": drone_id,
        "orderId": order_id,
        "deliveryLocation": {
            "latitude": customer_lat,
            "longitude": customer_lon
        }
    }
    try:
        requests.post(f"{DRONE_API_URL}/post", json=delivery_payload)
        st.write("🚚 Delivery command sent to drone.")
    except requests.exceptions.RequestException as e:
        st.error(f"🚨 Delivery failed: {e}")
        st.stop()

    # Step 6: Track Drone
    gps_coordinates = {"latitude": customer_lat, "longitude": customer_lon}
    st.map([gps_coordinates])

    # Step 7: Simulate Delivery Confirmation
    with st.spinner("Waiting for delivery confirmation..."):
        time.sleep(3)
    st.success("🎉 Delivery confirmed!")

    # Step 8: Notify Customer
    notify_payload = {
        "customerEmail": customer_email,
        "customerPhone": customer_phone,
        "orderId": order_id,
        "message": "Your flower delivery has been successfully completed! Thank you for your order.",
        "deliveryTime": datetime.utcnow().isoformat()
    }
    try:
        requests.post(NOTIFICATION_API_URL, json=notify_payload)
        st.write("📨 Customer notified.")
    except requests.exceptions.RequestException as e:
        st.error(f"🚨 Notification failed: {e}")

    # Step 9: Update Order Status
    update_payload = {
        "status": "delivered",
        "deliveredAt": datetime.utcnow().isoformat(),
        "droneId": drone_id,
        "gpsCoordinates": gps_coordinates
    }
    try:
        requests.put(ORDER_SYSTEM_URL, json=update_payload)
        st.write("📋 Order status updated.")
    except requests.exceptions.RequestException as e:
        st.error(f"🚨 Order update failed: {e}")

    # Step 10: Return Confirmation
    st.success("🌸 Order completed and logged successfully.")
