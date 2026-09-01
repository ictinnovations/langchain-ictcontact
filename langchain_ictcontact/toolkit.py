"""ICTContact / ICTDialer toolkit: campaign monitoring and control tools."""

from __future__ import annotations

from typing import List

from langchain_core.tools import BaseTool, BaseToolkit
from pydantic import ConfigDict

from langchain_ictcontact.client import ICTContactClient
from langchain_ictcontact.tools import (
    GetCampaignResultTool,
    GetCampaignStatusTool,
    GetCampaignSummaryTool,
    ListCampaignsTool,
    StartCampaignTool,
    StopCampaignTool,
)


class ICTContactToolkit(BaseToolkit):
    """Toolkit of ICTContact / ICTDialer campaign tools sharing one client.

    ICTContact and ICTDialer.com are the same product, so this drives either one.

    Example:
        toolkit = ICTContactToolkit.from_credentials(
            base_url="https://contact.example.com", username="admin", password="...",
        )
        tools = toolkit.get_tools()
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)
    client: ICTContactClient

    @classmethod
    def from_credentials(cls, base_url: str, username: str, password: str,
                         verify_tls: bool = True) -> "ICTContactToolkit":
        return cls(client=ICTContactClient(
            base_url=base_url, username=username, password=password, verify_tls=verify_tls,
        ))

    def get_tools(self) -> List[BaseTool]:
        return [
            ListCampaignsTool(client=self.client),
            GetCampaignStatusTool(client=self.client),
            GetCampaignSummaryTool(client=self.client),
            GetCampaignResultTool(client=self.client),
            StartCampaignTool(client=self.client),
            StopCampaignTool(client=self.client),
        ]
