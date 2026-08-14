# Basic Calculator

A lightweight web application that provides a simple calculator interface. Users can input two numbers, select an operation (addition, subtraction, multiplication, or division), and instantly see the result.

---

## Prerequisites

- Python **3.8** or newer installed on your system.
- `pip` (Python package installer) available in your PATH.

---

## Installation

1. **Clone the repository** (or download the source files) to a directory of your choice:
   ```bash
   git clone https://github.com/your-username/basic_calculator.git
   cd basic_calculator
   ```
   *If you already have the files, simply navigate to the project folder.*

2. **Create a virtual environment** (recommended) and activate it:
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install the required Python packages**:
   ```bash
   pip install -r requirements.txt
   ```
   This will install Flask, which is the only runtime dependency.

---

## Running the Application

With the virtual environment activated, start the Flask development server:
```bash
python app.py
```
You should see output similar to:
```
 * Running on http://0.0.0.0:5000/ (Press CTRL+C to quit)
 * Restarting with stat
 * Debugger is active!
```
The server is now listening on **port 5000**.

---

## Accessing the Calculator

Open a web browser and navigate to:
```
http://localhost:5000/
```
You will be presented with the calculator UI where you can:
- Enter two numeric values.
- Click one of the operation buttons (Add, Subtract, Multiply, Divide).
- View the result instantly, or see an error message if the input is invalid (e.g., division by zero).

---

## Development Notes

- The Flask app runs in **debug mode** by default for easier development. For production use, disable debug mode and consider using a production‑ready WSGI server (e.g., gunicorn).
- All arithmetic logic lives in `app.py`; the front‑end communicates with the `/calculate` JSON endpoint via `static/script.js`.

---

## License

This project is released under the MIT License. See the `LICENSE` file for details (if added).
