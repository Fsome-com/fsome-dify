from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.client import FsomeClient, given, number_range, text, words


class SearchContactsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        filters = given(
            job_titles=words(tool_parameters, "job_titles"),
            levels=words(tool_parameters, "levels"),
            departments=words(tool_parameters, "departments"),
            person_countries=words(tool_parameters, "countries"),
            company_domains=words(tool_parameters, "company_domains"),
            industries=words(tool_parameters, "industries"),
            employees=number_range(tool_parameters, "employees_min", "employees_max"),
            has_email=True if tool_parameters.get("has_email") else None,
            has_mobile=True if tool_parameters.get("has_mobile") else None,
        )
        client = FsomeClient(self.runtime.credentials.get("api_key"))
        yield self.create_json_message(client.search("contacts", filters, tool_parameters.get("limit"), text(tool_parameters, "cursor")))
