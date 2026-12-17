import streamlit as st
import pandas as pd
import re
from datetime import date

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Solopreneur OS",
    page_icon="🧁",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# CUSTOM FRONTEND DESIGN
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700;800&display=swap');

.stApp {
    background: #fff9f6;
    font-family: 'DM Sans', sans-serif;
    color: #49343d;
}

.block-container {
    max-width: 1350px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1 {
    font-family: 'Playfair Display', serif !important;
    color: #8e4264 !important;
    font-size: 42px !important;
}

h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: #81425e !important;
}

p, label {
    color: #644b55;
}

.hero {
    background: linear-gradient(120deg, #f8dce7, #fff0e7);
    padding: 28px 32px;
    border-radius: 22px;
    border: 1px solid #f0d3df;
    margin-bottom: 25px;
}

.hero h2 {
    font-family: 'Playfair Display', serif;
    color: #873d61;
    font-size: 29px;
    margin: 0;
}

.hero p {
    margin: 8px 0 0 0;
    color: #875b6e;
    font-size: 15px;
}

[data-testid="stMetric"] {
    background: white;
    border: 1px solid #f1dce4;
    padding: 20px;
    border-radius: 18px;
    box-shadow: 0 5px 18px rgba(130, 70, 95, 0.06);
}

[data-testid="stMetricLabel"] {
    color: #956078 !important;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #9c4e70 !important;
    font-weight: 800;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: #f9eaf0;
    padding: 9px;
    border-radius: 15px;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 10px;
    padding: 10px 16px;
    color: #87546b;
    font-weight: 700;
}

.stTabs [aria-selected="true"] {
    background: #bd6b8c !important;
    color: white !important;
}

.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(120deg, #cf7c9d, #aa557b);
    color: white !important;
    border: none;
    border-radius: 11px;
    padding: 10px 20px;
    font-weight: 700;
    transition: 0.2s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #98486d;
    transform: translateY(-2px);
}

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    border-radius: 10px;
    border: 1px solid #eacbd8;
    background: white;
}

.stSelectbox div[data-baseweb="select"] {
    border-radius: 10px;
}

[data-testid="stExpander"] {
    background: white;
    border: 1px solid #f0d8e2;
    border-radius: 14px;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background: white;
    border-radius: 16px;
    border-color: #f0d8e2;
}

[data-testid="stSidebar"] {
    background: #fbedf2;
    border-right: 1px solid #f0d8e2;
}

