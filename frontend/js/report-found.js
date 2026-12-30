const foundItemForm = document.getElementById("foundItemForm");

foundItemForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const user = JSON.parse(localStorage.getItem("campusfindUser"));

    if (!user) {
        alert("Please login first.");
        window.location.href = "login.html";
        return;
    }

    const formData = new FormData();

    formData.append("user_id", user.user_id);
    formData.append("item_name", document.getElementById("itemName").value);
    formData.append("category", document.getElementById("category").value);
    formData.append("description", document.getElementById("description").value);
    formData.append("found_date", document.getElementById("foundDate").value);
    formData.append("found_location", document.getElementById("foundLocation").value);

    const photo = document.getElementById("itemPhoto").files[0];

    if (photo) {
        formData.append("itemPhoto", photo);
    }

    try {

        const response = await fetch("http://127.0.0.1:5000/report-found", {
            method: "POST",
            body: formData
        });

        const result = await response.json();

        if (response.ok) {
            alert(result.message);
            foundItemForm.reset();
        } else {
            alert(result.message);
        }

    } catch (error) {
        alert("Unable to connect to the server.");
        console.error(error);
    }

});