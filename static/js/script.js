
console.log("Campus Lost and Found Platform Loaded");

// REGISTER FORM
const registerForm = document.getElementById("registerForm");

if (registerForm) {
    registerForm.addEventListener("submit", async function(e) {
        e.preventDefault();

        const full_name = document.getElementById("full_name").value;
        const email = document.getElementById("email").value;
        const password = document.getElementById("password").value;
        const confirm_password = document.getElementById("confirm_password").value;

        // Password validation
        if (password !== confirm_password) {
            alert("Passwords do not match!");
            return;
        }

        try {
            const response = await fetch("/api/register", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    full_name,
                    email,
                    password
                })
            });

            const data = await response.json();

            if (response.ok) {
                alert("Registration Successful!");
                window.location.href = "/login";
            } else {
                alert(data.message || "Registration Failed!");
            }

        } catch (error) {
            alert("Server connection failed. Please try again.");
            console.error(error);
        }
    });
}


// LOGIN FORM
const loginForm = document.getElementById("loginForm");

if (loginForm) {
    loginForm.addEventListener("submit", async function(e) {
        e.preventDefault();

        const email = document.getElementById("email").value;
        const password = document.getElementById("password").value;

        try {
            const response = await fetch("/api/login", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                credentials: "include",
                body: JSON.stringify({
                    email,
                    password
                })
            });

            const data = await response.json();

            if (response.ok) {
                alert("Login Successful!");
                window.location.href = "/dashboard";
            } else {
                alert(data.message || "Login Failed!");
            }

        } catch (error) {
            alert("Server connection failed. Please try again.");
            console.error(error);
        }
    });
}

// LOST ITEM FORM

const lostForm = document.getElementById("lostForm");

if (lostForm) {
    lostForm.addEventListener("submit", async function(e) {
        e.preventDefault();

        const item_name = document.getElementById("item_name").value;
        const category = document.getElementById("category").value;
        const description = document.getElementById("description").value;
        const location = document.getElementById("location").value;
        const item_date = document.getElementById("item_date").value;
        const item_image = document.getElementById("item_image").files[0];

        const formData = new FormData();

        formData.append("item_name", item_name);
        formData.append("category", category);
        formData.append("description", description);
        formData.append("location", location);
        formData.append("item_date", item_date);
        formData.append("item_type", "lost");

        if (item_image) {
            formData.append("item_image", item_image);
        }

        try {
            const response = await fetch("/api/items", {
                method: "POST",
                credentials: "include",
                body: formData
            });

            const data = await response.json();

            if (response.ok) {
                alert("Lost Item Report Submitted Successfully!");
                lostForm.reset();
            } else {
                alert(data.message || "Unable to submit Lost Item.");
            }

        } catch (error) {
            alert("Server connection failed.");
            console.error(error);
        }
    });
}

// FOUND ITEM FORM

const foundForm = document.getElementById("foundForm");

if (foundForm) {
    foundForm.addEventListener("submit", async function(e) {
        e.preventDefault();

        const item_name = document.getElementById("item_name").value;
        const category = document.getElementById("category").value;
        const description = document.getElementById("description").value;
        const location = document.getElementById("location").value;
        const item_date = document.getElementById("item_date").value;
        const item_image = document.getElementById("item_image").files[0];

        const formData = new FormData();

        formData.append("item_name", item_name);
        formData.append("category", category);
        formData.append("description", description);
        formData.append("location", location);
        formData.append("item_date", item_date);
        formData.append("item_type", "found");

        if (item_image) {
            formData.append("item_image", item_image);
        }

        try {
            const response = await fetch("/api/items", {
                method: "POST",
                credentials: "include",
                body: formData
            });

            const data = await response.json();

            if (response.ok) {
                alert("Found Item Submitted Successfully!");
                foundForm.reset();
            } else {
                alert(data.message || "Unable to submit Found Item.");
            }

        } catch (error) {
            alert("Server connection failed.");
            console.error(error);
        }
    });
}
