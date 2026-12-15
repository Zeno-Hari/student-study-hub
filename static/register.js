
document.getElementById("registerForm").addEventListener("submit", async function(event) {

    event.preventDefault();

    const message = document.getElementById("message");

    const studentData = {
        name: document.getElementById("name").value.trim(),
        regno: document.getElementById("regno").value.trim(),
        email: document.getElementById("email").value.trim(),
        year: document.getElementById("year").value,
        password: document.getElementById("password").value,
        confirmPassword: document.getElementById("confirmPassword").value
    };

    if (studentData.password !== studentData.confirmPassword) {
        message.style.color = "red";
        message.textContent = "Passwords do not match.";
        return;
    }

    try {

        message.textContent = "Registering...";

        const response = await fetch("/register", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(studentData)
        });

        const result = await response.json();

        message.style.color = result.success ? "green" : "red";
        message.textContent = result.message;

        if (result.success) {
            document.getElementById("registerForm").reset();
        }

    } catch (error) {

        message.style.color = "red";
        message.textContent = "Unable to connect to the server.";

        console.error(error);
    }

});
