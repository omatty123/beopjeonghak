(() => {
  const quotes = window.BJ_QUOTES;
  if (!Array.isArray(quotes) || !quotes.length) return;

  const byId = (id) => document.getElementById(id);
  const url = new URL(window.location.href);
  const now = new Date();
  const dayLength = 86400000;
  const today = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
  const params = url.searchParams;
  const passageId = params.get("p");
  const requestedDay = params.get("day");
  let day = today;
  let notice = "";

  function isoDay(timestamp) {
    return new Date(timestamp).toISOString().slice(0, 10);
  }

  function pageUrl(param, value) {
    const link = new URL(url);
    link.search = "";
    link.hash = "";
    if (param) link.searchParams.set(param, value);
    return link;
  }

  if (requestedDay && !passageId) {
    const timestamp = Date.parse(requestedDay + "T00:00:00Z");
    if (/^\d{4}-\d{2}-\d{2}$/.test(requestedDay) && Number.isFinite(timestamp)
        && isoDay(timestamp) === requestedDay && timestamp <= today) {
      day = timestamp;
    } else {
      notice = "That date is unavailable. Showing today’s passage.";
    }
  }

  const savedIndex = passageId ? quotes.findIndex((row) => row[5] === passageId) : -1;
  if (passageId && savedIndex < 0) notice = "That passage could not be found. Showing today’s passage.";
  const wrap = (n) => ((n % quotes.length) + quotes.length) % quotes.length;
  const index = savedIndex >= 0 ? savedIndex : wrap(day / dayLength);
  const [english, source, title, trace, korean, id] = quotes[index];
  const permalink = pageUrl("p", id);
  const previous = byId("previous-day");
  const next = byId("next-day");
  const todayLink = byId("today-link");
  const status = byId("copy-status");

  byId("phrase-ko").textContent = korean;
  // Long passages get a smaller size and longer lines so they stay inside the photo.
  byId("phrase-ko").closest(".daily-reading").classList.toggle("is-long", korean.length > 80);
  byId("phrase-text").textContent = english;
  // One attribution line. Korean books take 『book』 「essay」; English sources keep italics and quotes.
  const korean_source = /[가-힣]/.test(source);
  const plainTitle = title.replace(/^[“"]+|[”"]+$/g, "");
  const book = document.createElement("cite");
  const essay = document.createElement("a");
  // Korean-book passages open their entry on passages.html (the paragraph, book and essay number);
  // the foundation reader has no address for a single essay.
  essay.href = trace.endsWith(".html") ? trace + "#original" : "passages.html#" + id;
  if (korean_source) {
    book.lang = "ko";
    book.textContent = "『" + source + "』";
    essay.lang = "ko";
    essay.textContent = "「" + plainTitle + "」";
  } else {
    book.textContent = source;
    essay.textContent = title;
    if (/[가-힣]/.test(title)) essay.lang = "ko";
  }
  const author = document.createElement("span");
  author.lang = "ko";
  author.textContent = "법정";
  // The book title opens our book page (edition and contents); the essay title opens the source.
  const foundationBook = /^https?:\/\/ebook\.cafe24app\.com\/book\/(\d+)\/?$/.exec(trace);
  let bookNode = book;
  if (foundationBook) {
    const number = foundationBook[1];
    bookNode = document.createElement("a");
    bookNode.href = (number === "63" ? "standing-people.html" : "book-" + number + ".html") + "#contents";
    bookNode.appendChild(book);
  }
  byId("phrase-cite").replaceChildren("— ", author, ", ", bookNode, korean_source ? " " : ", ", essay);
  byId("permalink").href = permalink.href;
  todayLink.href = pageUrl().href;

  if (savedIndex >= 0) {
    byId("today-line").textContent = "From the passage archive";
    previous.textContent = "← Previous";
    previous.href = pageUrl("p", quotes[wrap(index - 1)][5]).href;
    next.textContent = "Next →";
    next.href = pageUrl("p", quotes[wrap(index + 1)][5]).href;
    next.hidden = false;
    todayLink.hidden = false;
  } else {
    byId("today-line").textContent = new Date(day).toLocaleDateString("en-US", {
      timeZone: "UTC", weekday: "long", year: "numeric", month: "long", day: "numeric"
    });
    previous.href = pageUrl("day", isoDay(day - dayLength)).href;
    if (day < today) {
      previous.textContent = "← Previous day";
      todayLink.hidden = false;
      if (day + dayLength < today) {
        next.href = pageUrl("day", isoDay(day + dayLength)).href;
        next.hidden = false;
      }
    }
  }

  status.textContent = notice;
  byId("daily-nav").hidden = false;
  byId("share-tools").hidden = false;
  byId("copy-btn").addEventListener("click", async () => {
    // A local preview's file path can contain a reader's name. Share the public address.
    const shareUrl = permalink.protocol === "file:"
      ? new URL("daily.html" + permalink.search, "https://beopjeonghak.vercel.app/").href
      : permalink.href;
    const text = korean + "\n\n" + english +
      "\n\n" + byId("phrase-cite").textContent + "\n" + shareUrl;
    const manual = byId("manual-copy");
    try {
      await navigator.clipboard.writeText(text);
      manual.hidden = true;
      status.textContent = "Passage and link copied.";
    } catch {
      const field = byId("copy-field");
      manual.hidden = false;
      field.value = text;
      field.focus();
      field.select();
      status.textContent = "The passage and link are selected for copying.";
    }
  });
})();
