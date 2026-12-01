from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import heapq
from database import init_db, get_db_connection
from dsa_engine import RoutingEngine

app = FastAPI(
    title="Smart Delivery & Route Optimization API",
    description="Enterprise-grade routing engine using Dijkstra's Algorithm, LRU Cache, and SQL Transactions."
)
init_db()
engine = RoutingEngine()

class OrderRequest(BaseModel):
    customer_name: str
    restaurant_id: int
    customer_id: int
    priority: int = 2  # 1 = VIP/Urgent, 2 = Normal

@app.post("/place-order/")
def place_and_dispatch_order(order: OrderRequest):
    # Validation: Check if location IDs exist (Fixes 500 error)
    if order.restaurant_id not in engine.locations or order.customer_id not in engine.locations:
        raise HTTPException(
            status_code=404, 
            detail=f"Invalid Location ID. Available IDs: {list(engine.locations.keys())}"
        )

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT driver_id, driver_name, current_location_id FROM Drivers WHERE is_available = 1")
        drivers = cursor.fetchall()
        if not drivers:
            raise HTTPException(status_code=400, detail="All drivers are currently busy. Call /reset-drivers/ to free them.")

        # Min-Heap to find nearest driver
        driver_heap = []
        for d in drivers:
            dist, _ = engine.get_shortest_path(d['current_location_id'], order.restaurant_id)
            heapq.heappush(driver_heap, (dist, d['driver_id'], d['driver_name']))

        pickup_dist, best_driver_id, best_driver_name = heapq.heappop(driver_heap)
        delivery_dist, route_path = engine.get_shortest_path(order.restaurant_id, order.customer_id)
        total_dist = round(pickup_dist + delivery_dist, 2)

        cursor.execute('''
            INSERT INTO Orders (customer_name, restaurant_loc_id, customer_loc_id, priority, assigned_driver_id, total_distance, status)
            VALUES (?, ?, ?, ?, ?, ?, 'DISPATCHED')
        ''', (order.customer_name, order.restaurant_id, order.customer_id, order.priority, best_driver_id, total_dist))

        cursor.execute("UPDATE Drivers SET is_available = 0 WHERE driver_id = ?", (best_driver_id,))
        conn.commit()

        return {
            "status": "Success",
            "priority_level": "VIP (Urgent)" if order.priority == 1 else "Normal",
            "customer": order.customer_name,
            "assigned_driver": best_driver_name,
            "route": " -> ".join(route_path),
            "effective_distance_km": total_dist
        }
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@app.get("/analytics/")
def get_system_analytics():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT d.driver_name, d.is_available, COUNT(o.order_id) as total_orders, COALESCE(SUM(o.total_distance), 0) as total_km
        FROM Drivers d
        LEFT JOIN Orders o ON d.driver_id = o.assigned_driver_id
        GROUP BY d.driver_id
    ''')
    data = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return {"driver_performance": data}

@app.post("/reset-drivers/")
def reset_all_drivers():
    """Demo kosam andaru drivers ni malli Available cheyadaniki"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE Drivers SET is_available = 1")
    conn.commit()
    conn.close()
    return {"status": "All drivers are now available for new orders."}