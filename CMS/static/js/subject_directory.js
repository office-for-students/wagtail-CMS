function initialisePagination() {
    const PAGE_SIZE = 25;

    const listingsContainer = document.getElementById("course-listings");
    const smartSearchInput = document.getElementById("smart-search");
    const pageButtonsContainer = document.getElementById("page-buttons-container");
    const prevBtn = document.getElementById("prev");
    const nextBtn = document.getElementById("next");
    const currentPageText = document.getElementById("current-page");

    const courseListings = Array.from(listingsContainer.querySelectorAll(".course-listing"));
    // Pre-compute lowercase text so searching is fast
    const texts = courseListings.map(c => c.textContent.toLowerCase());

    let searchResults = courseListings;  // cards matching the current search
    let currentPage = 1;

    function render() {
        const totalPages = Math.max(1, Math.ceil(searchResults.length / PAGE_SIZE));
        currentPage = Math.min(Math.max(currentPage, 1), totalPages);

        const startOfSlice = (currentPage - 1) * PAGE_SIZE;
        const visible = new Set(searchResults.slice(startOfSlice, startOfSlice + PAGE_SIZE));

        courseListings.forEach(card => {
            card.style.display = visible.has(card) ? "" : "none";
        });

        currentPageText.textContent = searchResults.length
            ? `Page ${currentPage} of ${totalPages} (${searchResults.length} results)`
            : "No results";
        prevBtn.disabled = currentPage === 1;
        nextBtn.disabled = currentPage === totalPages;
    }

    smartSearchInput.addEventListener("input", e => {
        const query = e.target.value.trim().toLowerCase();
        searchResults = query ? courseListings.filter((_, i) => texts[i].includes(query)) : courseListings;
        currentPage = 1;
        render();
    });

    prevBtn.addEventListener("click", () => {
        currentPage--;
        render();
    });
    nextBtn.addEventListener("click", () => {
        currentPage++;
        render();
    });

    // Reveal controls only when JS is running
    smartSearchInput.hidden = false;
    pageButtonsContainer.hidden = false;

    render();
}

window.addEventListener("load", function () {
    initialisePagination()
});