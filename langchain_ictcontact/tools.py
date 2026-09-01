"""LangChain tools for driving ICTContact / ICTDialer campaigns."""

from __future__ import annotations

import json
from typing import Optional, Type

from langchain_core.callbacks import CallbackManagerForToolRun
from langchain_core.tools import BaseTool
from pydantic import BaseModel, ConfigDict, Field

from langchain_ictcontact.client import ICTContactClient


class _WithClient(BaseTool):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    client: ICTContactClient


def _short(obj) -> str:
    return json.dumps(obj)[:900] if not isinstance(obj, str) else obj[:900]


class _CampaignInput(BaseModel):
    campaign_id: int = Field(..., description="The campaign id.")


class ListCampaignsTool(_WithClient):
    name: str = "list_campaigns"
    description: str = "List the campaigns on the ICTContact / ICTDialer server (id and name of each)."

    def _run(self, run_manager: Optional[CallbackManagerForToolRun] = None) -> str:
        return _short(self.client.list_campaigns())


class GetCampaignStatusTool(_WithClient):
    name: str = "get_campaign_status"
    description: str = "Get the live status of a campaign by id (e.g. running or stopped). Poll while it runs."
    args_schema: Type[BaseModel] = _CampaignInput

    def _run(self, campaign_id: int, run_manager: Optional[CallbackManagerForToolRun] = None) -> str:
        return _short(self.client.campaign_status(campaign_id))


class GetCampaignSummaryTool(_WithClient):
    name: str = "get_campaign_summary"
    description: str = "Get totals for a campaign: answered, failed, human/machine and so on."
    args_schema: Type[BaseModel] = _CampaignInput

    def _run(self, campaign_id: int, run_manager: Optional[CallbackManagerForToolRun] = None) -> str:
        return _short(self.client.campaign_summary(campaign_id))


class GetCampaignResultInput(BaseModel):
    campaign_id: int = Field(..., description="The campaign id.")
    status: Optional[str] = Field(None, description="Optional call-status filter.")


class GetCampaignResultTool(_WithClient):
    name: str = "get_campaign_result"
    description: str = "Get per-call results for a campaign (contact, response, AMD, DNC), optionally filtered by status."
    args_schema: Type[BaseModel] = GetCampaignResultInput

    def _run(self, campaign_id: int, status: Optional[str] = None,
             run_manager: Optional[CallbackManagerForToolRun] = None) -> str:
        return _short(self.client.campaign_result(campaign_id, status=status))


class StartCampaignTool(_WithClient):
    name: str = "start_campaign"
    description: str = "Start (launch) a campaign by id. This begins live outbound calling."
    args_schema: Type[BaseModel] = _CampaignInput

    def _run(self, campaign_id: int, run_manager: Optional[CallbackManagerForToolRun] = None) -> str:
        return f"start_campaign({campaign_id}): {_short(self.client.start_campaign(campaign_id))}"


class StopCampaignTool(_WithClient):
    name: str = "stop_campaign"
    description: str = "Stop a running campaign by id."
    args_schema: Type[BaseModel] = _CampaignInput

    def _run(self, campaign_id: int, run_manager: Optional[CallbackManagerForToolRun] = None) -> str:
        return f"stop_campaign({campaign_id}): {_short(self.client.stop_campaign(campaign_id))}"
