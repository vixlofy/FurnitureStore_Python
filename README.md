# Furniture Store Management System

A desktop application for managing furniture store operations, developed with Python, PyQt6 and PostgreSQL.

## About the Project

The application provides tools for managing products, customers, suppliers, inventory and sales orders. It helps organize the main business processes of a furniture store through a graphical user interface.

## Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Product Management
![Products](screenshots/products.png)

### Order Management
![Orders](screenshots/orders.png)

### Inventory Management
![Inventory](screenshots/inventory.png)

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
- psycopg2
- python-dotenv

## Project Structure

| Directory / File | Description |
|---|---|
| `repository/` | Database access and queries |
| `services/` | Application business logic |
| `sql/` | SQL scripts |
| `ui/` | Graphical user interface |
| `config.py` | Application configuration |
| `database.py` | Database connection |
| `models.py` | Data models |
| `main.py` | Application entry point |
| `requirements.txt` | Python dependencies |

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/vixlofy/FurnitureStore_Python.git
cd FurnitureStore_Python
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows:

```powershell
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and specify your PostgreSQL connection settings.

### 6. Set up the database

Create a PostgreSQL database and execute the SQL initialization script from the `sql/` directory.

### 7. Run the application

```bash
python main.py
```

## Project Status

Educational project developed to gain practical experience in Python desktop application development, database integration and software architecture.
