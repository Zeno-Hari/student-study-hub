
document.getElementById("loginForm").addEventListener("submit", async function(event) {

    event.preventDefault();

    const message = document.getElementById("message");
    const loginButton = document.getElementById("loginButton");

    const loginData = {
        role: document.getElementById("role").value,
        email: document.getElementById("email").value.trim(),
        password: document.getElementById("password").value
    };

    try {

        message.style.color = "blue";
        message.textContent = "Checking login...";

        loginButton.disabled = true;

        const response = await fetch("/login", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(loginData)
        });

        const result = await response.json();

        if (result.success) {

            sessionStorage.setItem("userId", result.user.user_id);
            sessionStorage.setItem("userName", result.user.name);
            sessionStorage.setItem("userRole", result.user.role);

            message.style.color = "green";
            message.textContent = "Login successful!";

            window.location.href = "/";

        } else {

            message.style.color = "red";
            message.textContent = result.message;

        }

    } catch (error) {

        message.style.color = "red";
        message.textContent = "Unable to connect to server.";

        console.error("Login Error:", error);

    } finally {

        loginButton.disabled = false;

    }

});
