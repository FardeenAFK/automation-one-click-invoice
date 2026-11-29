"""One-click invoice: one treatment record in; a finished invoice, an email draft and a text message out.

Run:  python3 run.py            (all sample records)
      python3 run.py T-501      (one record, like pressing the button on that row)

A record that cannot be invoiced (unknown provider, no items, a price that is not a number) is skipped and listed
in out/problems.txt; the rest still run.
"""
import html, os, sys
from decimal import ROUND_HALF_UP, Decimal
from email.message import EmailMessage
from urllib.parse import quote

from common import IN, OUT, Problems, a_date, need, number, one_line, read_json, slug, stop, write

# three providers x two ways to pay = the six invoice versions staff used to keep straight by hand
PROVIDERS = {"north": ("North Dental Anesthesia", "NPI 0000000001"), "coast": ("Coastline Sedation Group", "NPI 0000000002"),
             "valley": ("Valley Mobile Anesthesia", "NPI 0000000003")}
PAYMENT = {"card": ("Pay in full by card", "https://pay.example.com/i/"), "plan": ("Three monthly payments", "https://pay.example.com/plan/")}
CENT = Decimal("0.01")


def money(x):
    return f"${x:,.2f}"


def build(t):
    need(t, "id", "patient", "email", "phone", "provider", "payment", "date")
    tid, e = one_line(t["id"]), html.escape
    prov, pay = one_line(t["provider"]).lower(), one_line(t["payment"]).lower()
    if prov not in PROVIDERS:
        raise ValueError(f"provider '{one_line(t['provider'])}' is not one of {', '.join(PROVIDERS)}")
    if pay not in PAYMENT:
        raise ValueError(f"payment '{one_line(t['payment'])}' is not one of {', '.join(PAYMENT)}")
    when = a_date(t["date"], "date of service")
    if not isinstance(t.get("items"), list) or not t["items"]:
        raise ValueError("there are no treatment lines to bill")
    (name, npi), (label, base) = PROVIDERS[prov], PAYMENT[pay]
    link = base + quote(tid, safe="")
    rows, total = "", Decimal(0)
    for i in t["items"]:
        qty, price = number(i.get("qty"), "quantity"), number(i.get("price"), "price")
        if qty <= 0 or price < 0:
            raise ValueError("a quantity must be above zero and a price cannot be negative")
        line = (Decimal(str(qty)) * Decimal(str(price))).quantize(CENT, ROUND_HALF_UP)   # each line rounded, so the lines add up to the total
        total += line
        rows += (f"<tr><td>{e(one_line(i.get('code')))}</td><td>{e(one_line(i.get('desc')))}</td><td>{qty:g}</td>"
                 f"<td>{money(Decimal(str(price)))}</td><td>{money(line)}</td></tr>")
    patient = one_line(t["patient"])
    page = ("<!doctype html><meta charset='utf-8'><title>Invoice " + e(tid) + "</title>"
            "<style>body{font:15px system-ui;max-width:720px;margin:40px auto;padding:0 16px}table{width:100%;border-collapse:collapse}"
            "td,th{border-bottom:1px solid #ddd;padding:8px;text-align:left}</style>"
            f"<h1>{e(name)}</h1><p>{npi}</p><h2>Invoice {e(tid)}</h2><p>Patient: {e(patient)}<br>Date of service: {when.isoformat()}</p>"
            f"<table><tr><th>Code</th><th>Treatment</th><th>Qty</th><th>Price</th><th>Amount</th></tr>{rows}</table>"
            f"<h3>Total due: {money(total)}</h3><p>{label}: <a href=\"{e(link, quote=True)}\">{e(link)}</a></p>")
    folder = os.path.join(OUT, slug(tid, "invoice"))
    write(os.path.join(folder, "invoice.html"), page)
    mail = EmailMessage()
    mail["To"], mail["From"], mail["Subject"] = one_line(t["email"]), "billing@example.com", f"Your invoice {tid} from {name}"
    mail.set_content(f"Hi {patient.split()[0]},\n\nYour invoice for {when.isoformat()} is attached. Total due: {money(total)}.\n{label}: {link}\n\nThank you,\n{name}")
    mail.add_attachment(page.encode("utf-8"), maintype="text", subtype="html", filename=f"invoice-{slug(tid)}.html")
    with open(os.path.join(folder, "email.eml"), "wb") as f:
        f.write(bytes(mail))
    write(os.path.join(folder, "sms.txt"), f"TO {one_line(t['phone'])}\n{name}: your invoice {tid} ({money(total)}) is in your email. Pay here: {link}\n")
    return total


def main():
    try:
        records = read_json(os.path.join(IN, "treatments.json"))
    except ValueError as e:
        stop(f"treatments.json could not be read: {e}")
    if not isinstance(records, list):
        stop("treatments.json should be a list of treatment records.")
    want = one_line(sys.argv[1]).lower() if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else None
    problems, done, used = Problems(), [], set()
    for n, t in enumerate(records, 1):
        label = one_line(t.get("id")) if isinstance(t, dict) and one_line(t.get("id")) else f"record {n}"
        if want and label.lower() != want:
            continue
        try:
            if not isinstance(t, dict):
                raise ValueError("this is not a treatment record")
            if slug(label) in used:
                raise ValueError("another record already uses this id, so this one was not invoiced")
            total = build(t)
            used.add(slug(label))
            done.append((label, total))
        except (ValueError, KeyError, IndexError, TypeError, AttributeError) as e:
            problems.add(label, str(e))
    os.makedirs(OUT, exist_ok=True)
    problems.save()
    if want and not done and not problems.items:
        stop(f"There is no record with the id {sys.argv[1]}.")
    for tid, total in done:
        print(f"{tid}: invoice, email and text ready ({money(total)})")
    print(f"{len(done)} invoices written." + problems.tail())


if __name__ == "__main__":
    main()
