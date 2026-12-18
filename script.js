// --------------------------------------------------
// FILE UPLOAD DISPLAY
// --------------------------------------------------

const answerSheet = document.getElementById("answerSheet");
const fileName = document.getElementById("fileName");

if (answerSheet) {

    answerSheet.addEventListener("change", function () {

        if (this.files.length > 0) {

            fileName.textContent =
                "Selected: " + this.files[0].name;

        } else {

            fileName.textContent = "";

        }

    });

}


// --------------------------------------------------
// TEACHER REVIEW
// --------------------------------------------------

async function saveTeacherReview(evaluationId) {

    const finalMarks =
        document.getElementById("finalMarks").value;

    const finalFeedback =
        document.getElementById("finalFeedback").value;

    const message =
        document.getElementById("reviewMessage");


    try {

        const response = await fetch(
            "/api/review/" + evaluationId,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    final_marks: finalMarks,
                    final_feedback: finalFeedback
                })
            }
        );


        const data = await response.json();


        if (data.success) {

            message.innerHTML =
                '<div class="success-message">' +
                '✓ Final evaluation saved successfully.' +
                '</div>';

            setTimeout(function () {
                window.location.reload();
            }, 1200);

        } else {

            message.innerHTML =
                '<div class="error-message">' +
                data.message +
                '</div>';

        }

    } catch (error) {

        message.innerHTML =
            '<div class="error-message">' +
            'Something went wrong. Please try again.' +
            '</div>';

        console.error(error);

    }

}


// --------------------------------------------------
// SIMPLE ANIMATION
// --------------------------------------------------

document.addEventListener(
    "DOMContentLoaded",
    function () {

        const cards =
            document.querySelectorAll(
                ".feature-card, .stat-card"
            );

        cards.forEach(function (card, index) {

            card.style.opacity = "0";
            card.style.transform = "translateY(15px)";

            setTimeout(function () {

                card.style.transition =
                    "all 0.5s ease";

                card.style.opacity = "1";
                card.style.transform =
                    "translateY(0)";

            }, index * 80);

        });

    }
);