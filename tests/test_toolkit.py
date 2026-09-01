from langchain_core.tools import BaseTool
from langchain_ictcontact import ICTContactToolkit


def test_toolkit_builds_offline():
    tk = ICTContactToolkit.from_credentials(base_url="http://x", username="u", password="p")
    tools = tk.get_tools()
    assert len(tools) == 6
    assert all(isinstance(t, BaseTool) for t in tools)
    assert {t.name for t in tools} == {
        "list_campaigns", "get_campaign_status", "get_campaign_summary",
        "get_campaign_result", "start_campaign", "stop_campaign",
    }
