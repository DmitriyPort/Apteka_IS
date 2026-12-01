from .db import connect
from .catalog import get_medicine

def receive(medicine_id, pharmacy_id, quantity, expiry_date, purchase_price, date, note="Поставка"):
    if quantity <= 0 or purchase_price < 0:
        raise ValueError("Количество должно быть положительным, цена — неотрицательной")
    get_medicine(medicine_id)
    with connect() as con:
        con.execute("INSERT INTO batches(medicine_id,pharmacy_id,quantity,expiry_date,purchase_price) VALUES(?,?,?,?,?)",
                    (medicine_id, pharmacy_id, quantity, expiry_date, purchase_price))
        con.execute("INSERT INTO movements(medicine_id,pharmacy_id,movement_type,quantity,unit_price,movement_date,note) VALUES(?,?,?,?,?,?,?)",
                    (medicine_id, pharmacy_id, "ПРИХОД", quantity, purchase_price, date, note))

def stock(medicine_id=None, pharmacy_id=None):
    sql = """SELECT m.id,m.name,p.name AS pharmacy,
             COALESCE(SUM(b.quantity),0) AS quantity,
             m.min_stock
             FROM medicines m CROSS JOIN pharmacies p
             LEFT JOIN batches b ON b.medicine_id=m.id AND b.pharmacy_id=p.id
             WHERE 1=1"""
    args = []
    if medicine_id is not None:
        sql += " AND m.id=?"; args.append(medicine_id)
    if pharmacy_id is not None:
        sql += " AND p.id=?"; args.append(pharmacy_id)
    sql += " GROUP BY m.id,p.id ORDER BY m.name,p.id"
    with connect() as con:
        return con.execute(sql, args).fetchall()

def issue(medicine_id, pharmacy_id, quantity, date, note="Продажа"):
    if quantity <= 0:
        raise ValueError("Количество расхода должно быть положительным")
    get_medicine(medicine_id)
    with connect() as con:
        rows = con.execute("""SELECT id,quantity,expiry_date,purchase_price
                              FROM batches WHERE medicine_id=? AND pharmacy_id=?
                              AND quantity>0 ORDER BY expiry_date,id""",
                           (medicine_id, pharmacy_id)).fetchall()
        available = sum(r["quantity"] for r in rows)
        if available < quantity:
            raise ValueError(f"Недостаточно остатка: доступно {available}, запрошено {quantity}")
        left = quantity
        for batch in rows:
            take = min(left, batch["quantity"])
            if take:
                con.execute("UPDATE batches SET quantity=quantity-? WHERE id=?", (take, batch["id"]))
                left -= take
            if left == 0:
                break
        med = con.execute("SELECT price FROM medicines WHERE id=?", (medicine_id,)).fetchone()
        con.execute("INSERT INTO movements(medicine_id,pharmacy_id,movement_type,quantity,unit_price,movement_date,note) VALUES(?,?,?,?,?,?,?)",
                    (medicine_id, pharmacy_id, "РАСХОД", quantity, med["price"], date, note))

def movement_report(date_from, date_to):
    with connect() as con:
        return con.execute("""SELECT movement_type, SUM(quantity) AS qty,
                              SUM(quantity*unit_price) AS amount
                              FROM movements WHERE movement_date BETWEEN ? AND ?
                              GROUP BY movement_type""", (date_from,date_to)).fetchall()
