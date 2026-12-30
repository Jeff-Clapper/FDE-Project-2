"""Undo and redo history for commands."""
from commands.command import Command


class EmptyHistoryError(LookupError):
    """Raised when there is nothing to undo or redo."""


class CommandHistory:
    """Run commands and remember them for undo and redo.

    A command changes stacks only after it succeeds, so a failure leaves the
    history exactly as it was.
    """

    def __init__(self) -> None:
        self._undo_stack: list[Command] = []
        self._redo_stack: list[Command] = []

    @property
    def can_undo(self) -> bool:
        return bool(self._undo_stack)

    @property
    def can_redo(self) -> bool:
        return bool(self._redo_stack)

    def execute(self, command: Command) -> None:
        """Run a new command, which discards anything left to redo."""
        command.execute()
        self._undo_stack.append(command)
        self._redo_stack.clear()

    def undo(self) -> None:
        """Undo the most recently executed command."""
        if not self._undo_stack:
            raise EmptyHistoryError("Nothing to undo.")
        self._undo_stack[-1].undo()
        self._redo_stack.append(self._undo_stack.pop())

    def redo(self) -> None:
        """Redo the most recently undone command."""
        if not self._redo_stack:
            raise EmptyHistoryError("Nothing to redo.")
        self._redo_stack[-1].execute()
        self._undo_stack.append(self._redo_stack.pop())
