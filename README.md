# Shortener Link

A simple URL shortener built with Streamlit and Supabase.
Create custom short URLs, manage existing links, and track basic click counts through a public web application.

## Features

- Custom URL aliases
- Automatically generated aliases
- Public URL redirection
- Link activation and deactivation
- Link deletion
- Basic click tracking
- Persistent PostgreSQL storage

## Technology

- Python
- Streamlit
- Supabase PostgreSQL
- Streamlit Community Cloud

## Installation

```bash
git clone https://github.com/Faruq871/Shortener-Link.git
cd Shortener-Link
pip install -r requirements.txt
```

## Database Setup

1. Create a Supabase project.
2. Open the SQL Editor.
3. Execute `schema.sql`.
4. Copy your project URL and service-role key.


## Streamlit Secrets

Add the following values in the application settings:

```toml
SUPABASE_URL = "https://YOUR-PROJECT.supabase.co"
SUPABASE_SERVICE_ROLE_KEY = "YOUR-SERVICE-ROLE-KEY"
SHORTENER_BASE_URL = "https://YOUR-APP-NAME.streamlit.app"
```

## Short URL Format

```text
https://YOUR-APP-NAME.streamlit.app/?go=custom-alias
```
