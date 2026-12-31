from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.client import FsomeClient, FsomeError, given, text, words

# Each signal has its own table, and the tables name the same idea differently.
SIGNALS = {
    "funding_rounds": {"company": "company_name", "countries": "company_countries", "within": "announced_within"},
    "leadership_changes": {"company": "company_name", "countries": "company_countries", "within": "changed_within"},
    "acquisitions": {"company": "acquirer_name", "countries": "acquirer_countries", "within": "announced_within"},
}


class GetSignalsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        signal = text(tool_parameters, "signal") or ""
        if signal not in SIGNALS:
            raise FsomeError(f"The signal must be one of: {', '.join(SIGNALS)}.")
        names = SIGNALS[signal]
        filters = given(
            **{
                names["company"]: text(tool_parameters, "company_name"),
                names["countries"]: words(tool_parameters, "countries"),
                names["within"]: text(tool_parameters, "within") or "past90",
            }
        )
        client = FsomeClient(self.runtime.credentials.get("api_key"))
        yield self.create_json_message(
            client.search(signal, filters, tool_parameters.get("limit"), text(tool_parameters, "cursor"))
        )
