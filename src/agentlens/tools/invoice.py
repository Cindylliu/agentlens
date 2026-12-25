import json 
from pathlib import Path

def _find_record(file_path: str | Path, id_field: str, record_id: str) -> dict:
    """Search a JSON array file inside the data directory for a matching record.

    Args:
        file_path: Relative path or filename of the JSON file within the data directory.
        id_field: Key name used to identify each record (e.g., "invoice_id").
        record_id: Target identifier value to match.

    Returns:
        The first matching record dictionary from the JSON file.

    Raises:
        FileNotFoundError: If the target JSON file does not exist.
        KeyError: If an item in the JSON array does not contain `id_field`.
        LookupError: If no record matches `record_id`.
    """
    PROJECT_ROOT = Path(__file__).resolve().parents[3]
    json_path = PROJECT_ROOT / "data" / file_path

    if not json_path.exists():
        raise FileNotFoundError("the target JSON file does not exist")

    # 2. Open and parse the JSON into a Python dict/list
    with open(json_path, mode="r", encoding="utf-8") as file:
        data = json.load(file)

    for invoice_item in data:
        if id_field not in invoice_item:
            raise KeyError("the provided id_field is not in the JSON array")
        if invoice_item[id_field] == record_id:
            return invoice_item

    raise LookupError(f"{id_field} {record_id} was not found")


def read_invoice(invoice_id: str) -> dict:
    """Retrieve a single invoice record by its ID.

    Args:
        invoice_id: Unique string identifier of the invoice.

    Returns:
        A dictionary containing the invoice details.

    Raises:
        TypeError: If `invoice_id` is not a string.
    """
    if not isinstance(invoice_id, str):
        raise TypeError("The provided invoice id is not a string")
    return _find_record("invoices.json", "invoice_id", invoice_id)


def find_purchase_order(purchase_order_id: str) -> dict:
    """Retrieve a single purchase order record by its ID.

    Args:
        purchase_order_id: Unique string identifier of the purchase order.

    Returns:
        A dictionary containing the purchase order details.

    Raises:
        TypeError: If `purchase_order_id` is not a string.
    """
    if not isinstance(purchase_order_id, str):
        raise TypeError("The provided purchase order id is not a string")
    return _find_record("purchase_orders.json", "purchase_order_id", purchase_order_id)