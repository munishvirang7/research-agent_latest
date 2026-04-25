import docx
import os
import pdfplumber

def extract_word_content(file_path: str) -> dict:
    """
    Extract all content from a Word (.docx) or PDF file.
    Handles paragraphs, tables, headings, bullet points.
    """
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".pdf":
        return _extract_pdf_content(file_path)
    return _extract_docx_content(file_path)


def _extract_docx_content(file_path: str) -> dict:
    try:
        doc = docx.Document(file_path)
        content = {
            "headings": [],
            "paragraphs": [],
            "tables": [],
            "bullet_points": [],
            "full_text": ""
        }
        full_lines = []

        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue
            full_lines.append(text)
            if para.style.name.startswith("Heading"):
                content["headings"].append({"level": para.style.name, "text": text})
            elif para.style.name in ["List Bullet", "List Paragraph", "List Number"]:
                content["bullet_points"].append(text)
            else:
                content["paragraphs"].append(text)

        for i, table in enumerate(doc.tables):
            table_data = []
            for row in table.rows:
                row_data = [cell.text.strip() for cell in row.cells]
                table_data.append(row_data)
            content["tables"].append({"table_index": i + 1, "data": table_data})

        content["full_text"] = "\n".join(full_lines)

        return {
            "status": "SUCCESS",
            "content": content,
            "stats": {
                "headings":     len(content["headings"]),
                "paragraphs":   len(content["paragraphs"]),
                "bullet_points":len(content["bullet_points"]),
                "tables":       len(content["tables"]),
                "total_words":  len(content["full_text"].split())
            }
        }
    except Exception as e:
        return {"status": "ERROR", "error": str(e)}


def _extract_pdf_content(file_path: str) -> dict:
    try:
        content = {
            "headings": [],
            "paragraphs": [],
            "tables": [],
            "bullet_points": [],
            "full_text": ""
        }
        full_lines = []

        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                # Extract text
                text = page.extract_text()
                if text:
                    for line in text.split("\n"):
                        line = line.strip()
                        if not line:
                            continue
                        full_lines.append(line)
                        # Heuristic: short lines in all caps or ending with no period = heading
                        if len(line) < 80 and (line.isupper() or not line.endswith(".")):
                            content["headings"].append({"level": "Heading 1", "text": line})
                        elif line.startswith(("•", "-", "*", "–")):
                            content["bullet_points"].append(line.lstrip("•-*– "))
                        else:
                            content["paragraphs"].append(line)

                # Extract tables
                tables = page.extract_tables()
                for i, table in enumerate(tables):
                    if table:
                        content["tables"].append({
                            "table_index": i + 1,
                            "data": [[cell or "" for cell in row] for row in table]
                        })

        content["full_text"] = "\n".join(full_lines)

        return {
            "status": "SUCCESS",
            "content": content,
            "stats": {
                "headings":     len(content["headings"]),
                "paragraphs":   len(content["paragraphs"]),
                "bullet_points":len(content["bullet_points"]),
                "tables":       len(content["tables"]),
                "total_words":  len(content["full_text"].split())
            }
        }
    except Exception as e:
        return {"status": "ERROR", "error": str(e)}


def format_word_content_for_agent(extracted: dict) -> str:
    """Format extracted content for injection into writing agent."""
    if extracted["status"] != "SUCCESS":
        return f"Error reading document: {extracted.get('error')}"

    content = extracted["content"]
    stats   = extracted["stats"]

    output = "The following content has been provided by the research team.\n\n"

    if content["headings"]:
        output += "Document structure:\n"
        for h in content["headings"]:
            output += f"  - {h['text']}\n"
        output += "\n"

    output += "Full content:\n"
    output += content["full_text"]
    output += "\n\n"

    if content["tables"]:
        output += "Tables from document:\n"
        for table in content["tables"]:
            output += f"\nTable {table['table_index']}:\n"
            for row in table["data"]:
                output += "  | " + " | ".join(row) + " |\n"
        output += "\n"

    output += f"({stats['total_words']} words, {stats['paragraphs']} paragraphs, {stats['tables']} tables)\n"

    return output


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        result = extract_word_content(sys.argv[1])
        print(format_word_content_for_agent(result))
    else:
        print("Usage: python tools/word_parser.py yourfile.docx/pdf")