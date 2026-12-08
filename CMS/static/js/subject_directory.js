function initialisePagination() {
    const PAGE_SIZE = 25;

    const listingsContainer = document.getElementById("course-listings");
    const smartSearchContainer = document.getElementById("smart-search-container");
    const smartSearchInput = document.getElementById("smart-search");
    const searchByRadios = document.getElementById("search-by-radio-buttons");
    const pageButtonsContainer = document.getElementById("page-buttons-container");
    const prevBtn = document.getElementById("prev");
    const nextBtn = document.getElementById("next");
    const currentPageText = document.getElementById("current-page");
    const coursesCountText = document.getElementById("course-results-count");

    const courseListings = Array.from(listingsContainer.querySelectorAll(".course-listing"));
    const texts = {
        course: courseListings.map(c => c.dataset.course),
        institution: courseListings.map(c => c.dataset.institution),
        both: courseListings.map(c => `${c.dataset.course} ${c.dataset.institution}`),
    };

    let mode = "both";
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
        coursesCountText.textContent = searchResults.length
        prevBtn.disabled = currentPage === 1;
        nextBtn.disabled = currentPage === totalPages;
    }

    function applyFilters() {
        const query = smartSearchInput.value.trim().toLowerCase();
        const haystack = texts[mode];
        searchResults = query ? courseListings.filter((_, i) => haystack[i].includes(query)) : courseListings;
        currentPage = 1;
        render();
    }

    smartSearchInput.addEventListener("input", applyFilters);
    searchByRadios.addEventListener("change", e => {
        if (e.target.name === "search-by") {
            mode = e.target.value;
            applyFilters();
        }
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
    smartSearchContainer.classList.remove("hidden")
    smartSearchContainer.classList.add("d-flex")
    pageButtonsContainer.classList.remove("hidden")
    pageButtonsContainer.classList.add("d-flex")

    render();
}

window.addEventListener("load", function () {
    initialisePagination()
});