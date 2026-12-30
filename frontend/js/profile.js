const API_URL = "http://127.0.0.1:5000";

let user = null;

try {
    user = JSON.parse(
        localStorage.getItem("campusfindUser") || "null"
    );
} catch (error) {
    user = null;
}

if (!user || !user.user_id) {

    alert("Please login first.");
    window.location.href = "login.html";

} else {

    document.getElementById("profileName").textContent =
        user.full_name || "Not available";

    document.getElementById("profileEmail").textContent =
        user.email || "Not available";

    document.getElementById("profileCollege").textContent =
        user.college_name || "Not available";

    document.getElementById("profileRole").textContent =
        user.role || "User";

    document.getElementById("profileDepartment").textContent =
        user.department || "Not provided";

}