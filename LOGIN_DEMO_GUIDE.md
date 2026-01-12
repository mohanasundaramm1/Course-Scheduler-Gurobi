# CSUEB Course Scheduler - Login & Demo Guide

## 🔑 Login Credentials

Use the following credentials to access the system:

| Role | Email | Password | Access Level |
|------|-------|----------|--------------|
| **Advisor (Admin)** | `admin@csueb.edu` | `admin123` | Full access to all student records |
| **Student (Alice)** | `alice@csueb.edu` | `student123` | Access to own record only |

---

## 🚀 Quick Start Demo

### 1. Access the Application
Open your browser and navigate to:
**http://localhost:5173/**

### 2. Login
Enter the **Advisor** credentials (`admin@csueb.edu` / `admin123`).

### 3. Select a Student
You will see a dashboard with student cards. Recommended students to test:
- **Alice Chen (st001)**: New MSBA student (Standard scenario)
- **Bob Lee (st002)**: Continuing student (Foundation courses done)
- **Carlos Rodriguez (st003)**: Transfer student (Has external credits)

### 4. Generate a Schedule
1. Click **"Generate Schedule"** on Alice's card.
2. In the configuration popup:
   - **Start Term**: Select `Spring 2026`
   - **Max Credits**: Keep at `15`
   - **Mode**: Select `Balanced Load` (Recommended)
   - **Include Summer**: Check `Yes`
3. Click **"Run Optimizer"**.

### 5. Review Results
- Scroll through the timeline to see the generated schedule.
- Verify that **BAN601** and **BAN602** are scheduled in the first term (Spring 2026).
- Notice how courses are distributed to avoid overloading any single term.

---

## 🛠️ Troubleshooting

**"Infinite Loading" / Spinner never stops?**
- This usually means your session is invalid.
- The system should automatically redirect you to login.
- If stuck, manually go to: `http://localhost:5173/login`

**"Network Error" or "Failed to connect"?**
- Ensure the backend is running on port 8000.
- Check if your antivirus/firewall is blocking `localhost`.

**"Infeasible Model"?**
- Try increasing **Max Credits** (e.g., to 18).
- Ensure **Include Summer** is checked to give the optimizer more time slots.
