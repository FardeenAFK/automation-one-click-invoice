"""One-click invoice: one treatment record in, a finished invoice, an email draft and a text message out.

Run:  python3 run.py            (all sample records)
      python3 run.py T-501      (one record, like pressing the button on that row)
"""
import html, json, os, sys
from email.message import EmailMessage

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.environ.get("AFK_INPUT") or os.path.join(HERE, "sample")      # app.py points this at its own working copy
OUT = (os.environ.get("AFK_OUT") or os.path.join(HERE, "out"))
# three providers x two ways to pay = the six invoice versions staff used to keep straight by hand
PROVIDERS = {"north": ("North Dental Anesthesia", "NPI 0000000001"), "coast": ("Coastline Sedation Group", "NPI 0000000002"),
             "valley": ("Valley Mobile Anesthesia", "NPI 0000000003")}
PAYMENT = {"card": ("Pay in full by card", "https://pay.example.com/i/{id}"), "plan": ("Three monthly payments", "https://pay.example.com/plan/{id}")}


def build(t):
    name, npi = PROVIDERS[t["provider"]]
    label, link = PAYMENT[t["payment"]]
    link = link.format(id=t["id"])
    total = sum(i["qty"] * i["price"] for i in t["items"])
    rows = "".join(f"<tr><td>{html.escape(i['code'])}</td><td>{html.escape(i['desc'])}</td><td>{i['qty']}</td>"
                   f"<td>${i['price']:,.2f}</td><td>${i['qty'] * i['price']:,.2f}</td></tr>" for i in t["items"])
    page = (f"<!doctype html><meta charset='utf-8'><title>Invoice {t['id']}</title>"
            "<style>body{font:15px system-ui;max-width:720px;margin:40px auto}table{width:100%;border-collapse:collapse}"
            "td,th{border-bottom:1px solid #ddd;padding:8px;text-align:left}</style>"
            f"<h1>{html.escape(name)}</h1><p>{npi}</p><h2>Invoice {t['id']}</h2>"
            f"<p>Patient: {html.escape(t['patient'])}<br>Date of service: {t['date']}</p>"
            f"<table><tr><th>Code</th><th>Treatment</th><th>Qty</th><th>Price</th><th>Amount</th></tr>{rows}</table>"
            f"<h3>Total due: ${total:,.2f}</h3><p>{label}: <a href='{link}'>{link}</a></p>")
    folder = os.path.join(OUT, t["id"])
    os.makedirs(folder, exist_ok=True)
    open(os.path.join(folder, "invoice.html"), "w", encoding="utf-8").write(page)
    mail = EmailMessage()
    mail["To"], mail["From"], mail["Subject"] = t["email"], "billing@example.com", f"Your invoice {t['id']} from {name}"
    mail.set_content(f"Hi {t['patient'].split()[0]},\n\nYour invoice for {t['date']} is attached. Total due: ${total:,.2f}.\n{label}: {link}\n\nThank you,\n{name}")
    mail.add_attachment(page.encode(), maintype="text", subtype="html", filename=f"invoice-{t['id']}.html")
    open(os.path.join(folder, "email.eml"), "wb").write(bytes(mail))
    open(os.path.join(folder, "sms.txt"), "w").write(f"TO {t['phone']}\n{name}: your invoice {t['id']} (${total:,.2f}) is in your email. Pay here: {link}\n")
    return total


def main():
    records = json.load(open(os.path.join(IN, "treatments.json")))
    want = sys.argv[1] if len(sys.argv) > 1 else None
    done = [(t["id"], build(t)) for t in records if not want or t["id"] == want]
    for tid, total in done:
        print(f"{tid}: invoice, email and text ready (${total:,.2f})")
    print(f"{len(done)} invoices written to {OUT}. Open email.eml in a mail app to see the draft.")


if __name__ == "__main__":
    main()
