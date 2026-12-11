import pandas as pd
from datetime import datetime
from google import genai
from pathlib import Path
import os
import streamlit as st

API_KEY = st.secrets["GEMINI_API_KEY"]
folder = Path(__file__).resolve().parent

products = pd.read_csv(folder / "Products.csv")

client = genai.Client(
    api_key=os.getenv("AQ.Ab8RN6Kjw4nPnJouTWvvY08e9Zbd9uF4wWbHD-AyovfQiRWrKg")
)

file = folder / "customer_messages.csv"
pending_file = folder / "pending_tasks.csv"

print("AI Customer Support Automation Started!")


while True:

    message = input("\nCustomer: ")

    if message.lower() == "exit":
        print("Automation Stopped!")
        break

    product_info = products.to_string(index=False)

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f"""
        You are an AI customer support assistant.

        Available Products and Prices:
        {product_info}

        Tasks:
        1. Identify the customer's problem.
        2. Categorize it as Order, Refund, Product Price or Other.
        3. Generate a professional customer reply.
        4. Ask for missing information.
        5. Never invent prices or order information.

        Customer Message: {message}

        Return:
        Category:
        Price:
        Customer Reply:
        """
    )

    ai_reply = response.text

    print("\nAI Response:\n", ai_reply)

    # Save customer conversation

    new_data = pd.DataFrame([{
        "Date": datetime.now(),
        "Customer Message": message,
        "AI Response": ai_reply
    }])

    if file.exists():
        old_data = pd.read_csv(file)
        new_data = pd.concat(
            [old_data, new_data],
            ignore_index=True
        )

    new_data.to_csv(file, index=False)

    # Automated Task Assignment

    message_lower = message.lower()

    if "refund" in message_lower:

        task = "Refund Follow-up"

    elif "order" in message_lower or "delivery" in message_lower:

        task = "Order Follow-up"

    elif "price" in message_lower or "cost" in message_lower:

        task = "Product Inquiry"

    else:

        task = "General Support"

    # Save Pending Tasks

    if task in ["Refund Follow-up", "Order Follow-up"]:

        new_task = pd.DataFrame([{
            "Customer Message": message,
            "AI Response": ai_reply,
            "Assigned Task": task,
            "Status": "Pending"
        }])

        if pending_file.exists() and pending_file.stat().st_size > 0:
            try:
                old_tasks = pd.read_csv(pending_file)
                new_task = pd.concat(
                    [old_tasks, new_task],
                    ignore_index=True
                )
            except pd.errors.EmptyDataError:
                    pass 

        new_task.to_csv(pending_file, index=False)

        print("\nAutomated Task Created:", task)

    else:

        print("\nNo Follow-up Required")

    print("Customer message automatically saved!")