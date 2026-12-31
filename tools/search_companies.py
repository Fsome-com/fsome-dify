from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.client import FsomeClient, given, number_range, text, words


class SearchCompaniesTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        filters = given(
            name=text(tool_parameters, "name"),
            keywords=words(tool_parameters, "keywords"),
            countries=words(tool_parameters, "countries"),
            industries=words(tool_parameters, "industries"),
            employees=number_range(tool_parameters, "employees_min", "employees_max"),
            revenue_usd=number_range(tool_parameters, "revenue_min", "revenue_max"),
            last_funding_within=text(tool_parameters, "last_funding_within"),
        )
        client = FsomeClient(self.runtime.credentials.get("api_key"))
        yield self.create_json_message(client.search("companies", filters, tool_parameters.get("limit"), text(tool_parameters, "cursor")))
