# FORM & FIELD

FORM & FIELD is a Django storefront for considered everyday goods. It includes product discovery, customer accounts, a session-based shopping bag, and stock-aware checkout with order history.

## Features

- Featured homepage and searchable, category-filtered product collection
- Product detail pages with stock information and related products
- Session-based shopping bag with quantity updates and stock limits
- Customer registration, sign-in, and order history
- Checkout with delivery details, order snapshots, and inventory updates
- ₹99 delivery below ₹2,500; complimentary delivery at or above ₹2,500
- Newsletter subscriptions with email validation and duplicate handling
- Django Admin for products, orders, and newsletter subscriptions
- Responsive layouts and mobile navigation

Checkout records an order with payment due on delivery. No payment gateway is configured.

## Technologies

- Python 3.10+
- Django 5.2
- SQLite
- HTML, CSS, and JavaScript

## Installation

From the project directory, create and activate a virtual environment, then install the requirements:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1` after creating it with `py -m venv .venv`.

Set a local Django secret key in the shell. This value is generated on your machine and should not be committed:

```sh
export DJANGO_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(50))')"
```

Prepare a fresh local database and starter catalog:

```sh
python manage.py migrate
python manage.py seed_store
```

`seed_store` adds starter products if they are missing; it does not replace existing products. Create an admin account when needed:

```sh
python manage.py createsuperuser
```

## Run the development server

```sh
python manage.py runserver
```

Open <http://127.0.0.1:8000/> for the storefront and <http://127.0.0.1:8000/admin/> for Django Admin.

## Local data and deployment

The local SQLite database can contain customer accounts, order contact details, and addresses. Database files, `.env` files, virtual environments, and Python caches are excluded by `.gitignore`; keep them out of any upload. The repository does not include a database backup.

For public deployment, provide a private `DJANGO_SECRET_KEY`, set `DEBUG=False`, configure `ALLOWED_HOSTS`, HTTPS, and a production-ready database and server.
