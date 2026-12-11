# Furniture Store Management System

Desktop application for managing a furniture store, developed using **Python, PyQt6 and PostgreSQL**.

## About the Project

The application is designed to automate the daily operations of a furniture store. It provides tools for managing products, customers, suppliers, inventory and sales orders through a graphical user interface.

The project demonstrates the use of object-oriented programming, database interaction, SQL queries and application architecture.

## Screenshots

### Clients
![Clients](screenshots/clients.png)

### Products
![Products](screenshots/products.png)

### Orders
![Orders](screenshots/orders.png)

### Inventory
![Inventory](screenshots/inventory.png)

## Features

- Product and category management
- Customer and supplier management
- Inventory tracking
- Stock receipt and write-off operations
- Order management
- User authentication and role management
- Dashboard with key business indicators
- Inventory movement history

## Technologies

- **Python** — application logic
- **PyQt6** — graphical user interface
- **PostgreSQL** — relational database
- **SQLAlchemy** — database interaction and ORM
- **SQL** — database queries and operations
- **Git** — version control

## Project Structure

```text
FurnitureStore_Python/
│
├── repository/       # Database operations
├── services/         # Business logic
├── sql/              # SQL scripts
├── ui/               # Application interface
├── screenshots/      # Application screenshots
│
├── config.py         # Application configuration
├── database.py       # Database connection
├── exceptions.py     # Custom exceptions
├── main.py           # Application entry point
├── models.py         # Data models
├── requirements.txt  # Project dependencies
├── .env.example      # Example environment variables
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/vixlofy/FurnitureStore_Python.git
```

### 2. Open the project directory

```bash
cd FurnitureStore_Python
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

**Windows:**

```bash
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure the database

- Make sure PostgreSQL is installed and running.
- Create a database for the application.
- Copy `.env.example` to `.env`.
- Configure the database connection parameters in `.env`.
- Execute the SQL initialization script from the `sql/` directory.

### 7. Run the application

```bash
python main.py
```

## Project Status

Educational project developed to gain practical experience in Python desktop application development, database design and SQL.

