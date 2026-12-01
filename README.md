# 🚀 Smart Delivery & Route Optimization Engine

A traffic-aware backend delivery routing and order dispatching system built using **Python (FastAPI)**, **SQL (SQLite)**, and **Data Structures & Algorithms (DSA)**.

### 🧠 Key Highlights
* **Shortest Path Routing:** Weighted Graph + **Dijkstra’s Algorithm** considering live traffic multipliers.
* **Sub-Millisecond Caching:** Custom **LRU Cache** (`OrderedDict`) for \(O(1)\) route lookups.
* **Priority Dispatching:** **Min-Heap (Priority Queue)** to assign the nearest available driver.
* **Database Integrity:** Normalized **SQLite** schema with **B-Tree Indexing**, **ACID Transactions**, and SQL `JOIN`/`GROUP BY` analytics.

### 📄 Live API Output
Check `pavani output.pdf` in this repository for the Swagger UI execution output.
