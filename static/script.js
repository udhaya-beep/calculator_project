let display = document.getElementById("display");
let message = document.getElementById("message");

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
}

async function calculate() {

    let expression = display.value;

    if (expression.trim() === "") {
        return;
    }

    try {
        let response = await fetch("/calculate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                expression: expression
            })
        });

        let data = await response.json();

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