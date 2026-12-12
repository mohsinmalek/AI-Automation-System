import streamlit as st
import pandas as pd
from datetime import datetime
from google import genai
from pathlib import Path

# ---------------- CONFIGURATION ----------------

st.set_page_config(
    page_title="AI Automation System",
    page_icon="🤖",
    layout="wide"
)

folder = Path(__file__).resolve().parent

# ---------------- API CONFIGURATION ----------------

try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=API_KEY)

except Exception:
    st.error("Gemini API Key missing. Configure it in Streamlit Secrets.")
    st.stop()

# ---------------- DATA FILES ----------------

products_file = folder / "Products.csv"
messages_file = folder / "customer_messages.csv"
pending_file = folder / "pending_tasks.csv"

if products_file.exists():
    products = pd.read_csv(products_file)
else:
    products = pd.DataFrame(
        columns=["Product", "Price"]
    )

# ---------------- HEADER ----------------

st.title("🤖 AI Automation System")

st.markdown(
    "### AI-Powered Customer Support & Business Automation"
)

st.success("System Online")

# ---------------- DASHBOARD ----------------

col1, col2, col3 = st.columns(3)

if messages_file.exists():
    try:
        conversations = pd.read_csv(messages_file)
    except Exception:
        conversations = pd.DataFrame()
else:
    conversations = pd.DataFrame()

if pending_file.exists():
    try:
        tasks = pd.read_csv(pending_file)
    except Exception:
        tasks = pd.DataFrame()
else:
    tasks = pd.DataFrame()

with col1:
    st.metric("Total Conversations", len(conversations))

with col2:
    st.metric("Pending Tasks", len(tasks))

with col3:
    st.metric("Available Products", len(products))

st.divider()

# ---------------- CUSTOMER SUPPORT ----------------

st.subheader("💬 AI Customer Support")

message = st.text_area(
    "Enter Customer Message",
    placeholder="Example: I want to know the price of your product..."
)

if st.button("Generate AI Response", type="primary"):

    if not message.strip():
        st.warning("Please enter a customer message.")

    else:

        with st.spinner("AI is processing your request..."):

            try:

                product_info = products.to_string(index=False)

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=f"""
                    You are an AI customer support assistant.

                    Available Products:
                    {product_info}

                    Tasks:
                    1. Identify customer problem.
                    2. Categorize as Order, Refund,
                       Product Price or Other.
                    3. Generate professional customer reply.
                    4. Ask for missing information.
                    5. Never invent prices or order information.

                    Customer Message:
                    {message}

                    Return:
                    Category:
                    Price:
                    Customer Reply:
                    """
                )

                ai_reply = response.text

                st.subheader("🤖 AI Response")
                st.write(ai_reply)

                # Save conversation

                new_data = pd.DataFrame([{
                    "Date": datetime.now(),
                    "Customer Message": message,
                    "AI Response": ai_reply
                }])

                if messages_file.exists():
                    try:
                        old_data = pd.read_csv(messages_file)
                        new_data = pd.concat(
                            [old_data, new_data],
                            ignore_index=True
                        )
                    except Exception:
                        pass

                new_data.to_csv(messages_file, index=False)

                # Automatic task assignment

                message_lower = message.lower()

                if "refund" in message_lower:

                    task = "Refund Follow-up"

                elif "order" in message_lower or "delivery" in message_lower:

                    task = "Order Follow-up"

                elif "price" in message_lower or "cost" in message_lower:

                    task = "Product Inquiry"

                else:

                    task = "General Support"

                # Save pending tasks

                if task in ["Refund Follow-up", "Order Follow-up"]:

                    new_task = pd.DataFrame([{
                        "Customer Message": message,
                        "AI Response": ai_reply,
                        "Assigned Task": task,
                        "Status": "Pending"
                    }])

                    if pending_file.exists():
                        try:
                            old_tasks = pd.read_csv(pending_file)

                            new_task = pd.concat(
                                [old_tasks, new_task],
                                ignore_index=True
                            )

                        except Exception:
                            pass

                    new_task.to_csv(pending_file, index=False)

                    st.warning(f"📌 Automated Task Created: {task}")

                else:

                    st.info(f"Task Category: {task}")

                st.success("Customer conversation saved successfully!")

            except Exception as e:

                st.error(f"AI Error: {str(e)}")

# ---------------- PRODUCTS ----------------

st.divider()

st.subheader("📦 Product Database")

if not products.empty:
    st.dataframe(products, use_container_width=True)
else:
    st.info("No products available.")

# ---------------- PENDING TASKS ----------------

st.divider()

st.subheader("📋 Pending Automation Tasks")

if not tasks.empty:
    st.dataframe(tasks, use_container_width=True)
else:
    st.info("No pending tasks.")

# ---------------- CONVERSATION HISTORY ----------------

st.divider()

st.subheader("📜 Customer Conversation History")

if not conversations.empty:
    st.dataframe(conversations, use_container_width=True)
else:
    st.info("No customer conversations yet.")

st.caption("AI Automation System | Powered by Gemini AI")
