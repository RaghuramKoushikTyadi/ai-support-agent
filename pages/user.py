import streamlit as st
from openai import OpenAI
import sqlite3
from dotenv import load_dotenv
import os
from datetime import datetime
import json

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key)

if "ticket_success" not in st.session_state:
    st.session_state.ticket_success = None
if "pending_ticket" not in st.session_state:
    st.session_state.pending_ticket = None
if "messages" not in st.session_state:
    st.session_state.messages = []

if "user_logged_in" not in st.session_state or not st.session_state.user_logged_in:
    st.warning("Login first")
    st.switch_page("app.py")

def generate_ticket_summary(messages):
    convo = "\n".join([m["content"] for m in messages if m["role"] == "user"])
    
    prompt = f"""
Summarize this support issue in one clear sentence for a support ticket:

Conversation:
{convo}

Output ONLY the summary.
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "system", "content": prompt}]
    )

    return response.choices[0].message.content.strip()

def create_ticket(query, reason):
    conn = sqlite3.connect("support.db")
    cursor = conn.cursor()
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute(
        "INSERT INTO tickets (user_query, reason, status, user_id, created_at) VALUES (?, ?, ?, ?, ?)",
        (query, reason, "pending", st.session_state.user_id, created_at)
    )
    ticket_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return ticket_id

def save_chat(query, answer):
    conn = sqlite3.connect("support.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO chats (user_query, agent_response) VALUES (?, ?)",
        (query, answer)
    )
    conn.commit()
    conn.close()

def load_user_tickets(user_id):
    conn = sqlite3.connect("support.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, user_query, status, created_at, resolved_at 
        FROM tickets 
        WHERE user_id=? 
        ORDER BY id DESC
    """, (user_id,))
    data = cursor.fetchall()
    conn.close()
    return data

def should_escalate(query, answer):
    if "I will escalate this issue to a human agent" in answer:
        return "AI decided escalation"
    return None

def find_policy(query, policies):
    query = query.lower()
    for p in policies:
        if any(k in query for k in p["keywords"]):
            return p
    return None

st.title("AI Support Agent")

if st.sidebar.button("Logout"):
    st.session_state.clear()
    st.switch_page("app.py")

if st.session_state.ticket_success:
    st.success(f"Ticket created successfully! Ticket ID: #{st.session_state.ticket_success}")
    st.session_state.ticket_success = None

tab1, tab2 = st.tabs(["💬 Support Chat", "🎫 My Tickets"])

with tab2:
    st.subheader("Your Support Tickets")
    user_tickets = load_user_tickets(st.session_state.user_id)
    
    if not user_tickets:
        st.info("You don't have any tickets yet. Ask the AI for help in the chat!")
    else:
        for tid, query, status, created_at, resolved_at in user_tickets:
            if status == "pending":
                status_ui = "🔴 PENDING"
                expander_state = True
            else:
                status_ui = "🟢 RESOLVED"
                expander_state = False
                
            with st.expander(f"Ticket #{tid} - {status_ui}", expanded=expander_state):
                st.write(f"**Submitted on:** {created_at}")
                st.write(f"**Issue Details:**\n> {query}")
                
                if status == "resolved":
                    st.write(f"**Resolved on:** {resolved_at}")
                    st.success("An admin has resolved this issue.")
                else:
                    st.warning("An agent is currently reviewing this ticket.")

