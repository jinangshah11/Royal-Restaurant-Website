import streamlit as st
from datetime import datetime

# ===================== CONFIG =====================
st.set_page_config(page_title="Royal Restaurant", layout="wide")

SERVICE_CHARGE = 0.05
CGST = 0.025
SGST = 0.025

# ===================== STYLE =====================
st.markdown("""
<style>
html, body { background-color:#0e1117; color:#e6e6e6; }
section[data-testid="stSidebar"] { background-color:#161b22; border-right:1px solid #262730; }
.main .block-container { max-width:1100px; padding-top:1.5rem; }
.hero-title { text-align:center; font-size:48px; font-weight:900; }
.hero-sub { text-align:center; font-size:18px; color:#aaaaaa; margin-bottom:30px; }
.section-title { font-size:32px; font-weight:800; margin-top:30px; margin-bottom:20px; }
.card { background:#161b22; padding:18px; border-radius:12px; border:1px solid #262730; margin-bottom:15px; }
.stButton button { background-color:#161b22; color:#e6e6e6; border:1px solid #444; border-radius:6px; padding:6px 14px; }
.stButton button:hover { background-color:#1f2933; }
</style>
""", unsafe_allow_html=True)

# ===================== MENU DATA =====================
MENU = {
    "Soups": {"Tomato Soup": 120, "Sweet Corn Soup": 130, "Manchow Soup": 150},
    "Starters": {"Paneer Tikka": 260, "Veg Manchurian": 220, "Crispy Corn": 210},
    "Indian Breads": {"Butter Roti": 30, "Butter Naan": 45, "Garlic Naan": 55},
    "Main Course": {"Paneer Butter Masala": 260, "Dal Tadka": 190, "Mix Veg": 210},
    "Desserts": {"Gulab Jamun": 90, "Cheesecake": 220}
}

JAIN_ITEMS = {
    "Tomato Soup", "Sweet Corn Soup", "Paneer Tikka", "Crispy Corn",
    "Butter Roti", "Butter Naan", "Paneer Butter Masala", "Dal Tadka", "Mix Veg",
    "Gulab Jamun", "Cheesecake"
}

# ===================== SESSION STATE =====================
if "mode" not in st.session_state: st.session_state.mode = "Customer"
if "admin_logged_in" not in st.session_state: st.session_state.admin_logged_in = False
if "order" not in st.session_state: st.session_state.order = {}
if "food_type" not in st.session_state: st.session_state.food_type = "Regular"
if "payment_method" not in st.session_state: st.session_state.payment_method = "Cash"
if "reviews" not in st.session_state:
    st.session_state.reviews = [
        {"name": "Ankit Sharma", "rating": 5, "review": "Amazing food quality and very hygienic place."},
        {"name": "Priya Patel", "rating": 4, "review": "Loved the Jain options. Taste was authentic."},
        {"name": "Rahul Mehta", "rating": 5, "review": "Great ambience and delicious vegetarian dishes."}
    ]

if "menu_data" not in st.session_state:
    st.session_state.menu_data = {k: v.copy() for k, v in MENU.items()}

if "order_history" not in st.session_state: st.session_state.order_history = []
if "current_order_status" not in st.session_state: st.session_state.current_order_status = "No active order"
if "reservations" not in st.session_state: st.session_state.reservations = []

# Analytics demo data
if "top_items" not in st.session_state:
    st.session_state.top_items = {"Butter Naan": 420, "Paneer Butter Masala": 310, "Paneer Tikka": 265,
                                  "Garlic Naan": 180, "Gulab Jamun": 195, "Dal Tadka": 170,
                                  "Veg Manchurian": 140, "Sweet Corn Soup": 110,
                                  "Crispy Corn": 95, "Cheesecake": 65}
if "monthly_revenue" not in st.session_state:
    st.session_state.monthly_revenue = {"Jan 2025": 142000, "Feb 2025": 158000, "Mar 2025": 171000,
                                        "Apr 2025": 189000, "May 2025": 204000, "Jun 2025": 218000}
if "category_share" not in st.session_state:
    st.session_state.category_share = {"Main Course": 42, "Indian Breads": 26,
                                       "Starters": 18, "Desserts": 9, "Soups": 5}

# ===================== SIDEBAR =====================
st.sidebar.title("🍽️ Royal Restaurant")
st.session_state.mode = st.sidebar.selectbox("Select Mode", ["Customer", "Admin"])

