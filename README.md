# CW2_CST1510_M01041173 - Week 11

**Week 11: Complete Web Application (OOP Refactoring)**  
Student Name: Emaan Fatima  
Student ID: M01041173  
Course: CST1510 - CW2 - Multi-Domain Intelligence Platform  

---

## Overview
In Week 11, the focus was on **refactoring the procedural code from previous weeks into a clean Object-Oriented Programming (OOP) structure**. The aim was to improve maintainability, readability, and scalability of the Multi-Domain Intelligence Platform.  

All the core entities were converted into **Python classes** with proper attributes, methods, and constructors. The dashboard, database interactions, and CRUD operations were integrated into **class methods**, making the code modular and easier to manage.

---

## Objectives
- Learn the **benefits of OOP** and software architecture principles
- Refactor code into **classes and methods**
- Apply **encapsulation, abstraction, and modular design**
- Document code clearly with **docstrings** and comments
- Prepare the project for final submission with clean, maintainable code

---

## Core Classes Created
1. **User**  
   - Handles registration, login, password hashing, and role-based access
   - Attributes: `username`, `password_hash`, `role`, `last_login`
   - Methods: `register()`, `login()`, `set_role()`, `verify_password()`

2. **SecurityIncident**  
   - Represents cybersecurity incidents  
   - Attributes: `id`, `date`, `type`, `severity`, `status`, `description`, `reported_by`  
   - Methods: `insert_incident()`, `update_incident()`, `delete_incident()`, `get_all_incidents()` and more

3. **ITTicket**  
   - Represents IT support tickets  
   - Attributes: `ticket_id`, `priority`, `status`, `category`, `description`, `assigned_to`, `created_date`, `resolved_date`  
   - Methods: `insert_ticket()`, `update_ticket()`, `delete_ticket()`, `get_all_tickets()`, `get_ticket_trend()`, `get_ticket_delays()` and more

4. **Dataset**  
   - Represents datasets used in Data Science domain  
   - Attributes: `name`, `category`, `source`, `record_count`, `file_size_mb`, `last_updated`  
   - Methods: `insert_dataset()`, `update_dataset()`, `delete_dataset()`, `get_all_datasets()`


## Outcomes
- Project is now **fully OOP-refactored**
- All **CRUD operations** are cleanly encapsulated in class methods
- Streamlit dashboard works seamlessly with OOP structure
- Code is maintainable, modular, and ready for scaling or AI integration


---

## Run the Application
- To run the program, no special commands are needed as the code has been designed to be modular and maintainable.  
- Ensure that all required Python modules are installed before running the application.  
- To launch the dashboard, use the following command in your terminal:

```bash
streamlit run Home.py


---

