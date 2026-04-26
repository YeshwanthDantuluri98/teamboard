\# TeamBoard Backend



TeamBoard is a B2B Knowledge Base API service built with Django, Django REST Framework, PostgreSQL, Docker, and JWT authentication.



\## Features



\- Company registration with auto-generated API key

\- JWT login

\- Protected knowledge base search endpoint

\- Atomic query logging

\- Admin-only usage summary dashboard

\- PostgreSQL through Docker

\- Seed command for KB entries

\- Automated tests



\## Tech Stack



\- Python

\- Django

\- Django REST Framework

\- SimpleJWT

\- PostgreSQL

\- Docker



\## Project Structure



```txt

teamboard/

├── manage.py

├── requirements.txt

├── .env.example

├── .env

├── docker-compose.yml

├── README.md

├── teamboard/

│   ├── settings.py

│   ├── urls.py

│   ├── asgi.py

│   └── wsgi.py

├── api/

│   ├── models.py

│   ├── signals.py

│   ├── permissions.py

│   ├── serializers.py

│   ├── views.py

│   ├── urls.py

│   ├── admin.py

│   ├── tests.py

│   └── management/

│       └── commands/

│           └── seed\_kb.py

└── postman/

&#x20;   └── TeamBoard.postman\_collection.json

