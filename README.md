# One-click invoice

One treatment record in; a finished invoice, an email draft and a text message out.

## The problem it solves

A mobile dental anesthesia practice whose staff wrote each invoice by hand, saved a PDF, emailed it and texted the patient, across six invoice versions.

## Run it

Open it on a screen (the easy way):

```bash
python3 app.py
```

Your browser opens a page with the sample data on the left. Change anything, press **Run the automation**, and the files it makes appear on the right. Nothing leaves your computer.

Or run it in the terminal:

```bash
python3 run.py
```

It needs Python 3.9 or newer and nothing else. It reads the files in `sample/` and writes to `out/`.

## What you get

- `out/<id>/invoice.html`: the invoice, with the right provider and payment option
- `out/<id>/email.eml`: an email draft with the invoice attached (opens in any mail app)
- `out/<id>/sms.txt`: the text for the patient
- `python3 run.py T-501` does one record, like pressing the button on one row

## To use it for real

Read records from the practice's database and send through its real email and text services.

## Sending the emails

Emails are saved as drafts (`.eml` files you can open in any mail app). To send them from your own mail account:

```bash
python3 send.py --dry-run
```

That lists what would be sent. Set `SMTP_HOST`, `SMTP_USER`, `SMTP_PASS` and `SMTP_FROM` (see the top of `send.py`), then run `python3 send.py`. Without those, nothing is ever sent.

## Check that it works

```bash
python3 -m unittest discover tests
```

Four end-to-end checks: every output is made, a second run is safe, nothing is sent without a mail account, and the screen runs the tool.

## Where the idea comes from

This is my own demo build of the kind of automation described in a published case study: An unnamed dental anesthesia provider (built by SmartSuite Consulting with Make). [Read their story](https://community.make.com/t/how-to-fully-automate-your-invoicing-process-with-smartsuite-and-make/27896).

I did not build their system and have not worked with them. The sample data here is made up.

More automations: [afk-automations](https://github.com/FardeenAFK/afk-automations)
