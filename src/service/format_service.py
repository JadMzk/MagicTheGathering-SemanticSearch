import logging
from typing import List, Optional

from src.business_object.format import Format
from src.dao.format_dao import FormatDAO


class FormatService:
    """
    Service layer for managing game formats.
    Handles business logic and delegates persistence operations to the DAO.

    Parameters
    ----------
    format_dao : FormatDAO
        Data access object for format operations.
    """

    def __init__(self, format_dao: FormatDAO):
        self.format_dao = format_dao

    def get_format_by_id(self, id_format: int) -> Optional[Format]:
        """
        Retrieve a Format by its ID.

        Parameters
        ----------
        id_format : int
            The format's ID.

        Returns
        -------
        Format or None
            A Format object if found, otherwise None.
        """
        if not isinstance(id_format, int):
            raise TypeError("Format ID must be an integer.")

        try:
            return self.format_dao.get_format_by_id(id_format)
        except Exception as e:
            logging.error(f"FormatService.get_format_by_id error: {e}", exc_info=True)
            return None

    def get_all_formats(self) -> Optional[List[Format]]:
        """
        Retrieve all existing formats.

        Returns
        -------
        list[Format] or None
            A list of Format object if found, otherwise None.
        """
        try:
            formats = self.format_dao.get_all_formats()
            return formats
        except Exception as e:
            logging.error(f"[FormatService.get_all_formats] Error: {e}", exc_info=True)
            return None

    def get_format_by_name(self, format_name: str) -> Optional[Format]:
        """
        Retrieve a specific format by name.

        Parameters
        ----------
        format_name : str
            The format's name.

        Returns
        -------
        Format or None
            A Format object if found, otherwise None.
        """
        if not isinstance(format_name, str):
            raise TypeError("Format name must be a string.")

        try:
            return self.format_dao.get_format_by_name(format_name)
        except Exception as e:
            logging.error(f"[FormatService.get_format_by_name] Error: {e}", exc_info=True)
            return None

    def create_format(self, deck_format: Format) -> Optional[int]:
        """
        Insert a new format into the database.

        Parameters
        ----------
        deck_format : Format
            The Format object to insert.

        Returns
        -------
        int or None
            The ID of the newly created format, or None if creation fails.
        """
        if not isinstance(deck_format, Format):
            raise TypeError("Expected a Format object.")

        try:
            return self.format_dao.insert_format(deck_format)
        except Exception as e:
            logging.error(f"[FormatService.create_format] Error: {e}", exc_info=True)
            return None

    def delete_format(self, deck_format: Format) -> bool:
        """
        Delete a format and its banned cards.

        Parameters
        ----------
        deck_format : Format
            The Format object to delete.

        Returns
        -------
        bool
            True if deletion was successful, False otherwise.

        """
        if not isinstance(deck_format, Format):
            raise TypeError("Expected a Format object.")

        try:
            self.format_dao.delete_format(deck_format)
            return True
        except Exception as e:
            logging.error(f"[FormatService.delete_format] Error: {e}", exc_info=True)
            return False

    def update_format(self, updated_format: Format) -> bool:
        """
        Update an existing format after business rule validation.

        Parameters
        ----------
        updated_format : Format
            A new format.

        Returns
        -------
        bool
            True if update was successful, False otherwise.
        """
        if not isinstance(updated_format, Format):
            raise TypeError("Expected a Format object.")

        existing_format = self.format_dao.get_format_by_id(updated_format.id_format)

        if not existing_format:
            return False

        if updated_format.min_size < existing_format.min_size:
            raise ValueError("Cannot decrease the minimum deck size (min_size).")

        if updated_format.max_copies < existing_format.max_copies:
            raise ValueError("Cannot decrease the maximum number of card copies (max_copies).")

        try:
            return self.format_dao.update_format(updated_format)
        except Exception as e:
            logging.error(f"[FormatService.update_format] Error: {e}", exc_info=True)
            return False
