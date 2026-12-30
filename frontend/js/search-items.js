const searchForm = document.getElementById("searchForm");

searchForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const name = document.getElementById("searchName").value.trim();
    const category = document.getElementById("searchCategory").value;
    const type = document.getElementById("itemType").value;

    const results = document.getElementById("searchResults");

    results.innerHTML = "<p>Searching items...</p>";

    try {

        const params = new URLSearchParams({
            name: name,
            category: category,
            type: type
        });

        const response = await fetch(
            "http://127.0.0.1:5000/search-items?" + params
        );

        const data = await response.json();

        if (!response.ok) {
            results.innerHTML = "<p>" + data.message + "</p>";
            return;
        }

        if (data.items.length === 0) {
            results.innerHTML = "<p>No items found.</p>";
            return;
        }

        results.innerHTML = "<h3>Search Results</h3>";

        data.items.forEach(function(item) {

            let claimButton = "";

            if (item.item_type === "Found") {
                claimButton = `
                    <a href="claim-item.html?item_id=${item.item_id}"
                       class="btn"
                       style="display:inline-block; text-decoration:none; margin-top:10px;">
                       Request Claim
                    </a>
                `;
            }

            results.innerHTML += `
                <div class="auth-card" style="margin-top:15px;">

                    <h3>${item.item_name}</h3>

                    <p><strong>Type:</strong> ${item.item_type}</p>

                    <p><strong>Category:</strong> ${item.category}</p>

                    <p><strong>Description:</strong> ${item.description}</p>

                    <p><strong>Date:</strong> ${item.item_date}</p>

                    <p><strong>Location:</strong> ${item.item_location}</p>

                    ${claimButton}

                </div>
            `;

        });

    } catch (error) {

        results.innerHTML = "<p>Unable to connect to the server.</p>";

        console.error(error);

    }

});