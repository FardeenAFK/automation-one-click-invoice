# One-click invoice

One treatment record in; a finished invoice, an email draft and a text message out.

![The tool running on its sample data](docs/demo.gif)

## Why this is useful

**Who it is for.** Practices, freelancers and studios that bill per job.

**What goes wrong by hand.** Each invoice is ten minutes of copying details into a template, saving a PDF, writing the email and texting the customer. With several versions of the invoice, the wrong one gets sent. Invoices that go out late get paid late.

**What changes.** The invoice goes out the moment the job is recorded, always in the right version, with the payment link in both the email and the text.

The practice in the original story reported 280 hours and over $19,000 saved a year. That figure is theirs, from what they have published, not a promise about your business.

![Three jobs done by hand become outputs made automatically](docs/how-it-works.svg)

## Try it in one minute

```bash
python3 app.py
```

Your browser opens a page with the sample data on the left. Change anything, press **Run the automation**, and the files it makes appear on the right. Nothing leaves your computer.

Or run it in the terminal with `python3 run.py`. It needs Python 3.9 or newer and nothing else. It reads `sample/` and writes to `out/`.

## What you get

- `out/<id>/invoice.html`: the invoice, with the right provider and payment option
- `out/<id>/email.eml`: an email draft with the invoice attached (opens in any mail app)
- `out/<id>/sms.txt`: the text for the patient
- `python3 run.py T-501` does one record, like pressing the button on one row

## When the data is messy

- An unknown provider or payment option, a price that is not a number, or a record with no treatment lines is skipped and listed in `out/problems.txt` with the reason. The other invoices still go out.
- Two records with the same id: the second is reported, not silently overwritten.
- Each line is rounded to the cent, so the lines always add up to the total.
- Asking for a record that does not exist (`python3 run.py T-999`) says so.
- Everything typed into a record is shown as text in the invoice; it can never run as code.

## Sending the emails

Emails are saved as drafts (`.eml` files you can open in any mail app). `python3 send.py --dry-run` lists what would be sent. To send from your own mail account, set `SMTP_HOST`, `SMTP_USER`, `SMTP_PASS` and `SMTP_FROM` (see the top of `send.py`) and run `python3 send.py`. Without those, nothing is ever sent.

## Check that it works

```bash
python3 -m unittest discover tests
```

## To use it for real

Read records from the practice's database and send through its real email and text services.

## Where the idea comes from

This is my own demo build of the kind of automation described in a published case study: An unnamed dental anesthesia provider (built by SmartSuite Consulting with Make). [Read their story](https://community.make.com/t/how-to-fully-automate-your-invoicing-process-with-smartsuite-and-make/27896).

I did not build their system and have not worked with them. The sample data here is made up.

More automations: [afk-automations](https://github.com/FardeenAFK/afk-automations)

More automations: [afk-automations](https://github.com/FardeenAFK/afk-automations)

More automations: [afk-automations](https://github.com/FardeenAFK/afk-automations)
