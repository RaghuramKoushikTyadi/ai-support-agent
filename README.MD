# 🤖 AI Customer Support Agent (Streamlit + OpenAI)

An intelligent customer support system that uses AI to resolve user queries, follow structured company policies, and escalate unresolved issues into a ticketing system.

---

## 🚀 Features

### 💬 AI Support Chat

* Natural language chat powered by OpenAI (`gpt-4o-mini`)
* Matches user queries against structured company policies
* Responds intelligently using predefined rules
* Avoids unnecessary escalation

### 📜 Policy Engine

* Policies stored in `knowledge_data.json`
* Each policy includes:

  * Keywords for matching
  * Summary
  * Conditions
  * Required information
  * Action type (`inform` / `escalate`)
* Ensures consistent and explainable responses

Example: 

---

### 🎫 Ticket Escalation System

* Automatically escalates when AI cannot resolve
* Generates concise issue summaries using AI
* Stores tickets in SQLite (`support.db`)
* Tracks:

  * Status (pending/resolved)
  * Timestamps
  * User ID
  * Reason for escalation

---

### 👤 User Dashboard

* Chat with AI
* View personal tickets
* Track ticket status in real time

---

### 🛠️ Admin Dashboard

* View all tickets
* Prioritized view (pending first)
* Resolve tickets with one click
* Tracks resolution timestamps

---

### ⚡ Quick Actions

* Skip AI chat and directly create tickets for:

  * Cancel Order
  * Return/Refund
  * Damaged Item
  * Warranty Claim

---

## 🏗️ Tech Stack

* **Frontend/UI:** Streamlit
* **Backend:** Python
* **Database:** SQLite
* **AI:** OpenAI API
* **Config:** dotenv

---

## 📁 Project Structure

```
CustQueryHandler/
│
├── app.py                  # Main login / entry point
├── user.py                 # User chat + ticket system
├── admin.py                # Admin dashboard
├── knowledge_data.json     # Policy engine
├── support.db              # SQLite database
├── .env                    # API keys (not committed)
└── pages/
    ├── user.py
    └── admin.py
```

---

## ⚙️ Setup Instructions

### 1️⃣ Clone the Repository

```bash
git clone <your-repo-url>
cd CustQueryHandler
```

---

### 2️⃣ Create Virtual Environment

```bash
python -m venv env
env\Scripts\activate   # Windows
```

---

### 3️⃣ Install Dependencies

```bash
pip install streamlit openai python-dotenv
```

---

### 4️⃣ Setup Environment Variables

Create a `.env` file:

```
OPENAI_API_KEY=your_api_key_here
```

---

### 5️⃣ Run the App

```bash
streamlit run app.py
```

---

## 🧠 How It Works

### 🔍 Query Flow

1. User enters query
2. System searches matching policy:

   * Keyword-based matching
3. If policy found:

   * AI follows structured rules
4. If action required:

   * Escalates automatically
5. Ticket is created if needed

---

### 🧾 Escalation Logic

From your system logic: 

* If AI responds:

  ```
  "I will escalate this issue to a human agent."
  ```
* System:

  * Generates summary
  * Prompts user confirmation
  * Creates ticket

---

## 🗄️ Database Schema

### Tickets Table

| Column      | Type    |
| ----------- | ------- |
| id          | INTEGER |
| user_id     | INTEGER |
| user_query  | TEXT    |
| reason      | TEXT    |
| status      | TEXT    |
| created_at  | TEXT    |
| resolved_at | TEXT    |

---

### Chats Table

| Column         | Type |
| -------------- | ---- |
| user_query     | TEXT |
| agent_response | TEXT |

---

## 🧩 Policy Structure

Each policy follows this schema:

```json
{
  "id": "refund_policy",
  "keywords": ["refund"],
  "summary": "Refund after return inspection.",
  "conditions": [
    {"if": "returned_and_inspected", "then": "refund_5_7_days"}
  ],
  "required_info": ["order_id"],
  "action_type": "escalate"
}
```

---

## 🔐 Authentication

* Session-based login system
* Separate roles:

  * User
  * Admin
* Unauthorized users are redirected

---

## 📌 Key Design Principles

* **Minimal AI hallucination**
* **Policy-first responses**
* **Controlled escalation**
* **Explainable decisions**
* **Structured workflows**

---

## ⚠️ Known Limitations

* Keyword matching is basic (can be improved with embeddings)
* SQLite not ideal for production scaling
* No file storage for uploaded images
* No real authentication backend (basic session handling)

---

## 🔮 Future Improvements

* 🔍 Semantic search (vector DB)
* 📊 Admin analytics dashboard
* 📎 File storage (S3 / Cloud)
* 🔐 JWT authentication
* 📡 Real-time notifications
* 🧠 Better escalation reasoning

---

## 🤝 Contributing

Feel free to fork and improve the system.

---

## 📜 License

MIT License

---

## 💡 Author Notes

This project demonstrates:

* AI + rule-based hybrid systems
* Real-world support workflows
* Scalable policy-driven design

---

**Built for hackathons & real-world customer support systems 🚀**
