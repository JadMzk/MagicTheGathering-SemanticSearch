import dotenv
import psycopg2
from psycopg2.extras import RealDictCursor
import os


class DBConnection():
    """
    Technical class to open only one connection to the DB.
    """

    def __init__(self, Test=False):
        """
        Initializes a database connection using environment variables.

        Parameters
        ----------
        Test : bool, optional
            If True, connects to the test schema specified in POSTGRES_SCHEMA_TEST.
            If False, uses the default schema (default is False).

        Requires a .env file with the following variables:
        - POSTGRES_HOST: Database host address
        - POSTGRES_PORT: Database port number
        - POSTGRES_DATABASE: Database name
        - POSTGRES_USER: Database username
        - POSTGRES_PASSWORD: Database password
        - POSTGRES_SCHEMA_TEST: Test schema name (only if Test=True)
        """
        dotenv.load_dotenv(override=True)
        if Test is True:
            self.schema = os.environ["POSTGRES_SCHEMA_TEST"]
            self.__connection = psycopg2.connect(
                host=os.environ["POSTGRES_HOST"],
                port=os.environ["POSTGRES_PORT"],
                database=os.environ["POSTGRES_DATABASE"],
                user=os.environ["POSTGRES_USER"],
                password=os.environ["POSTGRES_PASSWORD"],
                options=f"-c search_path={self.schema}",
                cursor_factory=RealDictCursor,
            )
            with self.__connection.cursor() as cursor:
                cursor.execute(f"SET search_path TO {self.schema};")
        else:
            self.__connection = psycopg2.connect(
                host=os.environ["POSTGRES_HOST"],
                port=os.environ["POSTGRES_PORT"],
                database=os.environ["POSTGRES_DATABASE"],
                user=os.environ["POSTGRES_USER"],
                password=os.environ["POSTGRES_PASSWORD"],
                cursor_factory=RealDictCursor,
            )

    @property
    def connection(self):
        """
        Returns the persistent database connection object.

        Returns
        -------
        psycopg2.extensions.connection
            The active PostgreSQL database connection.
        """
        if self.__connection is None:
            raise ConnectionError("Database connection has not been established.")
        return self.__connection