.stProgress > div > div > div {
    background: linear-gradient(90deg, #e9a9c0, #b85f86);
}

[data-testid="stDataFrame"] {
    border: 1px solid #f0d8e2;
    border-radius: 12px;
}

hr {
    border-color: #efd9e2;
}

[data-testid="stAlert"] {
    border-radius: 12px;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# BUSINESS SETTINGS
# =====================================================

PRICE = {
    "Chocolate truffle cake": 800,
    "Red velvet cake": 950,
    "Brownie": 60,
    "Cupcake": 50,
    "Cookie jar": 350
}

REPEAT_CUSTOMERS = {"Anjali", "Farhan", "Kavya"}

CAKE_PRODUCTS = {
    "Chocolate truffle cake",
    "Red velvet cake"
}

CAPACITY_KG = 4.0

BUSINESS_DATE = date(2026, 12, 16)


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def make_item(product, qty, eggless=False):
    return {
        "product": product,
        "qty": qty,
        "eggless": eggless
    }


def item_amount(product, qty, eggless=False):

    if product in CAKE_PRODUCTS:
        return qty * (
            PRICE[product] + (100 if eggless else 0)
        )

    if product == "Cupcake":
        boxes, singles = divmod(int(qty), 6)
        return boxes * 270 + singles * 50

    return qty * PRICE[product]


def calculate_order(order):

    subtotal = sum(
        item_amount(
            item["product"],
            item["qty"],
            item.get("eggless", False)
        )
        for item in order["items"]
    )

    discount = (
        round(subtotal * 0.10)
        if order["customer"] in REPEAT_CUSTOMERS
        else 0
    )

    discounted_total = subtotal - discount

    delivery = (
        0
        if order["fulfillment"] == "Pickup"
        or discounted_total >= 1500
        else 80
    )

    total = discounted_total + delivery

    due = max(0, total - order["paid"])

    return subtotal, discount, delivery, total, due


def cake_kg(order):

    return sum(
        item["qty"]
        for item in order["items"]
        if item["product"] in CAKE_PRODUCTS
    )


# =====================================================
# INITIAL ORDER DATA
# UPDATED WITH WEDNESDAY EVENING MESSAGES
# =====================================================

def initial_orders():

    return [

        # ROHIT - FULL PAYMENT RECEIVED
        {
            "id": "R001",
            "customer": "Rohit",
            "items": [
                make_item("Red velvet cake", 0.5, True),
                make_item("Cupcake", 12)
            ],
            "date": "2026-12-18",
            "fulfillment": "Delivery",
            "location": "HSR",
            "status": "Paid in full",
            "paid": 1145
        },

        # KAVYA - EXISTING ORDER
        {
            "id": "R002",
            "customer": "Kavya",
            "items": [
                make_item("Chocolate truffle cake", 2),
                make_item("Brownie", 12)
            ],
            "date": "2026-12-17",
            "fulfillment": "Delivery",
            "location": "Jayanagar 4th Block",
            "status": "Provisional - confirm timing",
            "paid": 1000
        },

        # IMRAN - MODIFIED FROM 1.5 KG TO 2 KG
        {
            "id": "R003",
            "customer": "Imran",
            "items": [
                make_item("Red velvet cake", 2)
            ],
            "date": "2026-12-17",
            "fulfillment": "Pickup",
            "location": "",
            "status": "Provisional - confirm timing",
            "paid": 0
        },

        # DIVYA - DUPLICATE MESSAGE COUNTED ONCE
        {
            "id": "R004",
            "customer": "Divya",
            "items": [
                make_item("Cookie jar", 3),
                make_item("Cupcake", 10)
            ],
            "date": "2026-12-19",
            "fulfillment": "Delivery",
            "location": "Koramangala",
            "status": "Accepted",
            "paid": 0
        },

        # ANJALI - CANCELLED
        {
            "id": "R005",
            "customer": "Anjali",
            "items": [
                make_item("Chocolate truffle cake", 1)
            ],
            "date": "2026-12-17",
            "fulfillment": "Pickup",
            "location": "",
            "status": "Cancelled",
            "paid": 0
        },

        # NEHA - NEW ORDER
        {
            "id": "R006",
            "customer": "Neha",
            "items": [
                make_item("Chocolate truffle cake", 1)
            ],
            "date": "2026-12-17",
            "fulfillment": "Delivery",
            "location": "JP Nagar",
            "status": "Provisional - confirm timing",
            "paid": 0
        }
    ]


# =====================================================
# WHATSAPP MESSAGE PARSER
# =====================================================

def parse_whatsapp(raw):

    messages = []

    for line in raw.splitlines():

        line = line.strip()

        if not line:
            continue

        match = re.match(
            r"^\s*(?:\d+\.\s*)?(?:(\d{1,2}:\d{2})\s+)?([A-Za-z]+)\s*:\s*(.*)$",
            line
        )

        if match:
            messages.append({
                "customer": match.group(2).title(),
                "body": match.group(3).strip()
            })

    results = []
    seen = set()

    for msg in messages:

        name = msg["customer"]
        body = msg["body"]
        low = body.lower()

        if "cancel" in low:

            results.append({
                "customer": name,
                "type": "Cancellation",
                "summary": "Customer requested cancellation",
                "status": "Match existing order",
                "details": body
            })

            continue

        if "same as last time" in low:

            results.append({
                "customer": name,
                "type": "Ambiguous",
                "summary": "Previous order details required",
                "status": "Ask customer",
                "details": body
            })

            continue

        if "gluten free" in low or "gluten-free" in low:

            results.append({
                "customer": name,
                "type": "Enquiry",
                "summary": "Gluten-free availability question",
                "status": "Reply required",
                "details": body
            })

            continue

        if "paid" in low or "advance" in low or "gpay" in low:

            amount_match = re.search(r"(\d[\d,]*)", low)

            amount = (
                int(amount_match.group(1).replace(",", ""))
                if amount_match else None
            )

            results.append({
                "customer": name,
                "type": "Payment",
                "summary": (
                    f"Payment update: ₹{amount}"
                    if amount else "Payment amount unclear"
                ),
                "status": "Update existing bill",
                "details": body,
                "amount": amount
            })

            continue

        if "today" in low or "tonight" in low:

            results.append({
                "customer": name,
                "type": "Same-day request",
                "summary": "Violates 24-hour notice rule",
                "status": "Reject and offer later date",
                "details": body
            })

            continue

        items = []

        cake_patterns = [
            (
                r"(\d+(?:\.\d+)?)\s*kg\s*(?:of\s*)?(?:chocolate\s+truffle|choco(?:late)?\s+truffle|chocolate)\s*(?:cake)?",
                "Chocolate truffle cake"
            ),
            (
                r"(half|one\s+and\s+a\s+half|one\s+half|\d+(?:\.\d+)?)\s*(?:kg\s*)?(?:red\s+velvet)",
                "Red velvet cake"
            )
        ]

        for pattern, product in cake_patterns:

            match = re.search(pattern, low)

            if match:

                value = match.group(1)

                if value in ("half", "one half"):
                    qty = 0.5

                elif value == "one and a half":
                    qty = 1.5

                else:
                    qty = float(value)

                items.append(
                    make_item(
                        product,
                        qty,
                        product == "Red velvet cake"
                        and "eggless" in low
                    )
                )

        brownie = re.search(r"(\d+)\s*brownies?", low)
        cupcake = re.search(r"(\d+)\s*cupcakes?", low)
        jars = re.search(r"(\d+)\s*cookie\s*jars?", low)

        if brownie:
            items.append(
                make_item("Brownie", int(brownie.group(1)))
            )

        if cupcake:
            items.append(
                make_item("Cupcake", int(cupcake.group(1)))
            )

        if jars:
            items.append(
                make_item("Cookie jar", int(jars.group(1)))
            )

        if not items:

            results.append({
                "customer": name,
                "type": "Unrecognized",
                "summary": "Product or quantity not identified",
                "status": "Manual review",
                "details": body
            })

            continue

        if re.search(r"\b(tomorrow|tmr)\b", low):
            order_date = "2026-12-17"

        elif re.search(r"\bfri(day)?\b", low):
            order_date = "2026-12-18"

        elif re.search(r"\bsat(urday)?\b", low):
            order_date = "2026-12-19"

        else:
            order_date = None

        if not order_date:

            results.append({
                "customer": name,
                "type": "Order candidate",
                "summary": "Date unclear",
                "status": "Ask customer",
                "details": body
            })

            continue

        if "pickup" in low:
            fulfillment = "Pickup"

        elif "deliver" in low:
            fulfillment = "Delivery"

        else:

            results.append({
                "customer": name,
                "type": "Order candidate",
                "summary": "Pickup or delivery unclear",
                "status": "Ask customer",
                "details": body
            })

            continue

        location = ""

        for area in [
            "HSR",
            "Jayanagar 4th Block",
            "Koramangala",
            "JP Nagar"
        ]:

            if area.lower() in low:
                location = area

        signature = (
            name,
            order_date,
            str(items),
            fulfillment,
            location
        )

        if signature in seen:

            results.append({
                "customer": name,
                "type": "Duplicate",
                "summary": "Duplicate message ignored",
                "status": "Not imported",
                "details": body
            })

            continue

        seen.add(signature)

        results.append({
            "customer": name,
            "type": "Order candidate",
            "summary": str(items),
            "status": "Review before import",
            "details": body,
            "items": items,
            "date": order_date,
            "fulfillment": fulfillment,
            "location": location
        })

    return results


# =====================================================
# INITIALIZE SESSION DATA
# =====================================================

# Use a new key so the updated seed data is loaded
# even if the previous version of the app was running.

if "orders_v2" not in st.session_state:
    st.session_state.orders_v2 = initial_orders()

if "replies_v2" not in st.session_state:

    st.session_state.replies_v2 = [

        (
            "Farhan",
            "Could you confirm your previous order's items, quantities and date?"
        ),

        (
            "Sneha",
            "Which product would you like gluten-free? I will confirm the ingredients and preparation limitations."
        ),

        (
            "Kiran",
            "Sorry, I require at least 24 hours' notice. I can check availability for another day."
        ),

        (
            "Kavya",
            "Thank you. Your ₹1,000 advance is recorded. Please confirm your delivery time."
        ),

        (
            "Imran",
            "Sure, I've updated your red velvet order from 1.5 kg to 2 kg. Your updated total is ₹1,900. Please confirm your pickup time."
        ),

        (
            "Neha",
            "Thank you for your order! Your 1 kg chocolate truffle cake is ₹800, plus ₹80 delivery to JP Nagar. Please confirm your preferred delivery time."
        ),

        (
            "Rohit",
            "Thank you! Your full payment of ₹1,145 has been received. Your order is fully paid."
        )
    ]


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown("## 🧁 Solopreneur OS")

    st.caption("BAKERY BUSINESS MANAGER")

    st.divider()

    st.markdown("### ✨ Today's workspace")

    st.write("📦 Manage customer orders")
    st.write("💰 Track bills and payments")
    st.write("🎂 Plan daily production")
    st.write("💬 Process WhatsApp messages")

    st.divider()

    st.markdown("### 🏷️ Business rules")

    st.write("• 10% repeat customer discount")
    st.write("• ₹80 delivery fee")
    st.write("• Free delivery above ₹1,500")
    st.write("• 4 kg maximum cake capacity")
    st.write("• 24-hour advance notice")

    st.divider()

    st.caption("Made for Meera's Home Bakery")


# =====================================================
# HEADER
# =====================================================

st.markdown("""
<div class="hero">
    <h2>Good day, Meera! 🌸</h2>
    <p>Your bakery. Your business. One smart workspace.</p>
    <p>Manage orders, payments, production and customer conversations effortlessly.</p>
</div>
""", unsafe_allow_html=True)

st.title("🧁 Solopreneur OS")

st.caption(
    "Your AI-powered home bakery business assistant"
)

orders = st.session_state.orders_v2

active_orders = [
    o for o in orders
    if o["status"] not in ("Cancelled", "Rejected")
]


# =====================================================
# PREPARE ORDER AND BILL TABLE
# =====================================================

rows = []

total_revenue = 0
total_paid = 0
total_due = 0

for order in orders:

    subtotal, discount, delivery, total, due = calculate_order(order)

    if order["status"] not in ("Cancelled", "Rejected"):

        total_revenue += total
        total_paid += min(order["paid"], total)
        total_due += due

    item_text = ", ".join(
        (
            f'{i["qty"]:g} kg {i["product"]}'
            if i["product"] in CAKE_PRODUCTS
            else f'{int(i["qty"])} x {i["product"]}'
        )
        + (" (eggless)" if i.get("eggless") else "")
        for i in order["items"]
    )

    rows.append({
        "ID": order["id"],
        "Customer": order["customer"],
        "Items": item_text,
        "Date": order["date"],
        "Fulfilment": order["fulfillment"],
        "Location": order["location"],
        "Status": order["status"],
        "Subtotal": subtotal,
        "Discount": discount,
        "Delivery": delivery,
        "Bill": total,
        "Paid": order["paid"],
        "Due": due
    })


# =====================================================
# DASHBOARD METRICS
# =====================================================

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "💰 Total Order Value",
    f"₹{total_revenue:,.0f}"
)

c2.metric(
    "✅ Amount Collected",
    f"₹{total_paid:,.0f}"
)

c3.metric(
    "⏳ Outstanding Dues",
    f"₹{total_due:,.0f}"
)

c4.metric(
    "📦 Active Orders",
    len(active_orders)
)

st.markdown("---")


# =====================================================
# NAVIGATION TABS
# =====================================================

tabs = st.tabs([
    "📦 Orders",
    "💳 Bills & Dues",
    "🎂 Baking Plan",
    "💬 Replies",
    "🤖 WhatsApp AI",
    "➕ Add / Update"
])


# =====================================================
# TAB 1: ORDERS
# =====================================================

with tabs[0]:

    st.subheader("📦 Order Management")

    st.caption(
        "View and monitor all customer orders."
    )

    st.dataframe(
        pd.DataFrame(rows)[
            [
                "ID",
                "Customer",
                "Items",
                "Date",
                "Fulfilment",
                "Location",
                "Status"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Repeated messages are not automatically treated as new orders. "
        "Review modifications and cancellations against the original conversation."
    )


# =====================================================
# TAB 2: BILLS AND DUES
# =====================================================

with tabs[1]:

    st.subheader("💳 Bills & Outstanding Payments")

    st.write(
        "Track customer bills, discounts, delivery fees and advance payments."
    )

    st.dataframe(
        pd.DataFrame(rows)[
            [
                "Customer",
                "Subtotal",
                "Discount",
                "Delivery",
                "Bill",
                "Paid",
                "Due",
                "Status"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Financial Summary")

    a, b, c = st.columns(3)

    a.metric("Total Bills", f"₹{total_revenue:,.0f}")
    b.metric("Received", f"₹{total_paid:,.0f}")
    c.metric("Remaining", f"₹{total_due:,.0f}")


# =====================================================
# TAB 3: BAKING PLAN
# =====================================================

with tabs[2]:

    st.subheader("🎂 Daily Baking Planner")

    st.caption(
        "Monitor daily cake production against the 4 kg limit."
    )

    for day in [
        "2026-12-17",
        "2026-12-18",
        "2026-12-19"
    ]:

        day_orders = [
            o for o in active_orders
            if o["date"] == day
        ]

        kg = sum(
            cake_kg(o)
            for o in day_orders
        )

        st.markdown(
            f"### 📅 {date.fromisoformat(day).strftime('%A, %d %B %Y')}"
        )

        cake_items = [
            f'{o["customer"]}: {i["qty"]:g} kg {i["product"]}'
            for o in day_orders
            for i in o["items"]
            if i["product"] in CAKE_PRODUCTS
        ]

        if cake_items:

            for item in cake_items:
                st.write("• " + item)

        else:
            st.write("No cake orders scheduled.")

        st.progress(
            min(kg / CAPACITY_KG, 1.0)
        )

        st.write(
            f"**Production: {kg:g} kg / {CAPACITY_KG:g} kg**"
        )

        if kg > CAPACITY_KG:

            st.error(
                f"⚠️ Capacity exceeded by {kg - CAPACITY_KG:g} kg. "
                "Reschedule or reduce an order before confirming production."
            )

        else:

            st.success(
                "✅ Within daily cake capacity."
            )

        if any(
            "Provisional" in o["status"]
            for o in day_orders
        ):

            st.warning(
                "Some orders are provisional. Confirm timings and the 24-hour notice requirement."
            )

        st.divider()

    st.markdown("### ⚠️ Production Recommendation")

    thursday_kg = sum(
        cake_kg(o)
        for o in active_orders
        if o["date"] == "2026-12-17"
    )

    if thursday_kg > CAPACITY_KG:

        st.error(
            f"Thursday production is {thursday_kg:g} kg. "
            f"The maximum is 4 kg. You need to reschedule at least "
            f"{thursday_kg - CAPACITY_KG:g} kg."
        )

        st.write(
            "Contact customers before confirming the production schedule."
        )


# =====================================================
# TAB 4: CUSTOMER REPLIES
# =====================================================

with tabs[3]:

    st.subheader("💬 Customer Communication")

    st.caption(
        "Suggested replies for customer updates and enquiries."
    )

    for customer, reply in st.session_state.replies_v2:

        with st.expander(f"✉️ Reply to {customer}"):

            st.write(reply)

            st.button(
                "Copy-ready reply",
                key=f"reply_{customer}",
                on_click=lambda text=reply: st.session_state.update(
                    {"copied_reply": text}
                )
            )

            if st.session_state.get("copied_reply") == reply:
                st.code(reply)


# =====================================================
# TAB 5: WHATSAPP MESSAGE ASSISTANT
# =====================================================

with tabs[4]:

    st.subheader("🤖 WhatsApp Message Assistant")

    st.write(
        "Convert unstructured customer messages into organized business information."
    )

    st.markdown("""
    <div style="
        background:#fff0f5;
        padding:16px;
        border-radius:14px;
        border:1px solid #f0d5e1;
        margin-bottom:15px;">
        <b>✨ What this feature does</b><br>
        📦 Extracts product and quantity details<br>
        📅 Identifies requested dates<br>
        🔁 Flags duplicate messages<br>
        ❓ Identifies unclear requests<br>
        💰 Detects payment updates
    </div>
    """, unsafe_allow_html=True)

    sample_messages = """09:02 Anjali: Hi Meera, 1 kg chocolate truffle for tomorrow evening, pickup. Thanks!
09:15 Rohit: need half kg red velvet eggless + 6 cupcakes, deliver to HSR on fri
09:40 Farhan: Same as last time pls
10:05 Kavya: 2 kg choco truffle for my son's bday tmrw, delivery to Jayanagar 4th block. also 12 brownies
10:30 Sneha: Do you do gluten free?
11:10 Rohit: sorry make the cupcakes 12 not 6
11:45 Imran: one and a half kg red velvet, tomorrow, pickup
12:20 Divya: 3 cookie jars and 10 cupcakes. Deliver Sat to Koramangala
13:05 Anjali: Meera cancel my order please, plans changed
14:30 Kiran: 1 kg chocolate cake today 7pm deliver possible?
15:00 Divya: 3 cookie jars and 10 cupcakes. Deliver Sat to Koramangala
16:10 Kavya: Paid 1000 advance on GPay
17:00 Imran: Can you make it 2 kg instead?
17:20 Neha: 1 kg choco truffle tomorrow pls, delivery JP Nagar
17:45 Rohit: Paid full amount"""

    raw = st.text_area(
        "Paste WhatsApp customer messages here",
        value=sample_messages,
        height=300
    )

    if st.button(
        "✨ Analyze WhatsApp Messages",
        type="primary"
    ):

        st.session_state.parsed_messages = parse_whatsapp(raw)

        st.session_state.selected_imports = set()

    if "parsed_messages" in st.session_state:

        parsed = st.session_state.parsed_messages

        st.markdown("### 📋 Message Analysis")

        for idx, result in enumerate(parsed):

            with st.container(border=True):

                st.markdown(
                    f'**{result["customer"]} — {result["type"]}**'
                )

                st.write(result["summary"])

                st.caption(
                    f'Status: {result["status"]}'
                )

                st.caption(
                    f'Original: {result["details"]}'
                )

                if result["type"] == "Order candidate":

                    selected = st.checkbox(
                        "Select this order for import",
                        key=f"import_{idx}"
                    )

                    if selected:
                        st.session_state.selected_imports.add(idx)

                    else:
                        st.session_state.selected_imports.discard(idx)

        if st.button("📥 Import Selected Orders"):

            imported = 0
            skipped = 0

            for idx in sorted(
                st.session_state.selected_imports
            ):

                result = parsed[idx]

                if result["type"] != "Order candidate":
                    continue

                existing = next(
                    (
                        o for o in st.session_state.orders_v2
                        if o["customer"].lower()
                        == result["customer"].lower()
                        and o["date"] == result["date"]
                        and o["status"] != "Cancelled"
                    ),
                    None
                )

                if existing:

                    skipped += 1
                    continue

                new_id = (
                    f'R{len(st.session_state.orders_v2) + 1:03d}'
                )

                st.session_state.orders_v2.append({

                    "id": new_id,

                    "customer": result["customer"],

                    "items": result["items"],

                    "date": result["date"],

                    "fulfillment": result["fulfillment"],

                    "location": result["location"],

                    "status": "Needs review",

                    "paid": 0
                })

                imported += 1

            st.success(
                f"Imported {imported} orders. "
                f"Skipped {skipped} possible duplicates."
            )

            st.rerun()

    st.warning(
        "This is a rule-based prototype. It requires human review "
        "and is not connected to live WhatsApp or an external AI model."
    )


# =====================================================
# TAB 6: ADD AND UPDATE ORDERS
# =====================================================

with tabs[5]:

    st.subheader("➕ Add a New Customer Order")

    with st.form("new_order_form"):

        customer = st.text_input("Customer Name")

        order_date = st.date_input(
            "Required Date",
            value=date(2026, 12, 20)
        )

        fulfillment = st.selectbox(
            "Fulfilment Method",
            ["Pickup", "Delivery"]
        )

        location = st.text_input("Delivery Location")

        product = st.selectbox(
            "Select Product",
            list(PRICE.keys())
        )

        qty = st.number_input(
            "Quantity",
            min_value=0.5 if product in CAKE_PRODUCTS else 1.0,
            step=0.5 if product in CAKE_PRODUCTS else 1.0,
            value=1.0
        )

        eggless = st.checkbox("Eggless cake")

        paid = st.number_input(
            "Advance Payment Received (₹)",
            min_value=0,
            step=50
        )

        submit = st.form_submit_button("➕ Add Order")

        if submit:

            errors = []

            if not customer.strip():
                errors.append("Enter customer name.")

            if order_date <= BUSINESS_DATE:
                errors.append(
                    "Same-day and past-date orders are not allowed."
                )

            if fulfillment == "Delivery" and not location.strip():
                errors.append("Enter delivery location.")

            if (
                product in CAKE_PRODUCTS
                and abs(qty * 2 - round(qty * 2)) > 1e-8
            ):
                errors.append(
                    "Cake quantities must be in 0.5 kg steps."
                )

            if errors:

                for error in errors:
                    st.error(error)

            else:

                new_id = (
                    f'R{len(st.session_state.orders_v2) + 1:03d}'
                )

                st.session_state.orders_v2.append({

                    "id": new_id,

                    "customer": customer.strip().title(),

                    "items": [
                        make_item(
                            product,
                            float(qty),
                            eggless if product in CAKE_PRODUCTS else False
                        )
                    ],

                    "date": order_date.isoformat(),

                    "fulfillment": fulfillment,

                    "location": location.strip(),

                    "status": "Needs review",

                    "paid": int(paid)
                })

                st.success("🎉 Order added successfully!")

                st.rerun()

    st.divider()

    st.subheader("✏️ Update Existing Order")

    chosen = st.selectbox(
        "Select Order ID",
        [o["id"] for o in st.session_state.orders_v2]
    )

    selected_order = next(
        o for o in st.session_state.orders_v2
        if o["id"] == chosen
    )

    status_options = [
        "Accepted",
        "Paid in full",
        "Provisional - confirm timing",
        "Needs review",
        "Cancelled",
        "Rejected"
    ]

    current_status = (
        selected_order["status"]
        if selected_order["status"] in status_options
        else "Needs review"
    )

    new_status = st.selectbox(
        "Update Order Status",
        status_options,
        index=status_options.index(current_status)
    )

    new_paid = st.number_input(
        "Total Payment Received (₹)",
        min_value=0,
        step=50,
        value=int(selected_order["paid"]),
        key="payment_update"
    )

    if st.button("💾 Save Order Changes"):

        selected_order["status"] = new_status

        selected_order["paid"] = int(new_paid)

        st.success("Order updated successfully!")

        st.rerun()


# =====================================================
# EXPORT BUSINESS REPORT
# =====================================================

st.markdown("---")

st.subheader("📊 Export Business Report")

export_df = pd.DataFrame(rows)

st.download_button(
    label="⬇️ Download Orders & Bills CSV",
    data=export_df.to_csv(index=False).encode("utf-8"),
    file_name="solopreneur_os_updated_orders.csv",
    mime="text/csv"
)


# =====================================================
# FOOTER
# =====================================================

st.markdown("""
<div style="
    text-align:center;
    padding:22px;
    color:#a36c83;
    font-size:13px;">
    🧁 <b>Solopreneur OS</b><br>
    Smart Business Management for Home Bakers<br>
    Made with Python, Streamlit and Pandas 🌸
</div>
""", unsafe_allow_html=True)