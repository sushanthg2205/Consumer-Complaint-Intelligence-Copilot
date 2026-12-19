from pathlib import Path

import duckdb

GOLD_DIR = Path("data/gold").resolve()


def parquet_path(filename):
    path = (GOLD_DIR / filename).as_posix()
    return path.replace("'", "''")


def main():
    connection = duckdb.connect(database=":memory:")

    tables = {
        "product_analytics": "gold_product_analytics.parquet",
        "company_analytics": "gold_company_analytics.parquet",
        "issue_analytics": "gold_issue_analytics.parquet",
        "state_analytics": "gold_state_analytics.parquet",
        "monthly_analytics": "gold_monthly_analytics.parquet",
    }

    for view_name, filename in tables.items():
        connection.execute(
            "CREATE VIEW {} AS SELECT * FROM read_parquet('{}')".format(
                view_name, parquet_path(filename)
            )
        )

    queries = {
        "TOP 5 PRODUCTS": """
            SELECT product, total_complaints
            FROM product_analytics
            ORDER BY total_complaints DESC
            LIMIT 5
        """,
        "TOP 5 COMPANIES": """
            SELECT company, total_complaints, timely_response_rate_pct
            FROM company_analytics
            ORDER BY total_complaints DESC
            LIMIT 5
        """,
        "TOP 10 ISSUES": """
            SELECT product, issue, total_complaints
            FROM issue_analytics
            ORDER BY total_complaints DESC
            LIMIT 10
        """,
        "TOP 10 STATES": """
            SELECT state, total_complaints
            FROM state_analytics
            ORDER BY total_complaints DESC
            LIMIT 10
        """,
        "MONTHLY COMPLAINT TREND": """
            SELECT year_month, total_complaints
            FROM monthly_analytics
            ORDER BY year_month
        """,
        "TOTAL COMPLAINTS": """
            SELECT SUM(total_complaints) AS total_complaints
            FROM product_analytics
        """,
    }

    print("=" * 60)
    print("CONSUMER COMPLAINT SQL ANALYTICS")
    print("=" * 60)

    for title, query in queries.items():
        print("\n" + title)
        print("-" * 60)
        print(connection.execute(query).df().to_string(index=False))

    connection.close()
    print("\nSQL ANALYTICS EXECUTION COMPLETED")


if __name__ == "__main__":
    main()
