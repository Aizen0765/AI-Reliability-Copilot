from src.rag.generator import Generator

generator = Generator()

question = "When will I get my refund?"

context = """
Refund Policy

Refunds are processed within 5 to 7 business days.

Refunds are credited to the customer's original payment method.

Cash on Delivery orders are refunded to the customer's bank account.

Shipping charges are non-refundable.
"""

answer = generator.generate(question, context)

print("=" * 60)
print("Question:")
print(question)

print("\nAnswer:")
print(answer)