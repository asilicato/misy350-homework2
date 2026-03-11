import streamlit as st
import json 
from pathlib import Path
import uuid

json_file=Path("inventory.json")

if json_file.exists():
    with open(json_file,"r") as f:
        inventory=json.load(f)
else:
    inventory=[]

def save_inventory():
    with open(json_file, "w") as f:
        json.dump(inventory, f, indent=4)



if "orders" not in st.session_state:
    st.session_state.orders = []


st.title("Coffee Shop Inventory App")

tab1, tab2, tab3, tab4 = st.tabs([
    "Place Order",
    "View Inventory",
    "Restock",
    "Manage Orders"])

with tab1:
    st.header("Place Order")

    item_names = [item["name"] for item in inventory]

    selected_item_name = st.selectbox("Select Item", item_names)
    quantity = st.number_input("Quantity", min_value=1, step=1)
    customer_name = st.text_input("Customer Name")

    if st.button("Submit Order"):
        selected_item = None
        for item in inventory:
            if item["name"] == selected_item_name:
                selected_item = item

        if customer_name.strip() == "":
            st.error("Please enter a customer name.")
        elif selected_item["stock"] >= quantity:
            selected_item["stock"] -= quantity
            total_price = selected_item["price"] * quantity

            order = {
                "order_id": str(uuid.uuid4())[:8],
                "customer": customer_name,
                "item": selected_item["name"],
                "quantity": quantity,
                "total": round(total_price, 2),
                "status": "Placed"
            }

            st.session_state.orders.append(order)
            save_inventory()

            st.success("Order Placed")

            with st.expander("View Receipt"):
                st.write("**Order ID:**", order["order_id"])
                st.write("**Customer:**", order["customer"])
                st.write("**Item:**", order["item"])
                st.write("**Quantity:**", order["quantity"])
                st.write("**Total:** $" + str(order["total"]))
                st.write("**Status:**", order["status"])
        else:
            st.error("Out of Stock")


# 2. Read

with tab2:
    st.header("View & Search Inventory")

    search = st.text_input("Search items by name")

    total_stock = 0
    for item in inventory:
        total_stock += item["stock"]

    st.metric("Total Items in Stock", total_stock)

    filtered_inventory = []
    for item in inventory:
        if search.lower() in item["name"].lower():
            filtered_inventory.append(item)

    for item in filtered_inventory:
        if item["stock"] < 10:
            st.warning(
                f"{item['name']} | Price: ${item['price']:.2f} | Stock: {item['stock']} Low Stock"
            )
        else:
            st.write(
                f"{item['name']} | Price: ${item['price']:.2f} | Stock: {item['stock']}"
            )


# 3. Restock

with tab3:
    st.header("Restock Inventory")

    restock_item_name = st.selectbox("Select item to restock", item_names)
    restock_amount = st.number_input("Amount to Add", min_value=1, step=1)

    if st.button("Restock Item"):
        for item in inventory:
            if item["name"] == restock_item_name:
                item["stock"] += restock_amount
                save_inventory()
                st.success(f"{item['name']} restocked successfully.")
                break


# 4. Manage

with tab4:
    st.header("Manage Orders")

    active_orders = []
    for order in st.session_state.orders:
        if order["status"] == "Placed":
            active_orders.append(order)

    if len(active_orders) == 0:
        st.info("No active orders.")
    else:
        for order in active_orders:
            st.write(
                f"Order ID: {order['order_id']} | "
                f"Customer: {order['customer']} | "
                f"Item: {order['item']} | "
                f"Quantity: {order['quantity']} | "
                f"Total: ${order['total']} | "
                f"Status: {order['status']}"
            )

        order_ids = []
        for order in active_orders:
            order_ids.append(order["order_id"])

        selected_order_id = st.selectbox("Select an order to cancel", order_ids)

        if st.button("Cancel Order"):
            for order in st.session_state.orders:
                if order["order_id"] == selected_order_id and order["status"] == "Placed":
                    order["status"] = "Cancelled"

                    for item in inventory:
                        if item["name"] == order["item"]:
                            item["stock"] += order["quantity"]
                            break

                    save_inventory()
                    st.success("Order Cancelled and Stock Refunded")
                    break



    

