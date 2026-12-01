# CSV data dictionary

## `data/books.csv`

| Column | Meaning |
| --- | --- |
| `isbn` | Book identifier |
| `title` | Book title |
| `author` | Author display name |
| `year` | Publication year |
| `raw_description` | Short source description used for catalog enrichment |
| `copies_available` | Number of copies currently available |

## `data/loans.csv`

| Column | Meaning |
| --- | --- |
| `loan_id` | Loan identifier |
| `patron_name` | Synthetic patron display name |
| `patron_email` | Synthetic patron email used in reminder drafts |
| `book_title` | Borrowed title |
| `due_date` | Due date in ISO `YYYY-MM-DD` format |
| `days_overdue` | Number of days overdue; zero means not overdue |
| `past_genres` | Genre interests separated by `|` |

The committed rows are illustrative sample data only. Do not commit real patron information.
