
console.log("Campus Lost and Found Platform Loaded");

// COMMON VALIDATION FUNCTIONS

function isValidEmail(email) {
    const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailPattern.test(email.trim());
}

async function getResponseData(response) {
    const contentType = response.headers.get("content-type") || "";

    if (contentType.includes("application/json")) {
        return await response.json();
    }

    throw new Error("Invalid server response. Please try again.");
}


// REGISTER FORM

const registerForm = document.getElementById("registerForm");

if (registerForm) {
    registerForm.addEventListener("submit", async function(e) {
        e.preventDefault();

        const full_name = document.getElementById("full_name").value.trim();
        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;
        const confirm_password = document.getElementById("confirm_password").value;

        if (full_name.length < 3) {
            alert("Name must contain at least 3 characters!");
            return;
        }

        if (!isValidEmail(email)) {
            alert("Please enter a valid email address!");
            return;
        }

        if (password.length < 8) {
            alert("Password must contain at least 8 characters!");
            return;
        }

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

            const data = await getResponseData(response);

            if (response.ok) {
                alert("Registration Successful!");
                window.location.href = "/login";
            } else {
                alert(data.message || "Registration Failed!");
            }

        } catch (error) {
            alert(error.message || "Server connection failed.");
            console.error(error);
        }
    });
}


// LOGIN FORM

const loginForm = document.getElementById("loginForm");

if (loginForm) {
    loginForm.addEventListener("submit", async function(e) {
        e.preventDefault();

        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;

        if (!isValidEmail(email)) {
            alert("Please enter a valid email address!");
            return;
        }

        if (password.length === 0) {
            alert("Please enter your password!");
            return;
        }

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

            const data = await getResponseData(response);

            if (response.ok) {
                alert("Login Successful!");
                window.location.href = "/dashboard";
            } else {
                alert(data.message || "Login Failed!");
            }

        } catch (error) {
            alert(error.message || "Server connection failed.");
            console.error(error);
        }
    });
}


// COMMON ITEM FORM VALIDATION

function validateItemForm(form) {
    const item_name = form.querySelector("#item_name").value.trim();
    const category = form.querySelector("#category").value.trim();
    const description = form.querySelector("#description").value.trim();
    const location = form.querySelector("#location").value.trim();
    const item_date = form.querySelector("#item_date").value;
    const imageInput = form.querySelector("#item_image");

    if (item_name.length < 2) {
        alert("Item name must contain at least 2 characters!");
        return false;
    }

    if (!category) {
        alert("Please select an item category!");
        return false;
    }

    if (description.length < 5) {
        alert("Description must contain at least 5 characters!");
        return false;
    }

    if (location.length < 2) {
        alert("Please enter a valid location!");
        return false;
    }

    if (!item_date) {
        alert("Please select the item date!");
        return false;
    }

    if (item_date > new Date().toISOString().split("T")[0]) {
        alert("Item date cannot be in the future!");
        return false;
    }

    if (imageInput && imageInput.files.length > 0) {
        const file = imageInput.files[0];
        const allowedTypes = ["image/jpeg", "image/png", "image/webp"];
        const maxSize = 5 * 1024 * 1024;

        if (!allowedTypes.includes(file.type)) {
            alert("Only JPG, PNG and WEBP images are allowed!");
            return false;
        }

        if (file.size > maxSize) {
            alert("Image size must be less than 5 MB!");
            return false;
        }
    }

    return true;
}


// LOST ITEM FORM

const lostForm = document.getElementById("lostForm");

if (lostForm) {
    lostForm.addEventListener("submit", async function(e) {
        e.preventDefault();

        if (!validateItemForm(lostForm)) {
            return;
        }

        const formData = new FormData(lostForm);
        formData.set("item_type", "lost");

        try {
            const response = await fetch("/api/items", {
                method: "POST",
                credentials: "include",
                body: formData
            });

            const data = await getResponseData(response);

            if (response.ok) {
                alert("Lost Item Report Submitted Successfully!");
                lostForm.reset();
            } else {
                alert(data.message || "Unable to submit Lost Item.");
            }

        } catch (error) {
            alert(error.message || "Server connection failed.");
            console.error(error);
        }
    });
}


// FOUND ITEM FORM

const foundForm = document.getElementById("foundForm");

if (foundForm) {
    foundForm.addEventListener("submit", async function(e) {
        e.preventDefault();

        if (!validateItemForm(foundForm)) {
            return;
        }

        const formData = new FormData(foundForm);
        formData.set("item_type", "found");

        try {
            const response = await fetch("/api/items", {
                method: "POST",
                credentials: "include",
                body: formData
            });

            const data = await getResponseData(response);

            if (response.ok) {
                alert("Found Item Submitted Successfully!");
                foundForm.reset();
            } else {
                alert(data.message || "Unable to submit Found Item.");
            }

        } catch (error) {
            alert(error.message || "Server connection failed.");
            console.error(error);
        }
    });
}


// LOGOUT FUNCTION

const logoutBtn = document.getElementById("logoutBtn");

if (logoutBtn) {
    logoutBtn.addEventListener("click", async function(e) {
        e.preventDefault();

        try {
            const response = await fetch("/api/logout", {
                method: "POST",
                credentials: "include"
            });

            const data = await getResponseData(response);

            if (response.ok) {
                alert("Logged out successfully!");
                window.location.href = "/login";
            } else {
                alert(data.message || "Logout failed. Please try again.");
            }

        } catch (error) {
            alert(error.message || "Server connection failed.");
            console.error(error);
        }
    });
}
