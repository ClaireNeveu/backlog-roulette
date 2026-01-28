# How to Use

Set up a [Google OAuth](https://drlee.io/how-to-setup-google-authentication-step-by-step-3707d0dffc77). Give it access to the  Google Sheets API (sheets.googleapis.com ). Put the details of that into your `credentials.json` file (see template).

Install [uv](https://docs.astral.sh/uv/).

Execute the following command:
```console
uv run python main.py -h
```

When you run any command that accesses the sheet a browser window will pop up to authenticate you. This will generate a `token.json` file. If you get an error your `token.json` file has expired and needs to be deleted.