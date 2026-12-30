const lostItemForm = document.getElementById("lostItemForm");

lostItemForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const user = JSON.parse(
        localStorage.getItem("campusfindUser")
    );

    if (!user) {
        alert("Please login first.");
        window.location.href = "login.html";
        return;
    }

    const formData = new FormData();

    formData.append("user_id", user.user_id);
    formData.append(
        "item_name",
        document.getElementById("itemName").value
    );
    formData.append(
        "category",
        document.getElementById("category").value
    );
    formData.append(
        "description",
        document.getElementById("description").value
    );
    formData.append(
        "lost_date",
        document.getElementById("lostDate").value
    );
    formData.append(
        "lost_location",
        document.getElementById("lostLocation").value
    );

    const photo = document.getElementById("itemPhoto").files[0];

    if (photo) {
        formData.append("item_photo", photo);
    }

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/report-lost",
            {
                method: "POST",
                body: formData
            }
        );

        const result = await response.json();

        if (response.ok) {
            alert(result.message);
            lostItemForm.reset();
        } else {
            alert(result.message);
        }

    } catch (error) {
        alert("Unable to connect to the server.");
        console.error("Report Lost Error:", error);
    }

});