with tab1:
    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.write(m["content"])

    if st.session_state.pending_ticket:
        with st.chat_message("assistant"):
            st.info("I'll get a human agent to help with this. Please confirm the details below to open your ticket:")
            with st.form("ticket_form"):
                unhandled_query = st.text_area("Specify the issue I couldn't handle:", value=st.session_state.pending_ticket['query'])
                domain_options = ["Warranty & Returns", "Shipping & Delivery", "Technical Support", "Billing & Payments", "General Inquiry"]
                domain = st.selectbox("Select the related domain:", options=domain_options)
                
                if st.form_submit_button("Submit Escalation Ticket"):
                    if unhandled_query:
                        full_query = f"Domain: {domain} | Unhandled Issue: {unhandled_query}"
                        ticket_id = create_ticket(full_query, st.session_state.pending_ticket["reason"])
                        st.session_state.ticket_success = ticket_id
                        st.session_state.pending_ticket = None
                        st.rerun()
                    else:
                        st.error("Please specify the issue to proceed.")

    else:
        if query := st.chat_input("Ask Your Question!"):
            try:
                with open("knowledge_data.json") as f:
                    policies = json.load(f)["policies"]
            except FileNotFoundError:
                policies = []

            policy = find_policy(query, policies)

            prompt = """
You are a customer support agent.

If the request involves an action (cancel, refund, return),
respond EXACTLY with:
"I will escalate this issue to a human agent."

Do NOT assume actions are completed.
"""

            if policy:
                prompt = f"""
You are a customer support agent.

You are given a structured policy.

Policy:
{policy}

Follow these rules STRICTLY:

1. Identify user intent using keywords and context.
2. Ask for required_info if missing.
3. If required_info is provided and action_type is "escalate":
   respond EXACTLY with:
   "I will escalate this issue to a human agent."
4. If action_type is "inform":
   answer briefly using summary and conditions.
"""

            st.session_state.messages.append({"role": "user", "content": query})
            with st.chat_message("user"):
                st.write(query)

            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "system", "content": prompt}] + st.session_state.messages
            )

            answer = response.choices[0].message.content

            st.session_state.messages.append({"role": "assistant", "content": answer})
            save_chat(query, answer)

            with st.chat_message("assistant"):
                st.write(answer)

            reason = should_escalate(query, answer)

            if reason:
                summary = generate_ticket_summary(st.session_state.messages)

                st.session_state.pending_ticket = {
                    "query": summary,
                    "reason": reason
                }

                st.rerun()

st.subheader("⚡ Quick Actions")
quick_action = st.selectbox(
    "Need immediate help? Select a direct action below to bypass the chat:",
    ["Select an action...", "Cancel Order (Within 2 Hours)", "Report Damaged/Wrong Item", "Initiate Return/Refund", "Warranty Claim"],
    index=0
)

if quick_action != "Select an action...":
    with st.form(f"quick_ticket_{quick_action}"):
        st.info(f"Filling out a direct ticket for: **{quick_action}**")
        
        order_id = st.text_input("Order Number (Required)")
        
        if quick_action == "Report Damaged/Wrong Item":
            st.warning("Policy Reminder: Must be reported within 48 hours of delivery.")
            issue_desc = st.text_area("Describe the damage or incorrect item:")
            st.file_uploader("Upload Photos (Required for damaged/wrong items)", type=["jpg", "png", "jpeg"])
        
        elif quick_action == "Initiate Return/Refund":
            st.warning("Policy Reminder: Items must be unused, unwashed, and within 30 days of delivery.")
            issue_desc = st.selectbox("Reason for Return", ["Doesn't fit", "Changed my mind", "Not as described", "Other"])
            
        elif quick_action == "Cancel Order (Within 2 Hours)":
            issue_desc = "User requested immediate order cancellation."
            
        elif quick_action == "Warranty Claim":
            issue_desc = st.text_area("Describe the defect and how the product was used:")
            st.file_uploader("Upload Proof of Purchase / Issue", type=["jpg", "png", "pdf"])

        submit_quick = st.form_submit_button("Submit Direct Ticket")
        
        if submit_quick:
            if order_id:
                formatted_query = f"[{quick_action}] Order: {order_id} | Details: {issue_desc}"
                ticket_id = create_ticket(formatted_query, "Direct Quick Action")
                st.session_state.ticket_success = ticket_id
                st.rerun()
            else:
                st.error("Please provide your Order Number to proceed.")

st.divider()