// script.js
// Basic Calculator App – JavaScript logic
// -------------------------------------------------
// This script attaches event listeners to the calculator buttons,
// reads numeric input values, performs the requested arithmetic
// operation, handles divide‑by‑zero and input validation, and updates
// the result display. It also provides a clear function to reset the
// UI.
// -------------------------------------------------

'use strict';

// Grab DOM elements once the document is ready
document.addEventListener('DOMContentLoaded', () => {
  const operand1El = document.getElementById('operand1');
  const operand2El = document.getElementById('operand2');
  const resultEl = document.getElementById('result');

  const addBtn = document.getElementById('addBtn');
  const subtractBtn = document.getElementById('subtractBtn');
  const multiplyBtn = document.getElementById('multiplyBtn');
  const divideBtn = document.getElementById('divideBtn');
  const clearBtn = document.getElementById('clearBtn');

  /**
   * Retrieve numeric values from the two input fields.
   * Returns an object { a, b, valid } where `valid` is false if either
   * input is empty or not a number.
   */
  function getOperands() {
    const a = parseFloat(operand1El.value);
    const b = parseFloat(operand2El.value);
    const aValid = !Number.isNaN(a);
    const bValid = !Number.isNaN(b);
    return {
      a,
      b,
      valid: aValid && bValid,
    };
  }

  /**
   * Display a result or an error message.
   * @param {string|number} message - The text to show in the result area.
   */
  function displayResult(message) {
    resultEl.textContent = String(message);
  }

  /**
   * Generic handler for binary operations.
   * @param {(a:number,b:number)=>number} operation - Function performing the calculation.
   * @param {string} [errorMessage] - Optional error message to show when validation fails.
   */
  function handleOperation(operation, errorMessage = 'Please enter valid numbers in both fields.') {
    const { a, b, valid } = getOperands();
    if (!valid) {
      displayResult(errorMessage);
      return;
    }
    const result = operation(a, b);
    displayResult(result);
  }

  // Attach click listeners for each arithmetic button
  addBtn.addEventListener('click', () => {
    handleOperation((a, b) => a + b);
  });

  subtractBtn.addEventListener('click', () => {
    handleOperation((a, b) => a - b);
  });

  multiplyBtn.addEventListener('click', () => {
    handleOperation((a, b) => a * b);
  });

  divideBtn.addEventListener('click', () => {
    const { a, b, valid } = getOperands();
    if (!valid) {
      displayResult('Please enter valid numbers in both fields.');
      return;
    }
    if (b === 0) {
      displayResult('Error: Division by zero');
      return;
    }
    const result = a / b;
    displayResult(result);
  });

  // Clear button resets inputs and result display
  clearBtn.addEventListener('click', () => {
    operand1El.value = '';
    operand2El.value = '';
    displayResult('—'); // em dash matches initial UI state
    // Return focus to the first operand for better UX
    operand1El.focus();
  });
});
