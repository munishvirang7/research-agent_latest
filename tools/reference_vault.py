import time
from tools.crossref_tool import validate_reference_crossref
from tools.duckduckgo_tool import search_papers_ddg

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import time
from tools.crossref_tool import validate_reference_crossref
from tools.duckduckgo_tool import search_papers_ddg

class ReferenceVault:
    """
    Only validated references enter this vault.
    Writer agent receives ONLY this vault — cannot hallucinate.
    """

    def __init__(self):
        self.validated = []
        self.rejected  = []

    # Generic web-page titles that DuckDuckGo returns instead of real papers
    _JUNK_TITLES = {
        "pubmed", "advanced search", "search results", "search", "home",
        "index", "google scholar", "researchgate", "semantic scholar",
        "crossref", "doi", "abstract", "full text", "article", "login",
        "sign in", "error", "page not found", "journal", "springer",
        "elsevier", "wiley", "nature", "science", "plos one",
    }

    @classmethod
    def _is_junk(cls, title: str) -> bool:
        """Return True if a title is a generic web-page name, not a real paper."""
        t = title.strip().lower()
        if not t or len(t.split()) < 4:
            return True
        return t in cls._JUNK_TITLES or any(t == j for j in cls._JUNK_TITLES)

    @staticmethod
    def _has_real_authors(authors: list) -> bool:
        return bool(authors) and authors != ["N/A"] and authors != [""]

    def search_and_validate(self, query: str, limit: int = 8) -> None:
        print(f"\n🔍 Searching: {query}")
        papers = search_papers_ddg(query, limit=limit)

        if not papers:
            print(f"   ⚠️ No results for: {query}")
            return

        for paper in papers:
            if not paper or paper.get("title") in ["N/A", None, ""]:
                continue

            title = paper["title"].replace(" - PubMed", "").strip()

            # Skip obviously bad DuckDuckGo results before hitting CrossRef
            if self._is_junk(title):
                print(f"   🗑️ Skipped junk title: {title[:60]}")
                continue

            print(f"   🔎 Validating: {title[:70]}...")
            time.sleep(1)

            result = validate_reference_crossref(title)

            if result["status"] == "VALIDATED":
                returned_title = result.get("title", "")
                authors = result.get("authors", [])

                # Reject if CrossRef returned a junk title or no real authors
                if self._is_junk(returned_title) or not self._has_real_authors(authors):
                    self.rejected.append(title)
                    print(f"   ❌ REJECTED — poor CrossRef match (title or authors missing)")
                    continue

                # Avoid duplicates
                existing_dois = [r["doi"] for r in self.validated]
                if result["doi"] not in existing_dois:
                    self.validated.append({
                        "title":     returned_title,
                        "authors":   authors,
                        "year":      result["year"],
                        "doi":       result["doi"],
                        "url":       f"https://doi.org/{result['doi']}",
                        "citations": result["citations"]
                    })
                    print(f"   ✅ VALIDATED — {result['doi']}")
                else:
                    print(f"   ⏭️ Duplicate — skipped")
            else:
                self.rejected.append(title)
                print(f"   ❌ REJECTED — {result['status']}")

    def build_pool(self, topic: str) -> None:
        """Search multiple angles to build a rich verified pool."""
        queries = [
            topic,
            f"{topic} systematic review",
            f"{topic} machine learning",
            f"{topic} clinical applications",
            f"{topic} digital health"
        ]
        for query in queries:
            self.search_and_validate(query, limit=5)
            time.sleep(2)
            if len(self.validated) >= 15:
                break  # enough references

    def format_for_agent(self) -> str:
        """
        Format verified references for the writer agent.
        This is the ONLY reference list the writer will see.
        """
        if not self.validated:
            return "No validated references available."

        output  = "╔══════════════════════════════════════════════════════╗\n"
        output += "║         VERIFIED REFERENCE POOL                     ║\n"
        output += "║  ONLY cite references from this list.               ║\n"
        output += "║  Every reference below is CrossRef validated.       ║\n"
        output += "║  DO NOT invent, modify or add any other reference.  ║\n"
        output += "╚══════════════════════════════════════════════════════╝\n\n"

        for i, ref in enumerate(self.validated, 1):
            authors = ref["authors"][:3]
            author_str = ", ".join(authors)
            if len(ref["authors"]) > 3:
                author_str += " et al."

            output += f"[{i}] {ref['title']}\n"
            output += f"    Authors : {author_str}\n"
            output += f"    Year    : {ref['year']}\n"
            output += f"    DOI     : {ref['doi']}\n"
            output += f"    URL     : {ref['url']}\n"
            output += f"    Cited by: {ref['citations']} papers\n\n"

        output += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        output += f"✅ Total VERIFIED references available: {len(self.validated)}\n"
        output += f"❌ Total REJECTED (unverifiable):       {len(self.rejected)}\n"
        output += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"

        return output

    def format_apa(self) -> str:
        """Format validated references in APA style."""
        if not self.validated:
            return ""

        lines = ["REFERENCES\n" + "="*50 + "\n"]
        for ref in self.validated:
            authors = ref["authors"]
            if not authors or authors == ["N/A"]:
                author_str = "Unknown Author"
            elif len(authors) == 1:
                author_str = authors[0]
            elif len(authors) <= 6:
                author_str = ", ".join(authors[:-1]) + f", & {authors[-1]}"
            else:
                author_str = ", ".join(authors[:6]) + " et al."

            year    = ref.get("year", "n.d.")
            title   = ref.get("title", "Untitled")
            doi     = ref.get("doi", "")
            url     = f"https://doi.org/{doi}" if doi else ref.get("url", "")

            doi_url = f"https://doi.org/{doi}"
            lines.append(f"{author_str} ({year}). {title}. [{doi_url}]({doi_url})\n")

        return "\n".join(lines)

    def get_summary(self) -> dict:
        total = len(self.validated) + len(self.rejected)
        rate  = f"{len(self.validated)}/{total}" if total > 0 else "0/0"
        return {
            "validated": len(self.validated),
            "rejected":  len(self.rejected),
            "rate":      rate
        }


if __name__ == "__main__":
    vault = ReferenceVault()
    vault.build_pool("adaptive clinical guidelines AI")
    print(vault.format_for_agent())
    print("\nAPA Format:")
    print(vault.format_apa())
    summary = vault.get_summary()
    print(f"\n📊 Validation rate: {summary['rate']}")