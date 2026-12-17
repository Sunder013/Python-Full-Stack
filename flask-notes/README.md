# Notes and file manager

Register with an email OTP, sign in, create and search notes, upload files and export notes to Excel.

## Run locally

1. Create a fresh MySQL database and run [schema.sql](schema.sql) in it. The published version hashes passwords. Existing plaintext accounts are incompatible.
2. In a Python virtual environment run `python -m pip install -r requirements.txt`.
3. Set environment variables DB_USER, DB_PASSWORD, DB_NAME, FLASK_SECRET_KEY (a fresh random value), SMTP_USER (Gmail address) and SMTP_PASSWORD (app password). DB_HOST defaults to localhost. Keep credentials outside Git.
4. Start with `python app.py` and open http://127.0.0.1:5000. Use a test mailbox you control. The OTP expires in five minutes.

Local learning project. Use synthetic data only. Review CSRF protection, upload validation, OTP rate limits and database connection handling before deployment.
