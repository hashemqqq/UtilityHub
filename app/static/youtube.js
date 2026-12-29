
document.addEventListener("DOMContentLoaded", () => {

    const form = document.getElementById("youtube-form");

    if (!form) return;

    const button = document.getElementById("youtube-button");
    const loading = document.getElementById("youtube-loading");
    const errorSection = document.getElementById("youtube-error");
    const errorText = document.getElementById("youtube-error-text");
    const successSection = document.getElementById("youtube-success");
    const successText = document.getElementById("youtube-success-text");

    function showError(message) {
        errorText.textContent = message;
        errorSection.hidden = false;
        successSection.hidden = true;
    }

    function formatBytes(bytes) {
        if (bytes < 1024) return `${bytes} B`;
        if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
        return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
    }

    form.addEventListener("submit", async (event) => {

        event.preventDefault();

        errorSection.hidden = true;
        successSection.hidden = true;
        loading.hidden = false;

        button.disabled = true;
        button.textContent = "Processing...";

        try {

            const formData = new FormData(form);

            const response = await fetch("/youtube/download", {
                method: "POST",
                body: formData
            });

            if (!response.ok) {

                let message = "Download failed. Please try again.";

                try {
                    const result = await response.json();

                    if (result.detail) {
                        message = result.detail;
                    }
                } catch (_) {}

                throw new Error(message);
            }

            const blob = await response.blob();

            if (!blob.size) {
                throw new Error("The downloaded file is empty.");
            }

            const disposition = response.headers.get("Content-Disposition");
            let filename = "youtube_download";

            if (disposition) {
                const match = disposition.match(/filename="?([^";]+)"?/i);

                if (match) {
                    filename = match[1];
                }
            }

            const downloadUrl = URL.createObjectURL(blob);
            const link = document.createElement("a");

            link.href = downloadUrl;
            link.download = filename;

            document.body.appendChild(link);
            link.click();
            link.remove();

            setTimeout(() => URL.revokeObjectURL(downloadUrl), 1000);

            successText.textContent =
                `Download completed: ${filename} (${formatBytes(blob.size)}).`;

            successSection.hidden = false;

        } catch (error) {

            showError(error.message || "Something went wrong. Please try again.");

        } finally {

            loading.hidden = true;
            button.disabled = false;
            button.textContent = "Download";

        }

    });

});
