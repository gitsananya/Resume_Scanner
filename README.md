# Resume Link Scanner

A developer-friendly tool for extracting, validating and identifying broken hyperlinks in PDF resumes.

## Problem Statement

Resumes frequently contain hyperlinks to GitHub repositories, LinkedIn profiles, portfolios, coding profiles and personal projects.

However, candidates often submit resumes without verifying whether these hyperlinks are still functional. A link may become outdated after a username change, repository migration, domain expiration or accidental editing.

Additionally, the visible text in a PDF does not necessarily match the actual embedded hyperlink destination.

Resume Link Scanner aims to automate this verification process, helping candidates identify hyperlink issues before submitting their resumes to recruiters.

## Motivation

The project originated from a personal experience of submitting resumes containing outdated hyperlinks.

During the initial development of the PDF extraction module, I discovered that some of my resume's GitHub project links displayed my updated username while their embedded destinations still pointed to my previous username.

This highlighted the need to inspect actual hyperlink annotations rather than relying solely on visible text.

## Project Status

**Currently under active development — Milestone 1: PDF Hyperlink Extraction**

The PDF extraction module has been implemented and verified through six automated tests.

URL validation, HTTP health checking, API endpoints and the user interface are planned for subsequent milestones.

## Current Features

- Extract embedded URI hyperlinks from PDF documents.
- Support single-page and multi-page PDFs.
- Identify the page number of each hyperlink.
- Extract visible anchor text on a best-effort basis.
- Normalize whitespace in extracted text.
- Preserve duplicate hyperlink occurrences.
- Handle missing, empty and invalid PDF files.
- Reject password-protected PDFs that require authentication.
- Reject supported non-PDF document formats.
- Ignore links without URI destinations.
- Provide meaningful error messages.
- Verify core functionality using automated tests.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Core application development |
| PyMuPDF | PDF parsing and hyperlink extraction |
| Pytest | Automated testing |
| Git | Version control |

### Planned Technologies

| Technology | Purpose |
|---|---|
| FastAPI | REST API |
| React | User interface |
| HTTPX | HTTP link validation and concurrent requests |
| GitHub Actions | Continuous integration |

## Project Structure

```text
Resume_Scanner/
├── backend/
│   ├── scanner/
│   │   ├── __init__.py
│   │   └── extractor.py
│   ├── tests/
│   │   └── extractor_test.py
│   └── requirements.txt
├── .gitignore
└── README.md
```

## System Architecture

### Current Extraction Pipeline

```mermaid
flowchart TD
    A[PDF File] --> B[Open Document]
    B --> C{Valid PDF?}
    C -->|No| D[Raise Meaningful Error]
    C -->|Yes| E{Password Required?}
    E -->|Yes| D
    E -->|No| F[Iterate Through Pages]
    F --> G[Extract Link Annotations]
    G --> H[Filter Links Without URIs]
    H --> I[Extract Anchor Text]
    I --> J[Normalize Whitespace]
    J --> K[Return Structured Results]
```

### Planned Application Architecture

```mermaid
flowchart TD
    A[React Client] --> B[FastAPI Backend]
    B --> C[PDF Extraction Module]
    C --> D[URL Normalization]
    D --> E[URL Validation]
    E --> F[Deduplication]
    F --> G[Concurrent HTTP Health Checker]
    G --> H[Results Aggregation]
    H --> B
    B --> A
```

The extraction module is intentionally independent of the API and frontend, allowing it to be tested, maintained and reused separately.

## How PDF Hyperlink Extraction Works

PDF documents can contain visible page content and separate hyperlink annotations.

A hyperlink annotation typically contains:

- The destination URI.
- The rectangular region associated with the hyperlink.
- The type of hyperlink.
- References to internal PDF objects.

The extractor uses PyMuPDF to iterate through each page and retrieve its link annotations.

For every link containing a URI, the extractor records the destination, page number and visible text within the associated clickable region.

The resulting information is returned as a structured list of dictionaries.

## Getting Started

### Prerequisites

- Python 3.12 or a compatible Python version.
- pip.
- Git.

### Installation

Clone the repository and navigate to the backend directory.

```bash
cd Resume_Scanner/backend
```

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate the virtual environment on macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows:

```bash
.venv\Scripts\activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

The extraction module can be imported directly into another Python application.

```python
from scanner import extract_pdf_links

links = extract_pdf_links("sample.pdf")

for link in links:
    print(link)
