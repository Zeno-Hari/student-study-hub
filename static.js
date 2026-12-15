
// Get logged-in user details
let currentRole = sessionStorage.getItem("userRole");
let currentName = sessionStorage.getItem("userName");

// Get HTML elements
const userPanel = document.getElementById("userPanel");
const guestLinks = document.getElementById("guestLinks");
const logoutButton = document.getElementById("logoutBtn");

// Check login status
if (currentRole) {

    // Show user profile
    userPanel.style.display = "flex";
    guestLinks.style.display = "none";

    // Display user name
    document.getElementById("userName").textContent =
        currentName || "Student";

    // Display user role
    document.getElementById("userRole").textContent =
        currentRole.toLowerCase() === "admin"
        ? "Administrator"
        : "Computer Science Student";

    // Display first letter in avatar
    document.getElementById("userAvatar").textContent =
        (currentName || "S").charAt(0).toUpperCase();

} else {

    // Show Login and Register links
    userPanel.style.display = "none";
    guestLinks.style.display = "flex";

}


// LOGOUT FUNCTIONALITY

if (logoutButton) {
    logoutButton.addEventListener("click", async function() {

        try {
            await fetch("/logout", {
                method: "POST"
            });

        } catch (error) {
            console.error("Logout Error:", error);

        } finally {
            sessionStorage.clear();
            window.location.replace("/login");
        }

    });
}


// Study Materials Upload
const uploadForm = document.getElementById("uploadForm");

if (uploadForm) {

    uploadForm.addEventListener("submit", async function(event) {

        event.preventDefault();

        const message = document.getElementById("message");
        const formData = new FormData(uploadForm);

        message.textContent = "Uploading...";

        try {

            const response = await fetch("/upload", {
                method: "POST",
                body: formData
            });

            const result = await response.json();

           if (result.success) {

    message.textContent = result.message;
    message.style.color = "green";

    uploadForm.reset();

loadMaterials();
loadDashboardStats();
} else {

                message.textContent = result.message;
                message.style.color = "red";

            }

        } catch (error) {

            console.error("Upload Error:", error);

            message.textContent = "Something went wrong. Please try again.";
            message.style.color = "red";

        }

    });

}

// --------------------------------
// LOAD DASHBOARD STATISTICS
// --------------------------------

async function loadDashboardStats() {

    try {

        const response = await fetch("/get_dashboard_stats");
        const result = await response.json();

        if (!result.success) {
            console.error("Unable to load dashboard statistics.");
            return;
        }

        document.getElementById("totalMaterials").textContent =
            result.total_materials;

        document.getElementById("totalSubjects").textContent =
            result.total_subjects;

        document.getElementById("totalStudents").textContent =
            result.total_students;

        document.getElementById("uploadCount").textContent =
            result.upload_count;

    } catch (error) {

        console.error("Dashboard Statistics Error:", error);

    }

}


// --------------------------------
// LOAD STUDY MATERIALS
// --------------------------------

async function loadMaterials() {

    const materialList = document.getElementById("materialList");

    if (!materialList) return;

    materialList.textContent = "Loading study materials...";

    try {

        const response = await fetch("/get_materials");
        const result = await response.json();

        if (!result.success) {
            materialList.textContent = "Unable to load materials.";
            return;
        }

        materialList.replaceChildren();

        if (result.materials.length === 0) {
            materialList.textContent = "No study materials uploaded yet.";
            return;
        }

        result.materials.forEach(material => {

            const card = document.createElement("div");
            card.className = "material-card";

            const icon = document.createElement("span");
            icon.className = "pdf-icon";
            icon.textContent = "📕";

            const heading = document.createElement("h3");
            heading.textContent = material.title;

            const subject = document.createElement("p");
            subject.textContent = "Subject: " + material.subject_name;

            const type = document.createElement("p");
            type.textContent = "Type: " +
                material.material_type.replace("_", " ");

            const date = document.createElement("p");
            date.textContent = "Uploaded: " + material.uploaded_at;

            const uploader = document.createElement("p");
            uploader.textContent = "Uploaded by: " + material.uploaded_by_name;

            const download = document.createElement("a");
            download.href = "/download/" + material.material_id;
            download.textContent = "Download PDF ↓";

            card.append(
                icon,
                heading,
                subject,
                type,
                date,
                uploader,
                download
            );

            materialList.appendChild(card);

        });

    } catch (error) {

        console.error("Loading Materials Error:", error);

        materialList.textContent = "Something went wrong while loading materials.";

    }

}


// Load materials when the page opens
document.addEventListener("DOMContentLoaded", function() {

    loadMaterials();
    loadDashboardStats();

});


// --------------------------------
// SEARCH MATERIALS
// --------------------------------

const searchInput = document.getElementById("search");

if (searchInput) {

    searchInput.addEventListener("input", function() {

        const searchText = this.value.toLowerCase();

        const cards = document.querySelectorAll(".material-card");

        cards.forEach(card => {

            const cardText = card.textContent.toLowerCase();

            card.style.display = cardText.includes(searchText)
                ? ""
                : "none";

        });

    });

}