if st.session_state.mode == "Customer":
    page = st.sidebar.radio("Navigate", ["Home", "Menu", "Reservation", "Gallery", "Reviews", "About"])
else:
    page = "Admin"

# ===================== CUSTOMER PAGES =====================
if page == "Home":
    st.markdown("<div class='hero-title'>Royal Restaurant</div>", unsafe_allow_html=True)
    st.markdown("<div class='hero-sub'>Authentic • Fresh • Premium Dining Experience</div>", unsafe_allow_html=True)
    st.image("https://images.unsplash.com/photo-1552566626-52f8b828add9?w=1200", use_container_width=True)

elif page == "Menu":
    st.markdown("<div class='section-title'>Our Menu</div>", unsafe_allow_html=True)
    st.session_state.food_type = st.selectbox("Select Food Category", ["Regular", "Jain"])
    tab_menu, tab_order, tab_bill = st.tabs(["📖 Menu", "🛒 Order", "🧾 Bill"])

    with tab_menu:
        for category, items in st.session_state.menu_data.items():
            with st.expander(category):
                for item, price in items.items():
                    label = f"{item} (J)" if st.session_state.food_type == "Jain" and item in JAIN_ITEMS else item
                    st.markdown(f"<div class='card'>{label} – ₹{price}</div>", unsafe_allow_html=True)

    with tab_order:
        for category, items in st.session_state.menu_data.items():
            with st.expander(category):
                for item, price in items.items():
                    if st.session_state.food_type == "Jain" and item not in JAIN_ITEMS: continue
                    label = f"{item} (J)" if st.session_state.food_type == "Jain" else item
                    qty = st.number_input(label, 0, 10, 0, key=f"qty_{item}_{st.session_state.food_type}")
                    if qty > 0:
                        st.session_state.order[item] = (qty, price)

    with tab_bill:
        if not st.session_state.order:
            st.warning("Please select items in the Order tab.")
        else:
            subtotal = sum(q * p for q, p in st.session_state.order.values())
            service = subtotal * SERVICE_CHARGE
            cgst = subtotal * CGST
            sgst = subtotal * SGST
            total = subtotal + service + cgst + sgst

            st.markdown("<div class='section-title'>Bill Summary</div>", unsafe_allow_html=True)
            st.markdown(f"### 🥗 Food Category: **{st.session_state.food_type}**")

            st.session_state.payment_method = st.radio(
                "Payment Method",
                ["Cash"],
                horizontal=True,
                index=0
            )

            st.markdown("#### Your Items")
            for item, (q, p) in st.session_state.order.items():
                st.write(f"{item} × {q} = ₹{q * p:,.0f}")

            st.divider()
            st.markdown(f"**Subtotal:** ₹{subtotal:,.0f}")
            st.markdown(f"**Service Charge (5%):** ₹{service:,.0f}")
            st.markdown(f"**GST (CGST + SGST 5%):** ₹{(cgst + sgst):,.0f}")
            st.markdown("---")
            st.markdown(f"### **Grand Total: ₹{total:,.2f}**")

            st.markdown("### Next Steps")
            col_left, col_right = st.columns(2)

            # Button to go back / edit
            if col_left.button("⬅️ Add more items / Edit order", type="primary"):
                st.info("→ Click the **📖 Menu** tab above to continue shopping.")
                st.markdown(
                    """
                    <div style="text-align:center; padding:25px; background:#1f2933; border-radius:12px; margin:20px 0; font-size:18px;">
                        <strong>Switch to the <span style="color:#60a5fa;">📖 Menu</span> tab above</strong><br>
                        to add more items or change your selection!
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            # Place Order button
            place_pressed = col_right.button("✅ Place Order (Cash on delivery)", type="secondary", key="place_order_btn")

            if place_pressed:
                if st.session_state.order:
                    grand_total = total

                    # Save to history (optional - for admin visibility)
                    st.session_state.order_history.append({
                        "items": st.session_state.order.copy(),
                        "total": grand_total,
                        "status": "Pending",
                        "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "payment": "Cash"
                    })

                    # Clear cart
                    st.session_state.order = {}
                    st.session_state.current_order_status = "Pending"

                    st.success("Order placed successfully! Thank you. (Cash on delivery)")
                    st.balloons()

                    # ── Generate CSV content ───────────────────────────────────────
                    import io
                    import csv

                    output = io.StringIO()
                    writer = csv.writer(output)

                    # Header
                    writer.writerow(["Royal Restaurant Bill"])
                    writer.writerow(["Date/Time", datetime.now().strftime("%Y-%m-%d %H:%M")])
                    writer.writerow(["Food Category", st.session_state.food_type])
                    writer.writerow(["Payment Method", "Cash on Delivery"])
                    writer.writerow([])  # empty line

                    # Items table header
                    writer.writerow(["Item", "Quantity", "Price per unit (₹)", "Total (₹)"])

                    # Items rows
                    for item, (qty, price) in st.session_state.order_history[-1]["items"].items():
                        writer.writerow([item, qty, f"{price:,.0f}", f"{qty * price:,.0f}"])

                    writer.writerow([])
                    writer.writerow(["Subtotal", "", "", f"{subtotal:,.0f}"])
                    writer.writerow(["Service Charge (5%)", "", "", f"{service:,.0f}"])
                    writer.writerow(["GST (5%)", "", "", f"{cgst + sgst:,.0f}"])
                    writer.writerow(["Grand Total", "", "", f"{grand_total:,.0f}"])

                    csv_content = output.getvalue()
                    output.close()

                    # Download button appears only after placing order
                    st.download_button(
                        label="📄 Download Bill as CSV",
                        data=csv_content,
                        file_name=f"royal_restaurant_bill_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                        mime="text/csv",
                        key="download_bill_csv",
                        help="Save your bill for reference"
                    )

                    st.info("Your cart is now empty. Start a new order from the Menu tab.")
                    st.rerun()
                else:
                    st.warning("No items in your order.")
                
elif page == "Reservation":
    st.markdown("<div class='section-title'>Reserve a Table</div>", unsafe_allow_html=True)
    with st.form("reservation_form", clear_on_submit=True):
        name = st.text_input("Full Name", placeholder="John Doe")
        phone = st.text_input("Phone Number", placeholder="98765 43210")
        guests = st.slider("Number of Guests", 1, 12, 2)
        res_date = st.date_input("Date")
        res_time = st.time_input("Preferred Time")
        if st.form_submit_button("Confirm Reservation", type="primary"):
            if name.strip() and phone.strip():
                st.session_state.reservations.append({
                    "name": name.strip(),
                    "phone": phone.strip(),
                    "guests": guests,
                    "date": str(res_date),
                    "time": str(res_time),
                    "status": "Pending",
                    "submitted": datetime.now().strftime("%Y-%m-%d %H:%M")
                })
                st.success("Reservation request received! We'll confirm shortly.")
                st.balloons()
            st.info("We'll review it shortly and confirm via WhatsApp call/SMS within 30 minutes.")
        st.markdown("You can check your status later by visiting this page again (use same phone number).")

        # Show current status of their latest reservation
        if "reservations" in st.session_state and st.session_state.reservations:
            latest = st.session_state.reservations[-1]
            if latest["phone"] == phone.strip():
                st.markdown("**Your current reservation status:**")
                if latest["status"] == "Pending":
                    st.warning("⏳ Pending – under review")
                elif latest["status"] == "Confirmed":
                    st.success("✅ Confirmed! See you soon.")
                elif latest["status"] == "Rejected":
                    st.error("❌ Not accepted (reason: " + latest.get("reason", "not specified") + ")")
                st.markdown(f"Date: {latest['date']} | Time: {latest['time']}")
        else:
            st.error("Name and phone are required.")

elif page == "Gallery":
    st.markdown("<div class='section-title'>Vegetarian Food Gallery</div>", unsafe_allow_html=True)
    imgs = [
        "https://images.getrecipekit.com/20221019105927-gulab-20jamun.jpg?aspect_ratio=16:9&quality=90&",
        " https://www.indianhealthyrecipes.com/wp-content/uploads/2014/11/paneer-butter-masala-recipe-2.jpg",
        " https://sinfullyspicy.com/wp-content/uploads/2023/12/1200-by-1200-images-1.jpg",
        "https://natashaskitchen.com/wp-content/uploads/2020/05/Pefect-Cheesecake-7.jpg ",
        " https://makeitskinnyplease.com/wp-content/uploads/2022/07/tomato-and-sweet-corn-soup-in-two-bowls-garnished.jpg",
        " https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTQGwVCZeNNx5-_CDWHPJvTZZ1shzw_MyFG_g&s ",
        " https://shwetainthekitchen.com/wp-content/uploads/2023/03/mixed-vegetable-curry.jpg " ,
        " https://hostthetoast.com/wp-content/uploads/2018/08/naan-202-320x320-1.jpg ", 
        " https://www.indianhealthyrecipes.com/wp-content/uploads/2021/07/veg-manchurian.jpg " ,
        " https://www.indianveggiedelight.com/wp-content/uploads/2021/08/air-fryer-paneer-tikka-featured.jpg " ,
    ]
    cols = st.columns(3)
    for i, img in enumerate(imgs):
        cols[i % 3].image(img, use_container_width=True)

elif page == "Reviews":
    st.markdown("<div class='section-title'>Customer Reviews</div>", unsafe_allow_html=True)
    for r in st.session_state.reviews:
        st.markdown(f"<div class='card'><b>{r['name']}</b><br>{'⭐'*r['rating']}<br>{r['review']}</div>", unsafe_allow_html=True)
    with st.form("review_form"):
        name = st.text_input("Your Name")
        rating = st.slider("Rating", 1, 5, 5)
        review = st.text_area("Your Review")
        if st.form_submit_button("Submit Review"):
            if name and review:
                st.session_state.reviews.append({"name": name, "rating": rating, "review": review})
                st.success("Review submitted!")
                st.rerun()

elif page == "About":
    st.markdown("<div class='section-title'>About Us</div>", unsafe_allow_html=True)
    
    st.write("**Royal Restaurant**")
    st.write("Pure Vegetarian • Authentic Indian & Jain Cuisine")
    
    st.markdown("""
    📍 **Address**  
    Royal Restaurant  
    Near Law Garden, Ellisbridge  
    Ahmedabad, Gujarat 380006, India
    """)
    
    st.markdown("""
    📞 **Contact**  
    Phone: **+91 79 2640 1234**  
    Mobile / WhatsApp: **+91 98250 12345**  
    Email: **royalrestaurant.ahmedabad@gmail.com**
    """)
    
    st.markdown("""
    🕒 **Operating Hours**  
    Monday – Sunday: 11:00 AM – 11:00 PM  
    Lunch: 11:00 AM – 3:30 PM  
    Dinner: 7:00 PM – 11:00 PM
    """)
    
    # Map (already present)
    st.map({"lat": [23.0225], "lon": [72.5714]})
    st.caption("📍 Near Law Garden, Ahmedabad")

# ===================== ADMIN PAGE =====================
elif page == "Admin":

    if not st.session_state.admin_logged_in:
        st.markdown("<div class='section-title'>Admin Login</div>", unsafe_allow_html=True)
        with st.form("admin_login_form"):
            col1, col2 = st.columns([3, 2])
            with col1: uid = st.text_input("Admin ID", placeholder="admin")
            with col2: pwd = st.text_input("Password", type="password", placeholder="admin123")
            if st.form_submit_button("Login", type="primary"):
                if uid.strip() == "admin" and pwd == "admin123":
                    st.session_state.admin_logged_in = True
                    st.rerun()
                else:
                    st.error("Invalid credentials", icon="🚫")
    else:  # ← this is after successful login
        st.markdown("<div class='section-title'>Admin Dashboard</div>", unsafe_allow_html=True)
        st.success("Welcome back, Administrator", icon="👑")

        tab_orders, tab_reservations, tab_menu, tab_reviews, tab_analytics = st.tabs(
            ["📋 Orders", "📅 Reservations", "🍽️ Menu", "⭐ Reviews", "📊 Analytics"]
        )  

        # ── ORDERS TAB ───────────────────────────────────────────────
        with tab_orders:
            st.subheader("Orders Management")
            st.caption("Session state only – data resets when app restarts")

            # Today's Summary
            st.markdown("#### Today's Summary")
            if not st.session_state.order_history:
                st.info("No orders recorded yet")
            else:
                count = len(st.session_state.order_history)
                revenue = sum(o["total"] for o in st.session_state.order_history)
                items_count = {}
                for o in st.session_state.order_history:
                    for item, (q, _) in o["items"].items():
                        items_count[item] = items_count.get(item, 0) + q
                top_item = max(items_count, key=items_count.get, default="None")

                cols = st.columns(3)
                cols[0].metric("Orders Today", count)
                cols[1].metric("Revenue ₹", f"{revenue:,.0f}")
                cols[2].metric("Top Item", top_item)

            st.divider()

            # Current order + status
            st.markdown("#### Current Active Order")
            current = st.session_state.get("order", {})
            if not current:
                st.info("No items in current order yet")
            else:
                sub = sum(q * p for q, p in current.values())
                serv = sub * SERVICE_CHARGE
                tax = sub * (CGST + SGST)
                grand = sub + serv + tax

                st.write(f"**Status:** {st.session_state.current_order_status}")

                for item, (q, p) in current.items():
                    st.write(f"• {item} × {q} = ₹{q*p:,.0f}")

                st.write(f"**Subtotal:** ₹{sub:,.0f}")
                st.write(f"**Service + Taxes:** ₹{(serv + tax):,.0f}")
                st.write(f"**Grand Total:** ₹{grand:,.0f}")

                status_list = ["Pending", "Preparing", "Ready", "Delivered", "Cancelled"]
                idx = 0
                if "No" not in st.session_state.current_order_status:
                    try:
                        idx = status_list.index(st.session_state.current_order_status)
                    except ValueError:
                        pass

                new_status = st.selectbox("Update status", status_list, index=idx)

                c1, c2 = st.columns(2)
                if c1.button("Apply Status", type="primary"):
                    st.session_state.current_order_status = new_status
                    if new_status in ["Delivered", "Cancelled"]:
                        st.session_state.order_history.append({
                            "items": current.copy(),
                            "total": grand,
                            "status": new_status,
                            "time": "Just now"
                        })
                        st.session_state.order = {}
                        st.session_state.current_order_status = "No active order"
                        st.success(f"Order marked **{new_status}** → added to history")
                    else:
                        st.success(f"Status changed to **{new_status}**")
                    st.rerun()

                if c2.button("Clear Current Order", type="secondary"):
                    st.session_state.order = {}
                    st.session_state.current_order_status = "No active order"
                    st.rerun()

            st.divider()

            # Order History
            st.markdown("#### Order History")
            if not st.session_state.order_history:
                st.info("No completed orders yet")
            else:
                for i, order in enumerate(reversed(st.session_state.order_history[-10:])):
                    emoji = "✅" if order["status"] == "Delivered" else "❌" if order["status"] == "Cancelled" else "⏳"
                    with st.expander(f"{emoji} Order {len(st.session_state.order_history)-i} – ₹{order['total']:,.0f}"):
                        for item, (q, p) in order["items"].items():
                            st.write(f"• {item} × {q} = ₹{q*p:,.0f}")
                        st.caption(order.get("time", "—"))

                if st.button("Clear History"):
                    if st.button("Confirm (cannot undo)"):
                        st.session_state.order_history = []
                        st.rerun()
#############################################################
        with tab_reservations:
            st.subheader("Table Reservations")
            if not st.session_state.reservations:
                st.info("No reservations received yet.")
            else:
                today_str = datetime.now().strftime("%Y-%m-%d")
                today_count = sum(1 for r in st.session_state.reservations if r["date"] == today_str)
                st.metric("Reservations Today", today_count)
                st.caption(f"Total reservations: {len(st.session_state.reservations)}")
                st.divider()

                for i, res in enumerate(st.session_state.reservations):
                    with st.expander(f"{res['date']} {res['time']} – {res['name']} ({res['guests']} guests)"):
                        st.write(f"**Phone:** {res['phone']}")
                        st.write(f"**Submitted:** {res['submitted']}")
                        st.write(f"**Status:** {res['status']}")

                        cols = st.columns(3)
                        if cols[0].button("✅ Confirm", key=f"conf_res_{i}", type="primary"):
                            st.session_state.reservations[i]["status"] = "Confirmed"
                            st.rerun()
                        if cols[1].button("❌ Reject", key=f"rej_res_{i}", type="primary"):
                            st.session_state.reservations[i]["status"] = "Rejected"
                            st.rerun()
                        if cols[2].button("🗑 Delete", key=f"del_res_{i}"):
                            st.session_state.reservations.pop(i)
                            st.rerun()

                if st.button("Clear All Reservations", type="secondary"):
                    if st.button("Confirm – delete everything?", type="primary"):
                        st.session_state.reservations = []
                        st.rerun()
            # ── MENU TAB ─────────────────────────────────────────────────
        with tab_menu:
            st.subheader("Menu Management")

            with st.expander("➕ Create New Category"):
                new_cat_name = st.text_input("Category name")
                if st.button("Create Category", type="primary") and new_cat_name.strip():
                    cat = new_cat_name.strip().title()
                    if cat not in st.session_state.menu_data:
                        st.session_state.menu_data[cat] = {}
                        st.success(f"Category **{cat}** created")
                        st.rerun()
                    else:
                        st.warning("Category already exists")

            for cat in list(st.session_state.menu_data.keys()):
                with st.expander(f"{cat} ({len(st.session_state.menu_data[cat])} items)"):
                    confirm_key = f"confirm_del_cat_{cat}"
                    if st.button("🗑 Delete Category", key=f"delcat_{cat}", type="primary"):
                        if st.session_state.get(confirm_key, False):
                            del st.session_state.menu_data[cat]
                            st.success(f"Category **{cat}** deleted")
                            st.rerun()
                        else:
                            st.session_state[confirm_key] = True
                            st.warning("Click again to confirm permanent deletion")
                            st.rerun()

                    if st.session_state.get(confirm_key, False):
                        if st.button("Cancel"):
                            st.session_state.pop(confirm_key, None)
                            st.rerun()

                    for item in list(st.session_state.menu_data[cat].keys()):
                        cols = st.columns([5, 2.5, 1])
                        cols[0].markdown(f"**{item}**")
                        new_price = cols[1].number_input(
                            "Price ₹",
                            value=float(st.session_state.menu_data[cat][item]),
                            min_value=0.0,
                            step=5.0,
                            key=f"price_{cat}_{item.replace(' ','_')}"
                        )
                        if new_price != st.session_state.menu_data[cat][item]:
                            st.session_state.menu_data[cat][item] = new_price

                        if cols[2].button("🗑", key=f"delitem_{cat}_{item}"):
                            del st.session_state.menu_data[cat][item]
                            st.rerun()

                    st.divider()
                    col1, col2 = st.columns([5, 3])
                    new_item_name = col1.text_input("New item name", key=f"newitem_{cat}")
                    new_item_price = col2.number_input("Price ₹", min_value=0.0, step=10.0, key=f"newprice_{cat}")
                    if st.button("Add Item", key=f"additem_{cat}") and new_item_name.strip():
                        name_clean = new_item_name.strip()
                        if name_clean not in st.session_state.menu_data[cat]:
                            st.session_state.menu_data[cat][name_clean] = new_item_price
                            st.success(f"Added **{name_clean}**")
                            st.rerun()
                        else:
                            st.error("Item already exists in this category")

        # ── REVIEWS TAB ──────────────────────────────────────────────
        with tab_reviews:
            st.subheader("Customer Reviews")
            if not st.session_state.reviews:
                st.info("No reviews yet")
            else:
                for idx, rev in enumerate(st.session_state.reviews):
                    with st.container(border=True):
                        col1, col2 = st.columns([8, 1])
                        col1.markdown(f"**{rev['name']}**   {'⭐' * rev['rating']}\n\n{rev['review']}")
                        if col2.button("🗑", key=f"delrev_{idx}"):
                            st.session_state.reviews.pop(idx)
                            st.rerun()

        # ── ANALYTICS TAB ────────────────────────────────────────────
        with tab_analytics:
            st.subheader("Analytics – Demo Data")
            chart_type = st.selectbox(
                "Select chart",
                ["Top Selling Items", "Monthly Revenue (Line)", "Monthly Revenue (Area)", "Category Share"]
            )

            if chart_type == "Top Selling Items":
                st.bar_chart(st.session_state.top_items, height=420, use_container_width=True)
            elif chart_type == "Monthly Revenue (Line)":
                st.line_chart(st.session_state.monthly_revenue, height=400, use_container_width=True)
            elif chart_type == "Monthly Revenue (Area)":
                st.area_chart(st.session_state.monthly_revenue, height=400, use_container_width=True)
            elif chart_type == "Category Share":
                st.bar_chart(st.session_state.category_share, height=380, use_container_width=True)

        # Logout
        st.markdown("---")
        if st.button("Logout", type="secondary"):
            st.session_state.admin_logged_in = False
            st.rerun()