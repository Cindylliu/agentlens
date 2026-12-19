import unittest
from agentlens.tools.invoice import read_invoice
from agentlens.tools.invoice import find_purchase_order

class InvoiceTest(unittest.TestCase):
    def test_invalid_invoice_id(self):
        invoice_id = 7788
        with self.assertRaises(TypeError):
            read_invoice(invoice_id) 

    def test_nonexistent_invoice(self):
        invoice_id = "nonExistent"
        with self.assertRaises(LookupError):
            read_invoice(invoice_id)

    def test_invalid_purchase_order_id(self):
        purchase_order_id = 7788
        with self.assertRaises(TypeError):
            find_purchase_order(purchase_order_id) 

    def test_nonexistent_purchase_order(self):
        purchase_order_id = "nonExistent"
        with self.assertRaises(LookupError):
            find_purchase_order(purchase_order_id) 

    def test_difference_invoice_purchase_order(self):
        invoice = read_invoice("INV-001")
        purchase_order = find_purchase_order(invoice["purchase_order_id"])
        difference = invoice["amount"] - purchase_order["amount"]
        self.assertEqual(difference, 300)
