import streamlit as st
import sqlite3
from datetime import datetime

# Protect page: kick unauthorized users back to app.py
if "admin_logged_in" not in st.session_state or not st.session_state.admin_logged_in:
    st.warning("Admin login required")
    st.switch_page("app.py")

def load_tickets():
    conn = sqlite3.connect("support.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, user_id, user_query, reason, status, created_at, resolved_at
        FROM tickets
        ORDER BY 
            CASE WHEN status = 'pending' THEN 1 ELSE 2 END, 
            id DESC
    """)
    data = cursor.fetchall()
    conn.close()
    return data

st.title("🎫 Admin Dashboard")

if st.sidebar.button("Logout"):
    st.session_state.clear()
    st.switch_page("app.py")

tickets = load_tickets()

if not tickets:
    st.info("No tickets in the system yet!")
else:
    st.subheader("Support Tickets")
    
    # Iterate and display tickets neatly using containers/expanders
    for tid, uid, q, r, s, created_at, resolved_at in tickets:
        # Highlight pending tickets vs resolved ones
        if s == "pending":
            with st.expander(f"🚨 Ticket #{tid} - Needs Attention", expanded=True):
                st.write(f"**Created:** {created_at}")
                st.write(f"**User ID:** {uid}")
                st.write(f"**Escalation Reason:** {r}")
                st.write(f"**Query Details:**\n> {q}")
                st.write(f"**Status:** 🔴 {s.upper()}")
                
                # IMPORTANT: Added a unique 'key' to the button so Streamlit doesn't error out
                if st.button("Mark as Resolved", key=f"resolve_{tid}"):
                    resolve_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    
                    conn = sqlite3.connect("support.db")
                    cursor = conn.cursor()
                    cursor.execute("UPDATE tickets SET status='resolved', resolved_at=? WHERE id=?", (resolve_time, tid))
                    conn.commit()
                    conn.close()
                    
                    st.success(f"Ticket #{tid} resolved!")
                    st.rerun()
                    
        else:
            with st.expander(f"✅ Ticket #{tid} - Resolved", expanded=False):
                st.write(f"**Created:** {created_at}")
                st.write(f"**Resolved:** {resolved_at}")
                st.write(f"**User ID:** {uid}")
                st.write(f"**Query Details:**\n> {q}")
                st.write(f"**Status:** 🟢 {s.upper()}")