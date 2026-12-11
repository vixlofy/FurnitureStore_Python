# Furniture Store Management System

Desktop application for managing a furniture store, developed using Python, PyQt6 and PostgreSQL.

## About the project

The application is designed to automate the main operations of a furniture store, including product management, inventory control, customer management and order processing.

## Features

- Product and category management
- Supplier and customer management
- Inventory tracking
- Stock receipt and write-off operations
- Order management
- User authentication and role management
- Dashboard with key business indicators
- Inventory movement history

## Technologies

- Python
- PyQt6
- PostgreSQL
- SQLAlchemy
- SQL

## Project structure

- `repository/` — database operations
- `services/` — business logic
- `sql/` — SQL scripts
- `ui/` — application interface
- `models.py` — data models
- `database.py` — database connection
- `main.py` — application entry point

## Installation and launch

1. Clone the repository:

   ```bash
   git clone https://github.com/vixlofy/FurnitureStore_Python.git
   ```

2. Open the project directory:

   ```bash
   cd FurnitureStore-Python
   ```

3. Create a virtual environment:

   ```bash
   python -m venv .venv
   ```

4. Activate it on Windows:

   ```bash
   .venv\Scripts\activate
   ```

5. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

6. Configure the database connection using `.env.example`.

7. Create the PostgreSQL database and execute the SQL script from the `sql/` directory.

8. Run the application:

   ```bash
   python main.py
   ```

## Project status

Educational project developed for practical experience with Python, desktop application development and relational databases.
