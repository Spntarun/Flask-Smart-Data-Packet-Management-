# Smart Data Packet (Flask Application)

This is a Flask-based web application designed to simulate and manage smart data packets, network nodes, routing, intrusion detection, and user management. It provides a web interface for monitoring network activities and managing network components.

## Project Description

The application is built using Flask and uses MySQL as its database. Key features include:

*   **User Authentication and Authorization**: Users can log in and out. Admin users have additional privileges for user management.
*   **Node Management**: Add, edit, and delete network nodes with details like IP address, MAC address, location, and status.
*   **Routing Simulation**: Simulate data packet routing between nodes, generating a hop sequence.
*   **Intrusion Detection**: Simulate and log various types of network intrusions (e.g., DoS, spoofing, flooding, MITM) with severity levels.
*   **Packet Monitoring**: Track sent and received packets, including their source, destination, and status. Detailed logs for each packet's journey are also available.
*   **Database Setup**: A `db_setup.py` script is provided to create the necessary MySQL database and tables, including a default admin user.

## Installation

1.  **Prerequisites**:
    *   Python 3.x
    *   MySQL Server
    *   `pip` (Python package installer)

2.  **Clone the repository** (if you have Git initialized):
    ```bash
    # Assuming the repository is already cloned or you'll manually upload files
    # git clone <repository-url>
    # cd smartdatapacket
    ```

3.  **Create a virtual environment** (recommended):
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

4.  **Install dependencies**:
    ```bash
    pip install Flask mysql-connector-python
    ```

5.  **Database Setup**:
    *   Ensure your MySQL server is running.
    *   Update the database connection details in [`app.py`](app.py:12) and [`db_setup.py`](db_setup.py:11) if they differ from the defaults (host=`localhost`, user=`root`, password=``, database=`smartdatapacket_2025`).
    *   Run the database setup script:
        ```bash
        python db_setup.py
        ```
        This will create the `smartdatapacket_2025` database and all necessary tables, including a default admin user (`username: admin`, `password: admin123`).

## Usage

1.  **Run the Flask application**:
    ```bash
    python app.py
    ```

2.  **Access the application**: Open your web browser and go to `http://127.0.0.1:5000/`.

3.  **Login**: Use the default admin credentials (`username: admin`, `password: admin123`) to log in.

## Contributing

[Provide guidelines for contributing to your project.]

## License

[Specify the license under which your project is distributed.]