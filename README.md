# Overstack - A Q&A Platform

## Description
Overstack is a robust question and answer platform built with Django, designed to foster knowledge sharing among developers and users. Similar to Stack Overflow, it provides a community-driven environment where users can ask questions, provide answers, and curate the best content through a voting system.

## Features
- **User Authentication:** Secure sign-up, login, and logout functionality.
- **Ask Questions:** Create and publish questions with titles and detailed descriptions.
- **Post Answers:** Contribute knowledge by posting answers to existing questions.
- **Voting System:** Community moderation through upvoting and downvoting of both questions and answers.
- **Question Feed:** Browse the latest questions, sorted by creation date.
- **Interactive UI:** User-friendly interface built with Django Templates.

## Tech Stack
- **Backend:** Python, Django 5.2.3
- **Database:** MySQL
- **Frontend:** Django Templates (HTML/CSS)
- **Dependencies:** `mysqlclient`

## Prerequisites
- Python 3.8+
- MySQL Server

## Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/yourusername/overstack.git
    cd overstack
    ```

2.  **Create a virtual environment (Optional but recommended):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows use `venv\Scripts\activate`
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure the Database:**
    -   Create a MySQL database named `overstack_db`.
    -   Update `overstack_project/settings.py` with your database credentials if they differ from the defaults:
        ```python
        DATABASES = {
            'default': {
                'ENGINE': 'django.db.backends.mysql',
                'NAME': 'overstack_db',
                'USER': 'root',       # Your MySQL username
                'PASSWORD': 'your_password', # Your MySQL password
                'HOST': 'localhost',
                'PORT': '3306',
            }
        }
        ```

5.  **Apply Migrations:**
    Run the following command to set up your database schema:
    ```bash
    python manage.py migrate
    ```

6.  **Create a Superuser (Optional):**
    To access the admin panel:
    ```bash
    python manage.py createsuperuser
    ```

7.  **Run the Development Server:**
    ```bash
    python manage.py runserver
    ```

## Usage
Once the server is running, navigate to `http://127.0.0.1:8000/` in your web browser.
-   **Home:** View the list of recent questions.
-   **Register/Login:** Create an account to start asking and answering.
-   **Ask Question:** Click "Ask Question" to post a new query.
-   **Question Detail:** Click on a question title to view details, answers, and vote.

## License
[MIT License](LICENSE)
