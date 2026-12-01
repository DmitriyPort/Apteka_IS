from pharmacy.db import init_db
from pharmacy.catalog import add_medicine, list_medicines
from pharmacy.inventory import receive, issue, stock
from pharmacy.prescriptions import create_prescription, fulfill_prescription
from pharmacy.reports import sales_report, stock_report, turnover_report

def demo():
    init_db()
    if not list_medicines():
        add_medicine("Парацетамол 500 мг", "Обезболивающие", 85.0, min_stock=10)
        add_medicine("Аскорбиновая кислота", "Витамины", 60.0, min_stock=5)
        receive(1,1,100,"2027-12-31",50.0,"2026-12-01")
        receive(2,1,50,"2027-10-31",30.0,"2026-12-01")
    print("ИС «Аптека» — демонстрационный запуск")
    print("\\nСправочник:")
    for m in list_medicines(): print(dict(m))
    print("\\nОстатки:")
    for s in stock_report(): print(dict(s))
    print("\\nДля демонстрации рецепта используется препарат ID 1.")
    try:
        pid = create_prescription("P-001","Иванов И.И.","2026-12-01",[(1,2)])
        fulfill_prescription(pid,1,"2026-12-01")
        print(f"Рецепт №{pid} выполнен; расход 2 упаковки отражён в движении товаров.")
    except Exception as exc:
        print("Операция не выполнена:", exc)
    print("\\nПродажи/расходы за период:")
    for r in sales_report("2026-01-01","2026-12-31"): print(dict(r))
    print("\\nОборот:")
    for r in turnover_report("2026-01-01","2026-12-31"): print(dict(r))

if __name__ == "__main__":
    demo()
