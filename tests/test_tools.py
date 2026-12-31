import json
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from provider.fsome import FsomeProvider
from tools import client as fsome
from tools.enrich_contact import EnrichContactTool
from tools.get_signals import GetSignalsTool
from tools.search_companies import SearchCompaniesTool
from tools.search_contacts import SearchContactsTool

ROOT = Path(__file__).parent.parent
KEY = "test-key"


@pytest.fixture
def api(monkeypatch):
    """Answers every request here, so the tests need no key and spend no credits."""
    state = SimpleNamespace(calls=[], answer={"data": [], "has_more": False, "next_cursor": None}, status=200)

    def request(method, url, **options):
        state.calls.append((method, url, options))
        return SimpleNamespace(ok=state.status < 400, status_code=state.status, json=lambda: state.answer)

    monkeypatch.setattr(fsome.requests, "request", request)
    return state


def run(tool, **parameters):
    made = tool.from_credentials({"api_key": KEY})
    return [json.loads(json.dumps(m.message.json_object)) for m in made._invoke(parameters)][0]


def test_search_contacts(api):
    api.answer = {"data": [{"id": 1, "logo_url": "x"}], "has_more": True, "next_cursor": "c"}
    answer = run(SearchContactsTool, levels="vp, director", countries="Germany", employees_min=51, has_email=True, has_mobile=False, limit=5)
    assert answer == {"data": [{"id": 1}], "has_more": True, "next_cursor": "c"}
    method, url, options = api.calls[0]
    assert (method, url) == ("POST", "https://fsome.com/api/v2/contacts/search")
    assert options["json"] == {
        "filters": {"levels": ["vp", "director"], "person_countries": ["Germany"], "employees": {"min": 51}, "has_email": True},
        "limit": 5,
    }
    assert options["headers"]["Authorization"] == f"Bearer {KEY}"


def test_search_companies(api):
    run(SearchCompaniesTool, keywords="fintech", revenue_max=5e6, last_funding_within="past90", cursor="c")
    assert api.calls[0][2]["json"] == {
        "filters": {"keywords": ["fintech"], "revenue_usd": {"max": 5000000}, "last_funding_within": "past90"},
        "limit": 10,
        "cursor": "c",
    }


@pytest.mark.parametrize(
    ("signal", "filters"),
    [
        ("funding_rounds", {"company_name": "Example", "announced_within": "past90"}),
        ("leadership_changes", {"company_name": "Example", "changed_within": "past90"}),
        ("acquisitions", {"acquirer_name": "Example", "announced_within": "past90"}),
    ],
)
def test_signals(api, signal, filters):
    run(GetSignalsTool, signal=signal, company_name="Example")
    assert api.calls[0][1].endswith(f"/{signal}/search")
    assert api.calls[0][2]["json"]["filters"] == filters


def test_enrich(api):
    api.answer = {"found": True, "name": "Dana Example"}
    assert run(EnrichContactTool, name="Dana Example", domain="example.com")["contact"]["name"] == "Dana Example"
    assert api.calls[0][2]["json"] == {"name": "Dana Example", "domain": "example.com", "allow_empty": True}
    api.answer = {"found": False}
    assert run(EnrichContactTool, email="nobody@example.com") == {"found": False, "contact": None}


@pytest.mark.parametrize(
    ("tool", "parameters"),
    [
        (SearchContactsTool, {}),
        (SearchCompaniesTool, {"keywords": " , "}),
        (SearchContactsTool, {"levels": "vp", "limit": 500}),
        (EnrichContactTool, {"name": "Dana Example"}),
        (GetSignalsTool, {"signal": "weather"}),
    ],
)
def test_bad_input_makes_no_request(api, tool, parameters):
    with pytest.raises(fsome.FsomeError):
        run(tool, **parameters)
    assert api.calls == []


def test_errors_never_show_the_key(api):
    api.status, api.answer = 401, {"detail": "Unknown key"}
    with pytest.raises(Exception, match="FSOME answered 401: Unknown key") as error:
        FsomeProvider()._validate_credentials({"api_key": KEY})
    assert KEY not in str(error.value)


def test_every_yaml_file_names_real_code():
    provider = yaml.safe_load((ROOT / "provider/fsome.yaml").read_text("utf-8"))
    assert len(provider["tools"]) == 4
    for path in provider["tools"]:
        tool = yaml.safe_load((ROOT / path).read_text("utf-8"))
        source = (ROOT / tool["extra"]["python"]["source"]).read_text("utf-8")
        client = (ROOT / "tools/client.py").read_text("utf-8")
        for parameter in tool["parameters"]:
            assert f'"{parameter["name"]}"' in source, parameter["name"]
        assert "logo_url" in client
