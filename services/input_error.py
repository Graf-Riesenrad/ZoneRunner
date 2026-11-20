class InputError(Exception):
    """Raised when the input data is missing, unreadable or invalid."""


class InputFileError(InputError):
    """The input file or sheet could not be opened."""


class InputRowError(InputError):
    """A data row is invalid; carries the 1-based row number."""

    def __init__(self, row: int, message: str):
        super().__init__(f"Row {row}: {message}")
        self.row = row


class MissingNameError(InputRowError):
    def __init__(self, row: int):
        super().__init__(row, "name must not be empty")


class MissingAddressError(InputRowError):
    def __init__(self, row: int):
        super().__init__(row, "address must not be empty")


class MissingDestinationError(InputRowError):
    def __init__(self, row: int):
        super().__init__(row, "at least one destination must be filled")
