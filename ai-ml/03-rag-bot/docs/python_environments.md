# Python virtual environments

A virtual environment is an isolated folder with its own Python interpreter and packages.
Create one with `python -m venv .venv`. Activate it on Linux or macOS with
`source .venv/bin/activate`, and on Windows with `.venv\Scripts\activate`.

Install dependencies with `pip install -r requirements.txt`. Freeze the exact versions
you use with `pip freeze > requirements.txt` so other people can reproduce your setup.

Never commit the `.venv` folder to Git. Add it to `.gitignore`.

## Secrets
API keys must be stored in environment variables or in a `.env` file that is listed in
`.gitignore`. If a key was ever pushed to a public repository, revoke it immediately and
create a new one, because deleting the file does not remove it from the commit history.
