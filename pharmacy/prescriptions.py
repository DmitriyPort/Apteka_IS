from .db import connect
from . import inventory

def create_prescription(patient_code, doctor, issue_date, items):
    """items: iterable of (medicine_id, quantity)."""
    if not patient_code.strip() or not doctor.strip() or not items:
        raise ValueError("Укажите код пациента, врача и состав рецепта")
    with connect() as con:
        cur = con.execute("INSERT INTO prescriptions(patient_code,doctor,issue_date,status) VALUES(?,?,?,'новый')",
                          (patient_code,doctor,issue_date))
        prescription_id = cur.lastrowid
        for medicine_id, quantity in items:
            if quantity <= 0:
                raise ValueError("Количество в рецепте должно быть положительным")
            con.execute("INSERT INTO prescription_items(prescription_id,medicine_id,quantity) VALUES(?,?,?)",
                        (prescription_id,medicine_id,quantity))
    return prescription_id

def fulfill_prescription(prescription_id, pharmacy_id, date):
    with connect() as con:
        row = con.execute("SELECT status FROM prescriptions WHERE id=?", (prescription_id,)).fetchone()
        if row is None:
            raise LookupError("Рецепт не найден")
        if row["status"] != "новый":
            raise ValueError("Рецепт уже обработан")
        items = con.execute("SELECT medicine_id,quantity FROM prescription_items WHERE prescription_id=?",
                            (prescription_id,)).fetchall()
    # Each issue validates stock; compensate is not needed because the operation is prechecked below.
    for item in items:
        current = sum(r["quantity"] for r in inventory.stock(item["medicine_id"], pharmacy_id))
        if current < item["quantity"]:
            raise ValueError(f"Недостаточно остатка препарата ID {item['medicine_id']}")
    for item in items:
        inventory.issue(item["medicine_id"], pharmacy_id, item["quantity"], date,
                        note=f"Отпуск по рецепту №{prescription_id}")
    with connect() as con:
        con.execute("UPDATE prescriptions SET status='выполнен' WHERE id=?", (prescription_id,))
