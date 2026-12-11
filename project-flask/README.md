# 💰 FinancePro — Full-Stack Flask Expense & Budget Tracker

A multi-user personal finance web application built with **Flask**, **SQLite**, and **Bootstrap 5**.

## ✨ Key Features
- **User Authentication:** Secure registration and login with password hashing (`werkzeug.security`) and session management.
- **Persistent SQLite Storage:** Relational schema linking users to their personal income and expense records.
- **Budget Tracking:** Customizable monthly spending limits with live utilization progress bars.
- **Category Analytics & Filtering:** Automatic category expense aggregation and table filtering.
- **CSV Export:** One-click download of all user transactions as a CSV report.

## 🚀 Run Locally

1. **Install dependencies:**
   ```bash
   python -m pip install -r requirements.txt