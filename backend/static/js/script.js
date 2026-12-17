// ==========================================
// Animated Counter
// ==========================================
console.log("Script Started");

const counters = document.querySelectorAll(".counter");

counters.forEach(counter => {

    const updateCounter = () => {

        const target = Number(counter.dataset.target);

        const current = Number(counter.innerText);

        const increment = Math.ceil(target / 100);

        if (current < target) {

            counter.innerText = current + increment;

            setTimeout(updateCounter, 20);

        }

        else {

            counter.innerText = target + "+";

        }

    }

    updateCounter();

});

// ==========================================
// Percentage Counter
// ==========================================

const percent = document.querySelector(".counter-percent");

if (percent) {

    const target = Number(percent.dataset.target);

    let value = 0;

    const interval = setInterval(() => {

        value += 0.5;

        percent.innerHTML = value.toFixed(1) + "%";

        if (value >= target) {

            percent.innerHTML = target + "%";

            clearInterval(interval);

        }

    }, 20);

}


// ==========================================
// Back To Top
// ==========================================

const topBtn = document.getElementById("topBtn");

window.addEventListener("scroll", () => {

    if (window.scrollY > 300) {


        topBtn.style.display = "block";

    }

    else {

        topBtn.style.display = "none";

    }

});

topBtn.onclick = () => {

    window.scrollTo({

        top: 0,

        behavior: "smooth"

    });

}

// ==========================================
// Sticky Navbar
// ==========================================

const navbar = document.querySelector(".navbar");

window.addEventListener("scroll", () => {

    if (window.scrollY > 70) {

        navbar.classList.add("sticky");

    } else {

        navbar.classList.remove("sticky");

    }

});


// ==========================================
// Reveal Animation
// ==========================================

const reveals = document.querySelectorAll(".reveal");

function revealSections() {

    reveals.forEach(section => {

        const windowHeight = window.innerHeight;

        const top = section.getBoundingClientRect().top;

        if (top < windowHeight - 100) {

            section.classList.add("active");

        }

    });

}

window.addEventListener("scroll", revealSections);

revealSections();
// ==========================================
// Multi Step Form
// ==========================================

console.log("Multi Step Running");

const step1 = document.getElementById("step1");
const step2 = document.getElementById("step2");
const step3 = document.getElementById("step3");
const step4 = document.getElementById("step4");

const next1 = document.getElementById("next1");
const next2 = document.getElementById("next2");
const next3 = document.getElementById("next3");

const back1 = document.getElementById("back1");
const back2 = document.getElementById("back2");
const back3 = document.getElementById("back3");

const progress = document.querySelector(".progress-fill");
const stepText = document.querySelector(".step-text");


// ==========================================
// Validation Function
// ==========================================

function validateStep(step) {

    const inputs = step.querySelectorAll(
        "input, select"
    );

    for (const input of inputs) {

        if (!input.value.trim()) {

            input.focus();

            alert("Please complete all fields before continuing.");

            return false;
        }
    }

    return true;
}


// ==========================================
// STEP 1 → STEP 2
// ==========================================

if (next1) {

    next1.addEventListener("click", () => {

        console.log("Next Button Clicked");

        if (!validateStep(step1)) {
            return;
        }

        step1.classList.remove("active-step");
        step2.classList.add("active-step");

        progress.style.width = "50%";
        stepText.innerHTML = "Step 2 of 4";

    });

}


// ==========================================
// STEP 2 → STEP 1
// ==========================================

if (back1) {

    back1.addEventListener("click", () => {

        step2.classList.remove("active-step");
        step1.classList.add("active-step");

        progress.style.width = "25%";
        stepText.innerHTML = "Step 1 of 4";

    });

}


// ==========================================
// STEP 2 → STEP 3
// ==========================================

if (next2) {

    next2.addEventListener("click", () => {

        if (!validateStep(step2)) {
            return;
        }

        step2.classList.remove("active-step");
        step3.classList.add("active-step");

        progress.style.width = "75%";
        stepText.innerHTML = "Step 3 of 4";

    });

}


// ==========================================
// STEP 3 → STEP 2
// ==========================================

if (back2) {

    back2.addEventListener("click", () => {

        step3.classList.remove("active-step");
        step2.classList.add("active-step");

        progress.style.width = "50%";
        stepText.innerHTML = "Step 2 of 4";

    });

}


// ==========================================
// STEP 3 → STEP 4
// ==========================================

if (next3) {

    next3.addEventListener("click", () => {

        if (!validateStep(step3)) {
            return;
        }

        step3.classList.remove("active-step");
        step4.classList.add("active-step");

        progress.style.width = "100%";
        stepText.innerHTML = "Step 4 of 4";

    });

}


// ==========================================
// STEP 4 → STEP 3
// ==========================================

if (back3) {

    back3.addEventListener("click", () => {

        step4.classList.remove("active-step");
        step3.classList.add("active-step");

        progress.style.width = "75%";
        stepText.innerHTML = "Step 3 of 4";

    });

}

// ==========================================
// Dashboard Risk Chart
// ==========================================

const chartFills = document.querySelectorAll(".chart-fill");

if (chartFills.length > 0) {

    const values = Array.from(chartFills).map(
        bar => Number(bar.dataset.value)
    );

    const maxValue = Math.max(...values, 1);

    chartFills.forEach(bar => {

        const value = Number(bar.dataset.value);

        const percentage = (value / maxValue) * 100;

        setTimeout(() => {

            bar.style.width = percentage + "%";

        }, 200);

    });

}

// ==========================================
// Django Message Auto Hide
// ==========================================

const djangoMessages = document.querySelectorAll(".django-message");

if (djangoMessages.length > 0) {

    setTimeout(() => {

        djangoMessages.forEach(message => {

            message.style.opacity = "0";
            message.style.transform = "translateY(-10px)";

            setTimeout(() => {

                message.remove();

            }, 400);

        });

    }, 4000);

}