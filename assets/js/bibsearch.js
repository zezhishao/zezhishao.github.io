import { highlightSearchTerm } from "./highlight-search-term.js";

const input = document.getElementById("bibsearch");
const empty = document.querySelector(".paper-search [role=status]");
const selector = "#papers .paper-list";
const lists = document.querySelectorAll(selector);
const papers = [...document.querySelectorAll(selector + " > li")];
const normalize = (text) => text.toLowerCase().replace(/\s+/g, " ").trim();
const searchable = papers.map((paper) => normalize([paper.textContent, paper.dataset.keywords].join(" ")));

function filterPapers() {
  const search = normalize(input.value);
  highlightSearchTerm({ search, selector: selector + " > li" });

  papers.forEach((paper, index) => {
    paper.hidden = !searchable[index].includes(search);
  });
  lists.forEach((list) => {
    const count = list.querySelectorAll(":scope > li:not([hidden])").length;
    list.hidden = count === 0;
    const heading = list.previousElementSibling;
    heading.hidden = list.hidden;
    heading.querySelector("span").textContent = count;
  });
  empty.hidden = papers.some((paper) => !paper.hidden);
}

input.addEventListener("input", filterPapers);
filterPapers();
