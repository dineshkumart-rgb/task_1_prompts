from pathlib import Path
TICKETS = [
    ("T01", "My card was charged twice for last month's invoice.", "Billing", "High"),
    ("T02", "Getting a 500 error whenever I export CSV reports.", "Technical", "High"),
    ("T03", "I forgot my password and the reset email isn't arriving.", "Account", "Medium"),
    ("T04", "Tracking shows delivered, but no package is at my door.", "Shipping", "High"),
    ("T05", "Can I get a PDF copy of your SOC2 compliance summary?", "General", "Low"),
    ("T06", "Suspected unauthorized login from another country on my account.", "Account", "Urgent"),
    ("T07", "App crashes immediately on launch after today's update.", "Technical", "Urgent"),
    ("T08", "Need to update the billing address for future receipts.", "Billing", "Low"),
    ("T09", "My order hasn't shipped yet; estimated date was yesterday.", "Shipping", "Medium"),
    ("T10", "Do you offer student discounts on annual plans?", "General", "Low"),
]
for p in ["prompts/v1.txt", "prompts/v2.txt", "prompts/v3.txt"]:
    print(p, len(Path(p).read_text(encoding="utf-8")))