```

Alternatively, place a file named `sample.pdf` inside the backend directory and execute:

```bash
python scanner/extractor.py
```

### Example Output

```json
[
  {
    "page": 1,
    "text": "GitHub",
    "url": "https://github.com/example"
  },
  {
    "page": 1,
    "text": "LinkedIn",
    "url": "https://linkedin.com/in/example"
  },
  {
    "page": 2,
    "text": "Project Repository",
    "url": "https://github.com/example/project"
  }
]
```

### Output Schema

| Field | Type | Description |
|---|---|---|
| page | Integer | One-indexed PDF page number |
| text | String | Best-effort visible anchor text |
| url | String | Actual embedded URI destination |

## Engineering Decisions

### 1. Separation of Concerns

PDF extraction, URL normalization and HTTP validation are treated as independent responsibilities.

The extraction module does not perform network requests or determine whether a hyperlink is reachable.

This separation improves testability and maintainability.

### 2. Preserving Duplicate URLs

Duplicate hyperlinks are intentionally preserved during extraction.

For example, if the same URL appears on pages 1 and 3, both occurrences are returned.

In subsequent milestones, identical URLs will be grouped before HTTP validation to avoid redundant network requests while preserving their original locations.

### 3. Resource Management

The extractor uses Python context managers to ensure that opened PDF documents are closed after processing, including when exceptions occur.

This reduces the risk of resource leaks.

### 4. Exception Abstraction

Library-specific exceptions are converted into application-level `ValueError` exceptions with meaningful messages.

Exception chaining preserves the underlying cause for debugging.

### 5. Empty Results Versus Invalid Input

A valid PDF without embedded hyperlinks returns an empty list.

An invalid, missing or empty PDF raises an exception.

These outcomes are intentionally distinguished so that future API consumers can handle them appropriately.

### 6. Best-Effort Anchor Text Extraction

Visible anchor text is extracted using the clickable rectangle associated with each hyperlink.

PDF annotations do not always correspond precisely to individual text elements. Consequently, overlapping annotations or complex layouts may produce incomplete or additional text.

The embedded URI remains the primary source of hyperlink destination information.

## Error Handling

| Scenario | Behaviour |
|---|---|
| Valid PDF containing hyperlinks | Returns extracted links |
| Valid PDF without hyperlinks | Returns an empty list |
| Missing PDF file | Raises ValueError |
| Empty PDF file | Raises ValueError |
| Invalid or unreadable PDF data | Raises ValueError |
| Supported non-PDF document | Raises ValueError |
| PDF requiring a password | Raises ValueError |
| Duplicate hyperlinks | Preserves all occurrences |
| Internal navigation without a URI | Skips the link |

## Testing

The project uses Pytest for automated testing.

Test PDFs are generated programmatically using PyMuPDF rather than relying on manually maintained PDF fixtures.

Pytest's `tmp_path` fixture provides an isolated temporary directory for each test.

The tests follow the Arrange–Act–Assert pattern:

1. Arrange: Generate the required PDF or invalid input.
2. Act: Execute the extraction function.
3. Assert: Verify the returned result or expected exception.

### Running Tests

From the backend directory:

```bash
python -m pytest -v
```

### Current Test Cases

| Test | Description | Status |
|---|---|---|
| test_multi_page_pdf | Extracts hyperlinks from multiple pages | Passed |
| test_pdf_without_links | Returns an empty list for PDFs without embedded links | Passed |
| test_invalid_pdf | Handles invalid PDF content | Passed |
| test_missing_pdf | Handles nonexistent files | Passed |
| test_empty_pdf | Handles zero-byte files | Passed |
| test_duplicate_urls | Preserves duplicate hyperlink occurrences | Passed |

### Latest Local Test Result

```text
6 passed, 5 warnings in 0.17s
```

The warnings originate from SWIG-generated dependency bindings. They do not indicate failures in the extraction tests.

The current test suite does not yet measure code coverage or verify every supported edge case.

## Current Limitations

- Plain-text URLs without embedded hyperlink annotations are not extracted.
- Anchor text extraction may include neighbouring text.
- Hyperlink reachability has not yet been implemented.
- Redirects are not yet detected.
- URL normalization and scheme validation are not yet implemented.
- Password-protected PDFs requiring authentication are unsupported.
- File size limits and upload security controls have not yet been introduced.
- No graphical user interface is currently available.

## Development Roadmap

| Milestone | Description | Status |
|---|---|---|
| 1 | PDF hyperlink extraction | Completed |
| 2 | URL validation and normalization | Planned |
| 3 | HTTP link health checker | Planned |
| 4 | Concurrent link checking | Planned |
| 5 | FastAPI endpoints | Planned |
| 6 | React upload interface | Planned |
| 7 | Results dashboard | Planned |
| 8 | Error handling, security and expanded testing | Planned |
| 9 | Deployment | Planned |
| 10 | User feedback and improvements | Planned |

## Future Improvements

- Detect mismatches between displayed text and embedded destinations.
- Extract plain-text URLs.
- Identify broken hyperlinks and redirect chains.
- Measure HTTP response times.
- Classify email, telephone and web hyperlinks.
- Group duplicate URLs while preserving their locations.
- Introduce request timeouts and bounded concurrency.
- Implement protections against server-side request forgery before exposing URL checking publicly.
- Generate downloadable hyperlink health reports.
- Introduce automated testing through continuous integration.

## Privacy and Security

Resumes may contain sensitive personal information.

The current extraction module processes local PDF files and does not make external network requests or upload documents to external services.

Future versions will prioritize minimal data retention, secure file handling and controlled outbound network requests.

## Author

**Ananya Aggarwal**

GitHub: [gitsananya](https://github.com/gitsananya)

## References

- [PyMuPDF Documentation](https://pymupdf.readthedocs.io/en/latest/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Python Documentation](https://docs.python.org/3/)

---

Built incrementally with an emphasis on modular architecture, automated testing, maintainability and practical problem-solving.