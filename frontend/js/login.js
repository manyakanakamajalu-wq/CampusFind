const loginForm = document.getElementById("loginForm");

loginForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const email = document.getElementById("loginEmail").value.trim();
    const password = document.getElementById("loginPassword").value;

    if (password.length < 6) {
        alert("Password must contain at least 6 characters.");
        return;
    }

    if (!email.includes("@")) {
        alert("Please enter a valid email address.");
        return;
    }

    try {

        const response = await fetch("http://127.0.0.1:5000/login", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                email: email,
                password: password
            })
        });

        const result = await response.json();

        if (response.ok) {

            localStorage.setItem(
                "campusfindUser",
                JSON.stringify(result.user)
            );

            alert("Login successful! Welcome " + result.user.full_name);

            if (result.user.role === "admin") {
                window.location.href = "admin-dashboard.html";
            } else {
                window.location.href = "dashboard.html";
            }

        } else {

            alert(result.message || "Login failed.");

        }

    } catch (error) {

        alert("Unable to connect to the server. Please try again.");
        console.error(error);

    }

});