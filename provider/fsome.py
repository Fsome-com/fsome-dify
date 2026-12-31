from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from tools.client import FsomeClient, FsomeError


class FsomeProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        try:
            # Free: reads the plan's limits, not a record.
            FsomeClient(credentials.get("api_key")).usage()
        except FsomeError as error:
            raise ToolProviderCredentialValidationError(str(error)) from error
