"""Reusable, read-only complaint analytics tools using DuckDB."""

from pathlib import Path

import duckdb

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SILVER_FILE = (
    PROJECT_ROOT
    / "data"
    / "silver"
    / "consumer_complaints.parquet"
)

FILTER_COLUMNS = ("product", "issue", "company", "state")

GROUP_COLUMNS = {
    "product": "product",
    "issue": "issue",
    "company": "company",
    "state": "state",
}


class ComplaintAnalytics:
    """Execute approved analytical queries against complaint data."""

    def __init__(self, silver_file=None):
        self.silver_file = Path(silver_file or SILVER_FILE)

        if not self.silver_file.exists():
            raise FileNotFoundError(
                f"Silver dataset not found: {self.silver_file}"
            )

    def _connect(self):
        connection = duckdb.connect(database=":memory:")

        try:
            path = self.silver_file.as_posix().replace("'", "''")

            connection.execute(
                "CREATE VIEW complaints AS "
                f"SELECT * FROM read_parquet('{path}')"
            )

            return connection

        except Exception:
            connection.close()
            raise

    @staticmethod
    def _build_filters(
        product=None,
        issue=None,
        company=None,
        state=None,
    ):
        filters = {
            "product": product,
            "issue": issue,
            "company": company,
            "state": state,
        }

        conditions = []
        parameters = []

        for column in FILTER_COLUMNS:
            value = filters[column]

            if value is None:
                continue

            if not isinstance(value, str):
                raise ValueError(  # noqa: TRY004
                    f"{column} must be a string"
                )

            value = value.strip()

            if not value or value.casefold() == "all":
                continue

            conditions.append(
                f"LOWER(TRIM({column})) = LOWER(?)"
            )
            parameters.append(value)

        where_clause = ""

        if conditions:
            where_clause = " WHERE " + " AND ".join(conditions)

        return where_clause, parameters

    def complaint_count(self, **filters):
        """Count all matching complaint records."""

        where, parameters = self._build_filters(**filters)

        connection = self._connect()

        try:
            query = (
                "SELECT COUNT(*) FROM complaints" + where
            )

            count = connection.execute(
                query, parameters
            ).fetchone()[0]

            return {
                "tool": "complaint_count",
                "total_complaints": int(count),
                "filters": filters,
                "data_source": "silver_parquet",
            }

        finally:
            connection.close()

    def ranking(self, group_by, limit=10, **filters):
        """Rank approved complaint dimensions by record count."""

        if group_by not in GROUP_COLUMNS:
            raise ValueError(
                f"Unsupported grouping: {group_by}"
            )

        if not isinstance(limit, int) or not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100.")

        column = GROUP_COLUMNS[group_by]

        where, parameters = self._build_filters(**filters)

        query = f"""
            SELECT
                {column},
                COUNT(*) AS total_complaints
            FROM complaints
            {where}
            GROUP BY {column}
            ORDER BY total_complaints DESC, {column} ASC
            LIMIT ?
        """

        connection = self._connect()

        try:
            rows = connection.execute(
                query,
                parameters + [limit],
            ).fetchall()

            results = [
                {
                    group_by: value,
                    "total_complaints": int(count),
                }
                for value, count in rows
            ]

            return {
                "tool": "ranking",
                "group_by": group_by,
                "filters": filters,
                "results": results,
                "data_source": "silver_parquet",
            }

        finally:
            connection.close()

    def monthly_trend(self, **filters):
        """Return monthly complaint volumes."""

        where, parameters = self._build_filters(**filters)

        query = f"""
            SELECT
                strftime(
                    TRY_CAST(date_received AS DATE),
                    '%Y-%m'
                ) AS year_month,
                COUNT(*) AS total_complaints
            FROM complaints
            {where}
            GROUP BY year_month
            HAVING year_month IS NOT NULL
            ORDER BY year_month
        """

        connection = self._connect()

        try:
            rows = connection.execute(
                query, parameters
            ).fetchall()

            return {
                "tool": "monthly_trend",
                "filters": filters,
                "results": [
                    {
                        "year_month": month,
                        "total_complaints": int(count),
                    }
                    for month, count in rows
                ],
                "data_source": "silver_parquet",
            }

        finally:
            connection.close()


def main():
    analytics = ComplaintAnalytics()

    print("=" * 60)
    print("CONSUMER COMPLAINT ANALYTICS TOOLS")
    print("=" * 60)

    print("\nTOTAL COMPLAINTS")
    print(analytics.complaint_count())

    print("\nTOP 5 COMPANIES")
    print(analytics.ranking("company", limit=5))

    print("\nTOP PRODUCTS")
    print(analytics.ranking("product", limit=5))

    print("\nTOP ISSUES")
    print(analytics.ranking("issue", limit=5))

    print("\nTOP STATES")
    print(analytics.ranking("state", limit=5))

    print("\nPERSONAL LOAN COMPLAINTS")
    print(analytics.complaint_count(product="Personal loan"))

    print("\nMONTHLY TREND")
    trend = analytics.monthly_trend()

    for row in trend["results"]:
        print(row)

    print("\nANALYTICS TOOLS EXECUTION COMPLETED")


if __name__ == "__main__":
    main()
