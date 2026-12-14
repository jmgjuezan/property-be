# About
This is an API project that delivers the RESTful endpoints that power the internal User Interface [Property Management](https://github.com/jmgjuezan/property).
And public User Interface [Property Portal]().

## Tools
* Git
* PyCharm

## Built using
* Python
* FastAPI
* Pydantic
* Uvicorn

## Installation
Using HTTP
```git clone https://github.com/jmgjuezan/property-be.git```

## Config
Create a copy of .env-template, name it .env then supply the values

## Project structure
property-be/\
├── app/\
│   ├── \_\_init\_\_.py\
│   ├── main.py\
│   ├── controller/\
│   │   ├── \_\_init\_\_.py\
│   │   └── (model)_controller.py\
│   ├── model/\
│   │   ├── \_\_init\_\_.py\
│   │   └── (name)_model.py\
│   ├── schema/\
│   │   ├── \_\_init\_\_.py\
│   │   └── (model)_schema.py\
│   ├── service/\
│   │   ├── \_\_init\_\_.py\
│   │   └── (model)_service.py\
│   ├── db/\
│   │   ├── \_\_init\_\_.py\
│   │   └── database.py\
│   └── util/\
│       ├── \_\_init\_\_.py\
│       └── (utility name).py\
└── requirements.txt

main.py - contains base REST APIs as well as import controllers

Controller - contains REST APIs separated into models, no business logic in this layer

Model - database collection representations, data to pass to the database

Schema - API body representations passed from UI

DB - handles database connection

Util - common code snippet or functions

## Database structure

Database used is mongodb, nosql, free tier

See https://github.com/jmgjuezan/property-be/tree/master/app/db

## Create virtual environment
```python -m venv .venv```

## Activate virtual environment
```.venv\Scripts\activate```

## Deactivate virtual environment
```deactivate```

## Download and install packages (Run inside active virtual environment)
```pip install -r requirements.txt```

## Force an upgrade and bypass any cached configurations
```pip install --upgrade --force-reinstall -r requirements.txt```

## Save or update packages (Run inside active virtual environment)
```pip freeze > requirements.txt```

## Start the application (Run inside active virtual environment)
```uvicorn app.main:app --reload```

## Local
[http://127.0.0.1:8000](http://127.0.0.1:8000)

## Swagger UI
[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## References
Password Hash - https://bcrypt-generator.com/

JWT - https://www.jwt.io/

## How to deploy (manually via vercel CLI)

1. Install [node](https://nodejs.org/en/download/current)
2. Install vercel using npm
```npm i -g vercel```
3. Login to vercel
```vercel login```
4. Deploy to vercel via CLI (Skip 1 to 3, if done once)
```vercel .```