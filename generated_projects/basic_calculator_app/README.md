# Basic Calculator App

## Overview
A lightweight web application that allows users to perform basic arithmetic operations—addition, subtraction, multiplication, and division—through a simple, intuitive user interface. The app consists of two numeric input fields, operation buttons, a result display area, and a clear button to reset the calculator.

## Features
- **Two numeric input fields** for entering operands.
- **Add, Subtract, Multiply, Divide** buttons that compute the respective operation.
- **Divide‑by‑zero handling** with a user‑friendly error message.
- **Result area** that displays the computed value.
- **Clear button** that resets both inputs and the result display.

## Project Structure
```
basic_calculator_app/
├── README.md        # This documentation file
├── index.html       # Main HTML page containing the UI
├── style.css        # Styling for the calculator UI
├── script.js        # JavaScript logic handling calculations
└── app.py           # Optional Python script to serve the app locally
```

## Prerequisites
- A modern web browser (Chrome, Firefox, Edge, Safari, etc.).
- **Optional:** Python 3.x installed on your system if you want to run a simple static HTTP server.

## Setup & Running the Application
1. **Clone or download** the repository to your local machine.
2. Open the `index.html` file directly in a web browser **or** start the optional Python static server (recommended for a smoother experience with relative paths).

### Running with Python's Built‑in HTTP Server
```bash
# Navigate to the project directory
cd path/to/basic_calculator_app

# Start the server (Python 3.x required)
python -m http.server 8000
```
The application will be accessible at: <http://localhost:8000>

### Opening Directly (No Server)
- Double‑click `index.html` or open it via *File → Open* in your browser.  All functionality works without a server, but some browsers may restrict certain features (e.g., loading external resources) when opened via the `file://` protocol.

## Usage
1. Enter numbers into the **Operand 1** and **Operand 2** fields.
2. Click one of the operation buttons (**Add**, **Subtract**, **Multiply**, **Divide**).
3. The result will appear in the **Result** area.
4. If you attempt to divide by zero, a clear error message will be shown instead of a `Infinity` value.
5. Press **Clear** to reset the inputs and result.

## Customization
- **Styling:** Modify `style.css` to change colors, fonts, layout, etc.
- **Logic:** Update `script.js` to add more operations or enhance validation.

## License
This project is released under the MIT License. See the `LICENSE` file (if added) for details.
