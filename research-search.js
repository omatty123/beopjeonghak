(() => {
  const search = document.getElementById("research-search");
  const filters = [...document.querySelectorAll(".filter-controls [data-filter]")];
  const results = document.getElementById("archive-matches");
  const resultList = results.querySelector("ul");
  const empty = document.getElementById("empty-state");
  const count = document.getElementById("result-count");
  const sections = [...document.querySelectorAll(".research-section")];
  const contentsLinks = [...document.querySelectorAll(".section-index a[href^='#']")];
  const issueTable = document.getElementById("archive-records");
  const collection = issueTable.closest(".ledger-item");
  let category = "all";

  function searchable(text) {
    return text.normalize("NFKD").toLowerCase().replace(/\p{M}/gu, "")
      .normalize("NFC").replace(/[^\p{L}\p{N}]/gu, "");
  }

  const bibliography = [...document.querySelectorAll(".ledger-item")].map(item => {
    const copy = item.cloneNode(true);
    copy.querySelector("#archive-records")?.remove();
    return { item, words: searchable(copy.textContent), tags: item.dataset.tags.split(/\s+/) };
  });

  const records = [...issueTable.tBodies[0].rows].map(row => {
    const title = row.querySelector(".archive-title");
    const english = row.querySelector(".archive-en");
    const scan = row.querySelector(".archive-scan");
    const issue = row.cells[2].querySelector("a:last-child");
    const words = searchable(`Beopjeong 법정 法頂 Ssi’al-ui Sori 씨알의 소리 ${row.textContent} ${row.dataset.aliases || ""}`);
    return { title, english, scan, issue, date: row.cells[0].textContent, words };
  });

  function update() {
    const terms = (search.value.trim().match(/[\p{L}\p{M}\p{N}]+/gu) || []).map(searchable);
    const searching = search.value.trim() !== "";
    const matches = text => !searching || (terms.length > 0 && terms.every(term => text.includes(term)));
    const inArchive = category === "all" || collection.dataset.tags.split(/\s+/).includes(category);
    const found = searching && inArchive ? records.filter(record => matches(record.words)) : [];

    resultList.replaceChildren();
    for (const record of found) {
      const line = document.createElement("li");
      const meta = document.createElement("span");
      meta.className = "match-meta";
      meta.textContent = record.date;
      line.append(record.title.cloneNode(true), " · ", meta, document.createElement("br"));
      if (record.english.matches("a")) line.append("Working English translation · ");
      line.append(record.english.cloneNode(true));
      if (record.scan) line.append(" · ", record.scan.cloneNode(true));
      if (record.issue.href !== record.title.href) {
        const source = record.issue.cloneNode(false);
        source.textContent = "Foundation issue record";
        line.append(" · ", source);
      }
      resultList.append(line);
    }
    results.hidden = found.length === 0;
    issueTable.hidden = found.length > 0;

    let visible = 0;
    for (const {item, words, tags} of bibliography) {
      item.hidden = !(category === "all" || tags.includes(category)) || !matches(words);
      if (!item.hidden) visible++;
    }
    for (const section of sections) {
      section.hidden = !section.querySelector(".ledger-item:not([hidden])");
    }
    for (const link of contentsLinks) {
      link.closest("li").hidden = document.getElementById(link.hash.slice(1)).hidden;
    }
    empty.hidden = visible + found.length > 0;
    count.textContent = searching
      ? `${visible + found.length} ${visible + found.length === 1 ? "result" : "results"}`
      : `${visible} of ${bibliography.length} bibliography entries`;
  }

  function selectCategory(value) {
    category = value;
    for (const button of filters) {
      const selected = button.dataset.filter === value;
      button.classList.toggle("is-active", selected);
      button.setAttribute("aria-pressed", String(selected));
    }
    update();
  }

  for (const button of filters) {
    button.addEventListener("click", () => selectCategory(button.dataset.filter));
  }
  document.getElementById("reset-research").addEventListener("click", () => {
    search.value = "";
    selectCategory("all");
    search.focus();
  });
  search.addEventListener("input", update);
  update();
  search.closest(".filter-bar").hidden = false;
})();
