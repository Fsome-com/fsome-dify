from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.client import FsomeClient, FsomeError, text


class EnrichContactTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        email = text(tool_parameters, "email")
        linkedin_url = text(tool_parameters, "linkedin_url")
        name = text(tool_parameters, "name")
        domain = text(tool_parameters, "domain")
        if email:
            match = {"email": email}
        elif linkedin_url:
            match = {"linkedin_url": linkedin_url}
        elif name and domain:
            match = {"name": name, "domain": domain}
        else:
            raise FsomeError("Give an email, a LinkedIn profile, or a full name together with a company domain.")
        client = FsomeClient(self.runtime.credentials.get("api_key"))
        yield self.create_json_message(client.enrich_contact(match))
