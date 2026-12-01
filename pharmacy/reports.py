from .db import connect

def stock_report():
    with connect() as con:
        return con.execute("""SELECT m.name,p.name AS pharmacy,
            COALESCE(SUM(b.quantity),0) AS quantity,m.min_stock
            FROM medicines m CROSS JOIN pharmacies p
            LEFT JOIN batches b ON b.medicine_id=m.id AND b.pharmacy_id=p.id
            GROUP BY m.id,p.id ORDER BY m.name,p.id""").fetchall()

def sales_report(date_from, date_to):
    with connect() as con:
        return con.execute("""SELECT m.name,p.name AS pharmacy,
            SUM(mv.quantity) AS quantity,SUM(mv.quantity*mv.unit_price) AS revenue
            FROM movements mv JOIN medicines m ON m.id=mv.medicine_id
            JOIN pharmacies p ON p.id=mv.pharmacy_id
            WHERE mv.movement_type='РАСХОД' AND mv.movement_date BETWEEN ? AND ?
            GROUP BY m.id,p.id ORDER BY revenue DESC""", (date_from,date_to)).fetchall()

def turnover_report(date_from, date_to):
    with connect() as con:
        return con.execute("""SELECT movement_type,
            SUM(quantity*unit_price) AS amount
            FROM movements WHERE movement_date BETWEEN ? AND ?
            GROUP BY movement_type""", (date_from,date_to)).fetchall()
