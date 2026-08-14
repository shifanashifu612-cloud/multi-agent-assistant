// static/script.js
// Basic Calculator App – JavaScript Logic
// -------------------------------------------------
// This script captures button clicks, builds the numeric input,
// performs the selected arithmetic operation (addition, subtraction,
// multiplication, division) and updates the UI in real time. It also
// handles division‑by‑zero errors and provides a clear function.
// -------------------------------------------------

(() => {
  // ----- DOM ELEMENTS -------------------------------------------------------
  const inputEl = document.getElementById('calc-input');
  const resultEl = document.getElementById('calc-result');
  const numberButtons = document.querySelectorAll('.btn.number');
  const decimalButton = document.querySelector('.btn.decimal');
  const operatorButtons = document.querySelectorAll('.btn.operator');
  const clearButton = document.getElementById('clear');
  const equalsButton = document.getElementById('equals');

  // ----- STATE ---------------------------------------------------------------
  let firstOperand = null; // Number
  let operator = null; // '+', '-', '*', '/'
  let waitingForSecond = false; // true after an operator is chosen

  // ----- HELPERS -------------------------------------------------------------
  const formatResult = (value) => {
    // Remove trailing zeros for integers, keep up to 12 decimal places.
    if (Number.isFinite(value)) {
      const str = Number(value).toString();
      if (str.includes('e')) return str; // scientific notation for very large/small numbers
      const [intPart, decPart] = str.split('.');
      if (!decPart) return intPart;
      // Trim unnecessary trailing zeros
      const trimmed = decPart.replace(/0+$/g, '');
      return trimmed ? `${intPart}.${trimmed}` : intPart;
    }
    return 'Error';
  };

  const updateResult = (message) => {
    resultEl.textContent = `Result: ${message}`;
  };

  const resetCalculator = () => {
    firstOperand = null;
    operator = null;
    waitingForSecond = false;
    inputEl.value = '';
    updateResult('0');
  };

  // ----- INPUT HANDLING ------------------------------------------------------
  const appendToInput = (char) => {
    if (waitingForSecond) {
      // Starting a new number after an operator
      inputEl.value = char;
      waitingForSecond = false;
    } else {
      // Prevent leading zeros like "00" unless after a decimal point
      if (inputEl.value === '0' && char !== '.') {
        inputEl.value = char;
      } else {
        inputEl.value += char;
      }
    }
  };

  // ----- EVENT LISTENERS -----------------------------------------------------
  // Number buttons (0‑9)
  numberButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      const val = btn.dataset.value;
      appendToInput(val);
    });
  });

  // Decimal point
  decimalButton.addEventListener('click', () => {
    if (waitingForSecond) {
      // Start new number with "0."
      inputEl.value = '0.';
      waitingForSecond = false;
      return;
    }
    if (!inputEl.value.includes('.')) {
      // If input is empty, start with "0."
      inputEl.value = inputEl.value ? `${inputEl.value}.` : '0.';
    }
  });

  // Operator buttons (+, -, *, /)
  operatorButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      const op = btn.dataset.op;
      // If we already have a pending operation and the user presses another operator,
      // compute the intermediate result first.
      if (operator && !waitingForSecond) {
        // Perform pending calculation before overriding operator
        equalsButton.click();
      }
      const current = parseFloat(inputEl.value) || 0;
      firstOperand = current;
      operator = op;
      waitingForSecond = true;
    });
  });

  // Clear button – resets everything
  clearButton.addEventListener('click', () => {
    resetCalculator();
  });

  // Equals button – performs the calculation
  equalsButton.addEventListener('click', () => {
    if (!operator) {
      // Nothing to compute – just show current input as result
      const val = parseFloat(inputEl.value) || 0;
      updateResult(formatResult(val));
      return;
    }
    const secondOperand = parseFloat(inputEl.value) || 0;
    let result;
    switch (operator) {
      case '+':
        result = firstOperand + secondOperand;
        break;
      case '-':
        result = firstOperand - secondOperand;
        break;
      case '*':
        result = firstOperand * secondOperand;
        break;
      case '/':
        if (secondOperand === 0) {
          updateResult('Error: Division by zero');
          // Keep state so user can correct the second operand
          return;
        }
        result = firstOperand / secondOperand;
        break;
      default:
        result = NaN;
    }
    // Update UI
    const formatted = formatResult(result);
    updateResult(formatted);
    // Prepare for next operation – treat result as first operand
    inputEl.value = formatted;
    firstOperand = result;
    operator = null;
    waitingForSecond = false;
  });

  // Initialise calculator on page load
  resetCalculator();
})();
