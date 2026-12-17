
const display = document.getElementById("display");
const message = document.getElementById("message");

function appendValue(value) {

    if (display.value === "Error") {
        display.value = "";
    }

    display.value += value;
    message.innerText = "";
}

function clearDisplay() {

    display.value = "";
    message.innerText = "";
}

function deleteLast() {

    display.value = display.value.slice(0, -1);
    message.innerText = "";
}

async function calculate() {

    const expression = display.value.trim();

    if (expression === "") {
        message.innerText = "Enter a calculation";
        return;
    }

    try {

        const response = await fetch("/calculate", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                expression: expression
            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Calculation failed");
        }

        display.value = data.result;

        message.innerText = "Saved to MySQL successfully!";

    } catch (error) {

        display.value = "Error";
        message.innerText = error.message;

    }
}
