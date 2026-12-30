const user = JSON.parse(localStorage.getItem("campusfindUser"));

if (!user) {
    alert("Please login first.");
    window.location.href = "login.html";
}

async function loadMyReports() {

    const lostReports = document.getElementById("lostReports");
    const foundReports = document.getElementById("foundReports");

    try {

        const response = await fetch(
            "http://127.0.0.1:5000/my-reports?user_id=" +
            encodeURIComponent(user.user_id)
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Unable to load reports.");
        }

        document.getElementById("totalLost").textContent = data.total_lost;
        document.getElementById("totalFound").textContent = data.total_found;
        document.getElementById("totalReports").textContent = data.total_reports;

        function displayReports(items, container, emptyMessage) {

            container.innerHTML = "";

            if (!items || items.length === 0) {
                container.textContent = emptyMessage;
                return;
            }

            items.forEach(function(item) {

                const card = document.createElement("div");
                card.className = "auth-card";
                card.style.marginTop = "15px";

                const title = document.createElement("h3");
                title.textContent = item.item_name || "Unnamed Item";

                const details = document.createElement("p");

                const date =
                    item.item_date ||
                    item.date ||
                    item.created_at ||
                    item.report_date ||
                    "Not available";

                const location =
                    item.item_location ||
                    item.location ||
                    item.lost_location ||
                    item.found_location ||
                    "Not available";

                details.textContent =
                    "Category: " + (item.category || "Not available") +
                    " | Description: " + (item.description || "Not available") +
                    " | Date: " + date +
                    " | Location: " + location;

                card.appendChild(title);
                card.appendChild(details);

                container.appendChild(card);

            });
        }

        displayReports(
            data.lost_items,
            lostReports,
            "No lost reports yet."
        );

        displayReports(
            data.found_items,
            foundReports,
            "No found reports yet."
        );

    } catch (error) {

        lostReports.textContent = "Unable to load reports.";
        foundReports.textContent = "Unable to load reports.";

        console.error(error);
    }
}

if (user) {
    loadMyReports();
}