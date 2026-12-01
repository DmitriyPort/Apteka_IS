from .db import connect

def add_medicine(name, category, price, unit="упак.", min_stock=0):
    if not name.strip() or not category.strip() or price < 0 or min_stock < 0:
        raise ValueError("Проверьте наименование, категорию, цену и минимальный остаток")
    with connect() as con:
        con.execute("INSERT INTO medicines(name,category,unit,price,min_stock) VALUES(?,?,?,?,?)",
                    (name.strip(), category.strip(), unit, price, min_stock))

def list_medicines():
    with connect() as con:
        return con.execute("SELECT * FROM medicines ORDER BY name").fetchall()

def get_medicine(medicine_id):
    with connect() as con:
        row = con.execute("SELECT * FROM medicines WHERE id=?", (medicine_id,)).fetchone()
    if row is None:
        raise LookupError("Препарат не найден")
    return row
