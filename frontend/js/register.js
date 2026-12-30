const form = document.getElementById("registerForm");

form.addEventListener("submit", async function(event) {
    event.preventDefault();

    const full_name = document.getElementById("name").value.trim();
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;
    const confirmPassword = document.getElementById("confirmPassword").value;
    const college_name = document.getElementById("college").value.trim();
    const role = document.getElementById("role").value;

    if (password.length < 6) {
        alert("Password must contain at least 6 characters.");
        return;
    }

    if (password !== confirmPassword) {
        alert("Passwords do not match!");
        return;
    }

    try {
        const response = await fetch("http://127.0.0.1:5000/register", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                full_name,
                email,
                password,
                college_name,
                role
            })
        });

        const result = await response.json();

        if (response.ok) {
            alert("Registration successful! Please login.");

            window.location.href = "login.html";

        } else {
            alert(result.message || "Registration failed.");
        }

    } catch (error) {
        alert("Unable to connect to the server. Please try again.");
        console.error("Registration Error:", error);
    }
});