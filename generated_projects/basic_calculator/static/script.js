// static/script.js
// Vanilla ES6 script for the Basic Calculator UI.
// It attaches click handlers to the operation buttons, reads the numeric
// inputs, sends a POST request to the Flask ``/calculate`` endpoint, and
// updates the result or error display accordingly.

(() => {
    'use strict';

    /**
     * Helper to fetch DOM elements by selector.
     * @param {string} selector CSS selector.
     * @returns {HTMLElement}
     */
    const $ = (selector) => document.querySelector(selector);

    /**
     * Display the calculation result.
     * @param {number|string} value The result to show.
     */
    const showResult = (value) => {
        const resultEl = $('#result');
        resultEl.textContent = value;
        // Hide any previous error.
        const errorEl = $('#error');
        errorEl.style.display = 'none';
    };

    /**
     * Display an error message.
     * @param {string} msg The error text.
     */
    const showError = (msg) => {
        const errorEl = $('#error');
        errorEl.textContent = msg;
        errorEl.style.display = 'block';
        // Keep the previous result unchanged (or clear it if desired).
    };

    /**
     * Perform the calculation by calling the backend API.
     * @param {string} op Operation identifier (add, sub, mul, div).
     */
    const calculate = async (op) => {
        const num1Input = $('#num1');
        const num2Input = $('#num2');
        const raw1 = num1Input.value.trim();
        const raw2 = num2Input.value.trim();

        // Basic client‑side validation.
        if (raw1 === '' || raw2 === '') {
            showError('Both numbers must be provided.');
            return;
        }
        const num1 = Number(raw1);
        const num2 = Number(raw2);
        if (Number.isNaN(num1) || Number.isNaN(num2)) {
            showError('Both inputs must be valid numbers.');
            return;
        }
        // Optional pre‑check for division by zero to give instant feedback.
        if (op === 'div' && num2 === 0) {
            showError('Division by zero is not allowed.');
            return;
        }

        try {
            const response = await fetch('/calculate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json',
                },
                body: JSON.stringify({ num1, num2, op }),
            });

            const data = await response.json();
            if (!response.ok) {
                // Backend returned an error payload.
                const errMsg = data.error || 'An unknown error occurred.';
                showError(errMsg);
                return;
            }
            // Successful calculation.
            showResult(data.result);
        } catch (e) {
            // Network or unexpected error.
            console.error('Calculation request failed:', e);
            showError('Failed to communicate with the server.');
        }
    };

    /**
     * Initialise event listeners once the DOM is ready.
     */
    const init = () => {
        const buttons = document.querySelectorAll('.op-btn');
        buttons.forEach((btn) => {
            btn.addEventListener('click', (event) => {
                const op = event.currentTarget.dataset.op;
                if (op) {
                    calculate(op);
                }
            });
        });
    };

    // Wait for the document to be fully parsed before attaching listeners.
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
