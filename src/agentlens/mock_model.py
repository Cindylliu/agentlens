

def scripted_model(results, invoice_id="INV-001"):
    if not results:
        return {"name": "read_invoice", "arguments": {"invoice_id": invoice_id}}
    if len(results) == 1:
        order_id = results[0]["purchase_order_id"]
        return {"name": "find_purchase_order", "arguments": {"purchase_order_id": order_id}}
    return {"final": results[0]["amount"] - results[1]["amount"]}