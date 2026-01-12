---
description: How to Troubleshoot "Infinite Load" or Startup Issues
---

If the application is stuck loading or services seem down, follow these steps:

### 1. Check Service Status
Run this command to see if ports 8000 (Backend) and 5173 (Frontend) are open:
```bash
lsof -i :8000
lsof -i :5173
```
If either command returns nothing, that service is DOWN.

### 2. Verify Backend Response
Check if the backend API is reachable:
```bash
curl http://localhost:8000/docs
```
You should see HTML output. If you see "Connection refused", the backend is down.

### 3. Restart Everything (The "Nuclear Option")
If things are stuck, run this sequence to perform a clean restart:

```bash
# 1. Kill stale processes
lsof -ti:8000 | xargs kill -9
lsof -ti:5173 | xargs kill -9
lsof -ti:5432 | xargs kill -9
docker-compose down

# 2. Start Database
docker-compose up -d

# 3. Start Backend (in new terminal)
cd backend
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000

# 4. Start Frontend (in new terminal)
cd frontend
npm run dev
```

### 4. Check API Configuration
Ensure `frontend/.env` exists and contains:
```
VITE_API_URL=http://localhost:8000
```
This tells the React frontend where to find the Python backend.
