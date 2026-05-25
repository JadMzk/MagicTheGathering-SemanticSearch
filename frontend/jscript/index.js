async function handleSearch() {
  const query = document.getElementById("search-input").value.trim();

  if (!query) {
    alert("Please enter a search term!");
    return;
  }

  try {
    const response = await fetch(
      `${API_URL}/search?query=${encodeURIComponent(query)}&number_of_cards=${20}`
    );

    if (!response.ok) throw new Error(`API Error: ${response.status}`);

    const data = await response.json();
    
    // Store results (adapt based on your API response structure)
    localStorage.setItem("searchResults", JSON.stringify(data.sortie || data.results || data));
    localStorage.setItem("lastQuery", query);
    
    // Redirect to search results page
    window.location.href = "pages/search_results.html";

  } catch (err) {
    console.error(err);
    alert("Unable to contact the API.");
  }
}